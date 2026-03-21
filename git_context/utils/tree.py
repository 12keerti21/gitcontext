"""File tree rendering utilities."""

from __future__ import annotations

import os
from collections import defaultdict


def render_file_tree(repo_dir: str, max_depth: int = 3) -> str:
    """Render a directory tree with file counts."""
    lines: list[str] = []
    repo_name = os.path.basename(repo_dir)
    lines.append(f"{repo_name}/")

    def _walk(current_dir: str, prefix: str, depth: int) -> None:
        if depth > max_depth:
            return
        try:
            entries = sorted(os.scandir(current_dir), key=lambda e: (not e.is_dir(), e.name.lower()))
        except PermissionError:
            return

        # Filter out .git
        entries = [e for e in entries if e.name != ".git"]

        for i, entry in enumerate(entries):
            is_last = i == len(entries) - 1
            connector = "└── " if is_last else "├── "
            extension = "    " if is_last else "│   "

            if entry.is_dir(follow_symlinks=False):
                # Count files in this directory
                file_count = sum(1 for _, _, files in os.walk(entry.path) for _ in files)
                lines.append(f"{prefix}{connector}{entry.name}/  ({file_count} files)")
                if depth < max_depth:
                    _walk(entry.path, prefix + extension, depth + 1)
            else:
                lines.append(f"{prefix}{connector}{entry.name}")

    _walk(repo_dir, "", 1)
    return "\n".join(lines)
