"""High-level assistant pipeline using Ollama + Pydantic schemas.

`run_structured_call`:
- builds a JSON-only prompt
- uses `ModelManager` to call Ollama
- validates the raw text against a Pydantic model
- retries once on validation failure
- returns both the validation result and the underlying generation result
"""

from __future__ import annotations

from typing import Optional, Tuple, Type, TypeVar

from pydantic import BaseModel

from assistant.retry_logic import ValidationResult, enforce_schema_with_retry
from assistant.schema import AssistantResponse
from models.model_manager import GenerationResult, ModelManager


T = TypeVar("T", bound=BaseModel)


def build_json_prompt(user_query: str) -> str:
    """Construct a prompt that strongly encourages strict JSON output."""

    return f"""
You are a JSON-only assistant.

Return a single JSON object with this exact structure:
{{
  "status": "ok" | "error",
  "message": "short explanation of the result",
  "data": {{ "any": "structured fields that may include numeric quality scores etc." }}
}}

Rules:
- Do NOT include any text outside the JSON.
- Do NOT include comments or markdown.
- Do NOT include trailing commas.

User query: {user_query}
""".strip()


def run_structured_call(
    manager: ModelManager,
    *,
    model_name: str,
    user_query: str,
    temperature: float = 0.0,
    schema_model: Type[T] = AssistantResponse,  # type: ignore[assignment]
) -> Tuple[ValidationResult[T], GenerationResult]:
    """Execute a schema-enforced call via Ollama with a single retry.

Returns:
    (validation_result, generation_result)
"""

    prompt = build_json_prompt(user_query)

    def generate() -> str:
        result = manager.send_prompt(
            model=model_name,
            prompt=prompt,
            temperature=temperature,
            stream=False,
        )
        nonlocal last_result
        last_result = result
        return result.response_text

    # Storage for the underlying GenerationResult from the latest attempt.
    last_result: Optional[GenerationResult] = None  # type: ignore[assignment]

    validation = enforce_schema_with_retry(
        generate_fn=generate,
        model_cls=schema_model,
    )

    if last_result is None:
        # This should not normally happen, but we guard for completeness.
        raise RuntimeError("No GenerationResult produced during structured call.")

    return validation, last_result


__all__ = ["run_structured_call", "build_json_prompt"]

