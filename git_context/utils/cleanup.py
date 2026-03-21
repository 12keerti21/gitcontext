"""Temp directory cleanup utilities."""

from __future__ import annotations

import shutil
import os


def cleanup_temp_dir(path: str) -> None:
    """Remove a temporary directory, ignoring errors."""
    if path and os.path.exists(path):
        shutil.rmtree(path, ignore_errors=True)
