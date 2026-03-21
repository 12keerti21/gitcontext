"""Pipeline orchestrator — runs all phases and yields SSE events."""

from __future__ import annotations

import os
import shutil
import time
from typing import AsyncGenerator

from git_context.config import LANGUAGE_MAP, PIPELINE_TIMEOUT
from git_context.pipeline.errors import GitContextError


async def run_pipeline(
    repo_url: str,
    token_budget: int = 128_000,
    include_tests: bool = True,
    include_docs: bool = True,
) -> AsyncGenerator[dict, None]:
    """Run the full pipeline, yielding progress events.

    Event format:
      phase:    {"event": "phase",    "data": {"phase": str, "message": str, "progress": float}}
      complete: {"event": "complete", "data": {"content": str, "stats": dict}}
      error:    {"event": "error",    "data": {"message": str}}
    """
    from git_context.pipeline.clone import clone_and_scan
    from git_context.pipeline.filter import filter_and_classify
    from git_context.pipeline.graph import (
        build_dependency_graph,
        promote_by_centrality,
        render_dependency_text,
    )
    from git_context.pipeline.assemble import assemble_context
    from git_context.extractors import get_extractor

    temp_dir: str | None = None
    start_time = time.time()

    try:
        # ── Phase 1: Clone & Scan ─────────────────────────────────────────────
        yield _event("phase", phase="clone", message="Cloning repository...", progress=0.05)

        scan_result = await clone_and_scan(repo_url)
        temp_dir = scan_result.temp_dir

        yield _event(
            "phase",
            phase="clone",
            message=(
                f"Cloned {scan_result.total_files:,} files "
                f"({_fmt_bytes(scan_result.total_size_bytes)}) "
                f"in {scan_result.clone_duration_ms / 1000:.1f}s"
            ),
            progress=0.20,
            duration_ms=scan_result.clone_duration_ms,
        )

        # ── Phase 2: Filter & Classify ────────────────────────────────────────
        yield _event("phase", phase="filter", message="Filtering and classifying...", progress=0.25)

        filter_result = filter_and_classify(
            scan_result.files,
            scan_result.entry_points,
            include_tests=include_tests,
            include_docs=include_docs,
        )
        total_kept = sum(filter_result.tier_counts.values())

        tier_summary = ", ".join(
            f"{k}:{v}" for k, v in sorted(filter_result.tier_counts.items()) if v > 0
        )
        yield _event(
            "phase",
            phase="filter",
            message=(
                f"{scan_result.total_files:,} files → {total_kept:,} relevant "
                f"(excluded: {filter_result.excluded_count:,}) [{tier_summary}]"
            ),
            progress=0.35,
        )

        # ── Phase 3: Parse & Extract ──────────────────────────────────────────
        yield _event("phase", phase="parse", message="Parsing source files...", progress=0.40)

        extractions: dict[str, str] = {}
        import_map: dict[str, list[str]] = {}
        parsed = 0

        from git_context.pipeline.models import FileTier

        for tier_key, file_list in filter_result.classified.items():
            tier = FileTier(tier_key)
            for fi in file_list:
                full_path = os.path.join(scan_result.repo_dir, fi.path)
                try:
                    with open(full_path, encoding="utf-8", errors="replace") as f:
                        source = f.read()
                except Exception:
                    continue

                if "\x00" in source[:1024]:
                    continue

                lang = LANGUAGE_MAP.get(fi.extension)
                extractor = get_extractor(lang)

                try:
                    extractions[fi.path] = extractor.extract_by_tier(source, fi.path, tier)
                except Exception:
                    extractions[fi.path] = f"# {fi.path} (extraction failed)"

                if tier in (
                    FileTier.T0_ENTRY_CONFIG,
                    FileTier.T1_CORE_SOURCE,
                    FileTier.T2_SUPPORTING,
                ):
                    try:
                        import_map[fi.path] = extractor.extract_imports(source)
                    except Exception:
                        import_map[fi.path] = []

                parsed += 1
                if parsed % 50 == 0:
                    yield _event(
                        "phase",
                        phase="parse",
                        message=f"Parsed {parsed}/{total_kept} files...",
                        progress=0.40 + (0.30 * parsed / max(total_kept, 1)),
                    )

        # Build dependency graph
        dep_graph = build_dependency_graph(
            filter_result.classified, import_map, scan_result.repo_dir
        )
        filter_result.classified = promote_by_centrality(
            filter_result.classified, dep_graph.centrality
        )

        yield _event(
            "phase",
            phase="parse",
            message=(
                f"Parsed {parsed} files, "
                f"{len(dep_graph.edges)} dependency edges, "
                f"{len(dep_graph.external_deps)} external deps"
            ),
            progress=0.75,
        )

        # ── Phase 3c: Semantic Analysis ───────────────────────────────────────
        yield _event("phase", phase="analyze", message="Running semantic analysis...", progress=0.76)

        try:
            from git_context.pipeline.semantic import run_semantic_analysis
            semantic_result = run_semantic_analysis(
                classified_files=filter_result.classified,
                repo_dir=scan_result.repo_dir,
                import_map=import_map,
            )
            fn_count = sum(len(m.functions) for m in semantic_result.modules.values())
            layer_count = len(semantic_result.architectural_layers)
            yield _event(
                "phase",
                phase="analyze",
                message=(
                    f"Analyzed {fn_count:,} functions across {len(semantic_result.modules):,} files, "
                    f"{layer_count} architectural layers detected"
                ),
                progress=0.80,
            )
        except Exception:
            semantic_result = None
            yield _event("phase", phase="analyze", message="Semantic analysis skipped", progress=0.80)

        # ── Phase 4: Assemble ─────────────────────────────────────────────────
        yield _event(
            "phase",
            phase="assemble",
            message=f"Assembling context (target: {token_budget // 1000}k tokens)...",
            progress=0.82,
        )

        repo_name = repo_url.rstrip("/").split("/")[-1]
        if repo_name.endswith(".git"):
            repo_name = repo_name[:-4]

        result = assemble_context(
            repo_url=repo_url,
            repo_name=repo_name,
            scan_result=scan_result,
            filter_result=filter_result,
            extractions=extractions,
            dep_graph=dep_graph,
            centrality=dep_graph.centrality,
            token_budget=token_budget,
            semantic_result=semantic_result,
        )

        total_ms = int((time.time() - start_time) * 1000)

        yield _event(
            "phase",
            phase="assemble",
            message=(
                f"Done — {result.actual_tokens:,} tokens "
                f"({result.compression_ratio:.1f}x compression)"
            ),
            progress=1.0,
            duration_ms=total_ms,
        )

        yield {
            "event": "complete",
            "data": {
                "content": result.content,
                "stats": {
                    "total_files": scan_result.total_files,
                    "filtered_files": total_kept,
                    "actual_tokens": result.actual_tokens,
                    "compression_ratio": round(result.compression_ratio, 1),
                    "processing_time_ms": total_ms,
                    "tier_counts": filter_result.tier_counts,
                    "exclusion_reasons": filter_result.exclusion_reasons,
                    "budget_trimmed": len(result.truncated_files),
                },
            },
        }

    except GitContextError as exc:
        yield {"event": "error", "data": {"message": str(exc)}}
    except Exception as exc:
        yield {"event": "error", "data": {"message": f"Unexpected error: {exc}"}}
    finally:
        if temp_dir:
            shutil.rmtree(temp_dir, ignore_errors=True)


def _event(event_type: str, **data) -> dict:
    return {"event": event_type, "data": data}


def _fmt_bytes(n: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n //= 1024
    return f"{n:.1f} TB"
