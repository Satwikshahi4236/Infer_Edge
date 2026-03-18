"""Ollama model manager and HTTP wrapper.

This module provides `ModelManager`, a small client for Ollama's local HTTP API.
It supports:
- loading/pulling models (best-effort)
- sending prompts (streaming and non-streaming)
- measuring latency (TTFT + total latency)
- token counting (prefers Ollama's reported counts; otherwise estimates)
- temperature parameter

The API returns structured dataclasses for downstream benchmarking and logging.
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, Optional

import httpx


@dataclass(frozen=True)
class GenerationTimings:
    """Timing measurements for a single generation."""

    started_at_s: float
    first_token_at_s: Optional[float]
    completed_at_s: float

    @property
    def ttft_s(self) -> Optional[float]:
        if self.first_token_at_s is None:
            return None
        return max(0.0, self.first_token_at_s - self.started_at_s)

    @property
    def total_latency_s(self) -> float:
        return max(0.0, self.completed_at_s - self.started_at_s)


@dataclass(frozen=True)
class GenerationUsage:
    """Token usage for a single generation.

Ollama's `/api/generate` responses may include:
- `prompt_eval_count` (prompt tokens)
- `eval_count` (completion tokens)
"""

    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None

    @property
    def total_tokens(self) -> Optional[int]:
        if self.prompt_tokens is None or self.completion_tokens is None:
            return None
        return self.prompt_tokens + self.completion_tokens


@dataclass(frozen=True)
class GenerationResult:
    """Structured result for one prompt generation."""

    model: str
    prompt: str
    temperature: float
    response_text: str
    raw_final_chunk: Dict[str, Any]
    timings: GenerationTimings
    usage: GenerationUsage

    @property
    def tokens_per_second(self) -> Optional[float]:
        if self.usage.completion_tokens is None:
            return None
        latency = self.timings.total_latency_s
        if latency <= 0:
            return None
        return self.usage.completion_tokens / latency


class ModelManager:
    """Interact with a locally running Ollama server via HTTP."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        timeout_s: float = 300.0,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self._client = httpx.Client(timeout=timeout_s)

    def close(self) -> None:
        """Close underlying HTTP resources."""

        self._client.close()

    def load_model(self, model: str) -> Dict[str, Any]:
        """Best-effort model pre-load/pull.

Ollama doesn't have an explicit "load" API; `ollama pull` is CLI.
We best-effort call `/api/pull` (supported in recent Ollama versions).
If unsupported, callers can still proceed; Ollama will lazy-load on first request.
"""

        url = f"{self.base_url}/api/pull"
        try:
            resp = self._client.post(url, json={"name": model, "stream": False})
            if resp.status_code >= 400:
                return {"ok": False, "status_code": resp.status_code, "body": resp.text}
            return {"ok": True, "body": resp.json()}
        except Exception as e:  # noqa: BLE001
            return {"ok": False, "error": str(e)}

    def _generate_request(
        self,
        model: str,
        prompt: str,
        *,
        temperature: float,
        stream: bool,
        extra_options: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        options = {"temperature": float(temperature)}
        if extra_options:
            options.update(extra_options)
        return {
            "model": model,
            "prompt": prompt,
            "stream": stream,
            "options": options,
        }

    def send_prompt(
        self,
        model: str,
        prompt: str,
        *,
        temperature: float = 0.0,
        stream: bool = False,
        extra_options: Optional[Dict[str, Any]] = None,
    ) -> GenerationResult:
        """Send a prompt to Ollama and return a structured result."""

        if stream:
            chunks = list(
                self.stream_responses(
                    model,
                    prompt,
                    temperature=temperature,
                    extra_options=extra_options,
                )
            )
            if not chunks:
                started = time.perf_counter()
                completed = time.perf_counter()
                timings = GenerationTimings(started, None, completed)
                return GenerationResult(
                    model=model,
                    prompt=prompt,
                    temperature=float(temperature),
                    response_text="",
                    raw_final_chunk={},
                    timings=timings,
                    usage=GenerationUsage(),
                )
            return chunks[-1]

        payload = self._generate_request(
            model, prompt, temperature=temperature, stream=False, extra_options=extra_options
        )
        started = time.perf_counter()
        resp = self._client.post(f"{self.base_url}/api/generate", json=payload)
        completed = time.perf_counter()
        resp.raise_for_status()
        data = resp.json()
        response_text = data.get("response", "") or ""
        timings = GenerationTimings(started, started if response_text else None, completed)
        usage = GenerationUsage(
            prompt_tokens=data.get("prompt_eval_count"),
            completion_tokens=data.get("eval_count"),
        )
        return GenerationResult(
            model=model,
            prompt=prompt,
            temperature=float(temperature),
            response_text=response_text,
            raw_final_chunk=data,
            timings=timings,
            usage=usage,
        )

    def stream_responses(
        self,
        model: str,
        prompt: str,
        *,
        temperature: float = 0.0,
        extra_options: Optional[Dict[str, Any]] = None,
    ) -> Iterator[GenerationResult]:
        """Stream responses from Ollama and yield progressively richer results.

Yields `GenerationResult` objects; `response_text` accumulates. The last yielded item
corresponds to the final chunk (with token counts when available).
"""

        payload = self._generate_request(
            model, prompt, temperature=temperature, stream=True, extra_options=extra_options
        )

        started = time.perf_counter()
        first_token_at: Optional[float] = None
        acc: list[str] = []
        final_chunk: Dict[str, Any] = {}

        with self._client.stream(
            "POST",
            f"{self.base_url}/api/generate",
            json=payload,
            headers={"Accept": "application/x-ndjson"},
        ) as r:
            r.raise_for_status()
            for line in r.iter_lines():
                if not line:
                    continue
                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError:
                    continue

                token_text = chunk.get("response", "")
                if token_text:
                    if first_token_at is None:
                        first_token_at = time.perf_counter()
                    acc.append(token_text)

                final_chunk = chunk
                completed_now = time.perf_counter() if chunk.get("done") else time.perf_counter()
                timings = GenerationTimings(started, first_token_at, completed_now)
                usage = GenerationUsage(
                    prompt_tokens=chunk.get("prompt_eval_count"),
                    completion_tokens=chunk.get("eval_count"),
                )
                yield GenerationResult(
                    model=model,
                    prompt=prompt,
                    temperature=float(temperature),
                    response_text="".join(acc),
                    raw_final_chunk=chunk,
                    timings=timings,
                    usage=usage,
                )

                if chunk.get("done") is True:
                    break


def estimate_tokens(text: str) -> int:
    """Fallback token estimator when server token counts are missing."""

    # Rough heuristic: whitespace-delimited words ~= tokens for quick comparisons.
    # Prefer Ollama-provided `eval_count`/`prompt_eval_count` when available.
    return max(0, len(text.strip().split()))

