"""Token counting with tiktoken (cl100k_base encoding)."""

from __future__ import annotations

import tiktoken

_encoder: tiktoken.Encoding | None = None


def get_encoder() -> tiktoken.Encoding:
    global _encoder
    if _encoder is None:
        _encoder = tiktoken.get_encoding("cl100k_base")
    return _encoder


def count_tokens(text: str) -> int:
    """Count tokens in text using cl100k_base encoding."""
    return len(get_encoder().encode(text, disallowed_special=()))
