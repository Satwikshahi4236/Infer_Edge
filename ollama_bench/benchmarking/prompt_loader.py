"""Prompt loading utilities for benchmarks.

Supports loading prompts from:
- Plain-text files (one prompt per line)
- JSON files (list of strings)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, List


def load_prompts(path: str | Path) -> List[str]:
    """Load a list of prompts from a text or JSON file.
    
    Args:
        path: Path to a text file (one prompt per line) or JSON file (array of strings).
        
    Returns:
        List of prompt strings.
        
    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If JSON file doesn't contain a list of strings.
    """

    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Prompt file not found: {p}")
    
    # Check if it's a JSON file
    if p.suffix.lower() == '.json':
        return _load_prompts_json(p)
    else:
        return _load_prompts_text(p)


def _load_prompts_text(path: Path) -> List[str]:
    """Load prompts from a plain-text file (one per line)."""
    
    lines: List[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        text = raw.strip()
        if text:
            lines.append(text)
    return lines


def _load_prompts_json(path: Path) -> List[str]:
    """Load prompts from a JSON file (expects a list of strings)."""
    
    data = json.loads(path.read_text(encoding="utf-8"))
    
    if not isinstance(data, list):
        raise ValueError(f"JSON file must contain a list of prompts, got {type(data).__name__}")
    
    prompts: List[str] = []
    for item in data:
        if not isinstance(item, str):
            raise ValueError(f"All JSON items must be strings, got {type(item).__name__}")
        text = item.strip()
        if text:
            prompts.append(text)
    return prompts


def iter_prompts(path: str | Path) -> Iterable[str]:
    """Yield prompts lazily from a text or JSON file."""

    for prompt in load_prompts(path):
        yield prompt

