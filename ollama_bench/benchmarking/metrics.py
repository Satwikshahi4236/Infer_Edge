"""Metric collection helpers for benchmarking Ollama models."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any, Dict, Optional

import psutil

from models.model_manager import GenerationResult, estimate_tokens


@dataclass
class SystemSnapshot:
    """Lightweight snapshot of system memory usage during a run."""

    rss_mb: float
    vms_mb: float


@dataclass
class BenchmarkRecord:
    """Single measurement row stored in the benchmark CSV."""

    model: str
    prompt: str
    temperature: float
    ttft_s: Optional[float]
    total_latency_s: float
    tokens_per_second: Optional[float]
    prompt_tokens: Optional[int]
    completion_tokens: Optional[int]
    total_tokens: Optional[int]
    rss_mb: Optional[float]
    vms_mb: Optional[float]
    schema_ok: Optional[bool] = None
    validation_error: Optional[str] = None
    quality_score: Optional[float] = None

    @classmethod
    def from_result(
        cls,
        result: GenerationResult,
        snapshot: Optional[SystemSnapshot] = None,
        *,
        schema_ok: Optional[bool] = None,
        validation_error: Optional[str] = None,
        quality_score: Optional[float] = None,
    ) -> "BenchmarkRecord":
        """Build a record from a model generation result and optional system snapshot."""

        usage = result.usage
        if usage.completion_tokens is None:
            # Fallback estimate if server did not report completion tokens.
            completion_tokens = estimate_tokens(result.response_text)
        else:
            completion_tokens = usage.completion_tokens

        total_tokens = (
            None
            if usage.prompt_tokens is None or completion_tokens is None
            else usage.prompt_tokens + completion_tokens
        )

        return cls(
            model=result.model,
            prompt=result.prompt,
            temperature=result.temperature,
            ttft_s=result.timings.ttft_s,
            total_latency_s=result.timings.total_latency_s,
            tokens_per_second=result.tokens_per_second,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            rss_mb=snapshot.rss_mb if snapshot else None,
            vms_mb=snapshot.vms_mb if snapshot else None,
            schema_ok=schema_ok,
            validation_error=validation_error,
            quality_score=quality_score,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable dictionary representation."""

        return asdict(self)


def capture_memory_snapshot() -> SystemSnapshot:
    """Capture a lightweight memory snapshot for the current process."""

    process = psutil.Process()
    mem = process.memory_info()
    rss_mb = mem.rss / (1024 * 1024)
    vms_mb = mem.vms / (1024 * 1024)
    return SystemSnapshot(rss_mb=rss_mb, vms_mb=vms_mb)


def calculate_tokens_per_second(total_tokens: int, latency_seconds: float) -> Optional[float]:
    """Calculate tokens per second from total tokens and latency.
    
    Args:
        total_tokens: Total number of tokens generated.
        latency_seconds: Total latency in seconds.
        
    Returns:
        Tokens per second, or None if latency is 0 or invalid.
    """
    
    if latency_seconds <= 0:
        return None
    return total_tokens / latency_seconds

