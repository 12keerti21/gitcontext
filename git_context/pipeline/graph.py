"""Phase 3b: Build dependency graph and compute centrality scores."""

from __future__ import annotations

import os
from collections import defaultdict

from git_context.pipeline.models import DependencyGraph, FileInfo, FileTier

_RESOLVE_EXTENSIONS = (
    "", ".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs",
    "/index.js", "/index.ts", "/index.tsx",
)


def _normalize_path(path: str) -> str:
    return path.replace("\\", "/")


def _resolve_import(
    importer_path: str,
    import_str: str,
    all_paths: set[str],
) -> str | None:
    """Attempt to resolve an import string to a file path in the repo."""
    import_str = import_str.strip()

    # Skip obvious external packages
    if not import_str.startswith((".", "/", "src/", "lib/", "app/", "pkg/", "internal/")):
        # Could still be a repo-relative absolute import (Python: from foo.bar import ...)
        # Try converting dots to slashes
        if "." in import_str:
            as_path = import_str.replace(".", "/")
        else:
            as_path = import_str
    else:
        as_path = import_str

    # Relative import resolution
    if import_str.startswith("."):
        importer_dir = os.path.dirname(importer_path)
        # Handle Python relative: .models → ./models
        if import_str.startswith(".."):
            base = os.path.normpath(os.path.join(importer_dir, import_str.replace(".", "../", 1)))
        else:
            base = os.path.normpath(os.path.join(importer_dir, import_str.lstrip(".")))
        base = _normalize_path(base)
    else:
        base = as_path

    for ext in _RESOLVE_EXTENSIONS:
        candidate = _normalize_path(base + ext)
        if candidate in all_paths:
            return candidate

    return None


def build_dependency_graph(
    classified_files: dict[str, list[FileInfo]],
    import_map: dict[str, list[str]],
    repo_dir: str,
) -> DependencyGraph:
    """Build a file dependency graph from collected import data."""
    all_paths: set[str] = {
        fi.path.replace("\\", "/")
        for file_list in classified_files.values()
        for fi in file_list
    }

    edges: list[tuple[str, str]] = []
    in_degree: dict[str, int] = defaultdict(int)
    external_deps: list[str] = []
    external_seen: set[str] = set()

    for importer, imports in import_map.items():
        importer_norm = _normalize_path(importer)
        for imp in imports:
            resolved = _resolve_import(importer_norm, imp, all_paths)
            if resolved and resolved != importer_norm:
                edges.append((importer_norm, resolved))
                in_degree[resolved] += 1
            else:
                # External package — extract the top-level name
                top = imp.split("/")[0].split(".")[0].lstrip("_")
                if top and top not in external_seen:
                    external_seen.add(top)
                    external_deps.append(top)

    # Normalize in_degree so all nodes appear
    nodes = list(all_paths)
    for node in nodes:
        if node not in in_degree:
            in_degree[node] = 0

    # Compute centrality: normalize to 0–1
    max_deg = max(max(in_degree.values(), default=0), 1)
    centrality = {
        path: in_degree[path] / max_deg
        for path in nodes
    }

    # Group by top-level directory
    modules: dict[str, list[str]] = defaultdict(list)
    for path in nodes:
        parts = path.split("/")
        top = parts[0] if len(parts) > 1 else "."
        modules[top].append(path)

    return DependencyGraph(
        nodes=nodes,
        edges=list(dict.fromkeys(edges)),  # deduplicate
        in_degree=dict(in_degree),
        centrality=centrality,
        external_deps=sorted(external_deps),
        modules=dict(modules),
    )


def promote_by_centrality(
    classified: dict[str, list[FileInfo]],
    centrality: dict[str, float],
    threshold: float = 0.5,
) -> dict[str, list[FileInfo]]:
    """Move high-centrality T2 files into T1."""
    t2_key = FileTier.T2_SUPPORTING.value
    t1_key = FileTier.T1_CORE_SOURCE.value

    promoted: list[FileInfo] = []
    remaining: list[FileInfo] = []

    for fi in classified.get(t2_key, []):
        if centrality.get(fi.path.replace("\\", "/"), 0.0) >= threshold:
            promoted.append(fi)
        else:
            remaining.append(fi)

    if promoted:
        classified = dict(classified)
        classified[t2_key] = remaining
        classified[t1_key] = classified.get(t1_key, []) + promoted

    return classified


def render_dependency_text(graph: DependencyGraph, max_lines: int = 50) -> str:
    """Render a readable dependency map."""
    if not graph.edges:
        return "No internal dependencies detected.\n"

    # Build reverse map: imported → [importers]
    imported_by: dict[str, list[str]] = defaultdict(list)
    for importer, imported in graph.edges:
        imported_by[imported].append(importer)

    # Group by top-level directory, sorted by total centrality
    dir_scores: dict[str, float] = defaultdict(float)
    dir_files: dict[str, list[str]] = defaultdict(list)
    for path in graph.nodes:
        parts = path.split("/")
        top = parts[0] if len(parts) > 1 else "."
        dir_files[top].append(path)
        dir_scores[top] += graph.centrality.get(path, 0.0)

    sorted_dirs = sorted(dir_files.keys(), key=lambda d: -dir_scores[d])

    lines: list[str] = []
    line_count = 0

    for d in sorted_dirs:
        if line_count >= max_lines:
            break
        files_in_dir = sorted(dir_files[d], key=lambda p: -graph.centrality.get(p, 0))
        # Only show dirs with any imports
        relevant = [f for f in files_in_dir if f in imported_by or graph.in_degree.get(f, 0) > 0]
        if not relevant:
            continue

        lines.append(f"\n### {d}/ ({len(files_in_dir)} files)")
        line_count += 1

        for i, path in enumerate(relevant):
            if line_count >= max_lines:
                break
            is_last = i == len(relevant) - 1
            conn = "└── " if is_last else "├── "
            fname = path.split("/")[-1]
            importers = imported_by.get(path, [])
            if importers:
                by_list = ", ".join(p.split("/")[-1] for p in importers[:5])
                suffix = f" ← imported by: {by_list}"
                if len(importers) > 5:
                    suffix += f" +{len(importers) - 5} more"
            else:
                suffix = ""
            lines.append(f"{conn}{fname}{suffix}")
            line_count += 1

    if graph.external_deps:
        lines.append(f"\nExternal dependencies: {', '.join(graph.external_deps[:30])}")

    return "\n".join(lines)
