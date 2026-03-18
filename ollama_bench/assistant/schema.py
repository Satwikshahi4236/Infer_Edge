"""JSON schema / Pydantic models for structured assistant outputs.

This module defines a minimal example schema used by the validator and retry logic.
You can extend or replace `AssistantResponse` with task-specific fields as needed.
"""

from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class AssistantResponse(BaseModel):
    """Example structured response expected from the model."""

    status: str = Field(..., description="Outcome status, e.g. 'ok' or 'error'.")
    message: str = Field(..., description="Human-readable summary of the response.")
    data: Optional[Dict[str, Any]] = Field(
        default=None,
        description="Optional structured payload.",
    )


__all__ = ["AssistantResponse"]

