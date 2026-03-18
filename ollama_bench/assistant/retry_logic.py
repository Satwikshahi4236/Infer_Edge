"""Retry logic for schema-enforced assistant outputs.

This module implements a single retry when validation fails. If the second
attempt also fails, the error is surfaced to the caller.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Generic, Optional, Tuple, Type, TypeVar

from pydantic import BaseModel

from assistant.validator import validate_response


T = TypeVar("T", bound=BaseModel)


@dataclass
class ValidationResult(Generic[T]):
    """Result of enforcing a Pydantic schema with a single retry."""

    parsed: Optional[T]
    error: Optional[Exception]
    attempts: int

    @property
    def ok(self) -> bool:
        return self.parsed is not None and self.error is None


def enforce_schema_with_retry(
    *,
    generate_fn: Callable[[], str],
    model_cls: Type[T],
) -> ValidationResult[T]:
    """Call `generate_fn` and enforce `model_cls` schema, retrying once on failure."""

    # First attempt
    raw = generate_fn()
    parsed, error = validate_response(raw, model_cls)
    if error is None and parsed is not None:
        return ValidationResult(parsed=parsed, error=None, attempts=1)

    # Single retry
    raw_retry = generate_fn()
    parsed_retry, error_retry = validate_response(raw_retry, model_cls)
    if error_retry is None and parsed_retry is not None:
        return ValidationResult(parsed=parsed_retry, error=None, attempts=2)

    # Both attempts failed; return the last error.
    return ValidationResult(parsed=None, error=error_retry, attempts=2)


__all__ = ["ValidationResult", "enforce_schema_with_retry"]

