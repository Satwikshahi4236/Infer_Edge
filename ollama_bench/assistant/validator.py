"""Validation helpers for structured assistant outputs.

These utilities assume the model is instructed to reply with a JSON object that
matches a Pydantic model such as `AssistantResponse`.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Tuple, Type, TypeVar

from pydantic import BaseModel, ValidationError


T = TypeVar("T", bound=BaseModel)


def parse_json_maybe(text: str) -> Dict[str, Any]:
    """Attempt to parse a JSON object from the given text.

If the model returns extra commentary, callers can implement custom extraction
here; for now we assume the entire string is valid JSON.
"""

    return json.loads(text)


def validate_response(
    text: str,
    model_cls: Type[T],
) -> Tuple[T, None] | Tuple[None, Exception]:
    """Validate raw model text against the given Pydantic model.

Returns a tuple of `(parsed_model, None)` on success, or `(None, error)` on failure.
"""

    try:
        payload = parse_json_maybe(text)
        parsed = model_cls.model_validate(payload)
        return parsed, None
    except (json.JSONDecodeError, ValidationError) as exc:
        return None, exc


__all__ = ["validate_response", "parse_json_maybe"]

