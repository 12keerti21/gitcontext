"""Phase 4: Token-budgeted markdown assembly."""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone

from git_context import __version__
from git_context.pipeline.graph import DependencyGraph, render_dependency_text
from git_context.pipeline.models import AssemblyResult, CloneScanResult, FileTier, FilterResult
from git_context.pipeline.semantic import SemanticAnalysisResult
from git_context.utils.tokens import count_tokens
from git_context.utils.tree import render_file_tree

# Budget allocation percentages
BUDGET_ALLOC = {
    "overview": 0.03,
    "dep_map": 0.02,
    "T0": 0.10,
    "T1": 0.55,
    "T2": 0.15,
    "T3": 0.05,
    "T4": 0.05,
    "buffer": 0.05,
}

FRAMEWORK_CHECKS = [
    # (entry_file_lower, keyword_in_content, framework_name)
    ("package.json", '"next"', "Next.js"),
    ("package.json", '"nuxt"', "Nuxt.js"),
    ("package.json", '"react"', "React"),
    ("package.json", '"vue"', "Vue.js"),
    ("package.json", '"svelte"', "SvelteKit"),
    ("package.json", '"express"', "Express.js"),
    ("package.json", '"fastify"', "Fastify"),
    ("package.json", '"hono"', "Hono"),
    ("package.json", '"koa"', "Koa"),
    ("package.json", '"nestjs"', "NestJS"),
    ("package.json", '"@angular/core"', "Angular"),
    ("pyproject.toml", '"django"', "Django"),
    ("pyproject.toml", '"fastapi"', "FastAPI"),
    ("pyproject.toml", '"flask"', "Flask"),
    ("pyproject.toml", '"starlette"', "Starlette"),
    ("pyproject.toml", "django", "Django"),
    ("pyproject.toml", "fastapi", "FastAPI"),
    ("pyproject.toml", "flask", "Flask"),
    ("setup.py", "django", "Django"),
    ("setup.py", "fastapi", "FastAPI"),
    ("setup.py", "flask", "Flask"),
    ("requirements.txt", "django", "Django"),
    ("requirements.txt", "fastapi", "FastAPI"),
    ("requirements.txt", "flask", "Flask"),
    ("cargo.toml", "actix-web", "Actix-web (Rust)"),
    ("cargo.toml", "axum", "Axum (Rust)"),
    ("cargo.toml", "rocket", "Rocket (Rust)"),
    ("go.mod", "gin-gonic/gin", "Gin (Go)"),
    ("go.mod", "labstack/echo", "Echo (Go)"),
    ("go.mod", "gofiber/fiber", "Fiber (Go)"),
    ("pom.xml", "spring-boot", "Spring Boot"),
    ("build.gradle", "spring-boot", "Spring Boot"),
    ("gemfile", "rails", "Ruby on Rails"),
    ("mix.exs", "phoenix", "Phoenix (Elixir)"),
]


def allocate_budget(tier_counts: dict[str, int], total_budget: int) -> dict[str, int]:
    """Distribute tokens across sections based on tier counts."""
    alloc = {k: int(total_budget * v) for k, v in BUDGET_ALLOC.items()}

    # Redistribute underflow from tiers with few files
    redistributable = 0
    for tier in ("T3", "T4"):
        if tier_counts.get(tier, 0) == 0:
            redistributable += alloc.pop(tier, 0)
    alloc["T1"] = alloc.get("T1", 0) + redistributable

    return alloc


def detect_framework(
    entry_points: list[str],
    language_breakdown: dict,
    repo_dir: str,
) -> str:
    """Best-effort framework detection from entry point files."""
    entry_lower = {ep.lower() for ep in entry_points}
    entry_map = {os.path.basename(ep).lower(): ep for ep in entry_points}

    for file_key, keyword, framework in FRAMEWORK_CHECKS:
        if file_key in entry_map:
            try:
                full_path = os.path.join(repo_dir, entry_map[file_key])
                with open(full_path, encoding="utf-8", errors="replace") as f:
                    content = f.read().lower()
                if keyword.lower() in content:
                    return framework
            except OSError:
                pass

    # Fallback: primary language by byte count
    if language_breakdown:
        primary_ext = max(language_breakdown, key=lambda k: language_breakdown[k].total_bytes)
        lang_names = {
            ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
            ".rs": "Rust", ".go": "Go", ".java": "Java", ".rb": "Ruby",
            ".cs": "C#", ".cpp": "C++", ".c": "C", ".kt": "Kotlin",
            ".swift": "Swift", ".php": "PHP", ".scala": "Scala",
        }
        return lang_names.get(primary_ext, primary_ext.lstrip(".").capitalize())

    return "Unknown"


def generate_architecture_summary(
    repo_name: str,
    framework: str,
    language_breakdown: dict,
    entry_points: list[str],
    dep_graph: DependencyGraph,
    tier_counts: dict[str, int],
) -> str:
    """Generate a template-based architecture overview (no LLM)."""
    total_files = sum(tier_counts.values())
    core_files = tier_counts.get("T1", 0) + tier_counts.get("T0", 0)
    test_files = tier_counts.get("T3", 0)
    doc_files = tier_counts.get("T4", 0)

    # Top languages
    sorted_langs = sorted(
        language_breakdown.items(),
        key=lambda x: x[1].total_bytes,
        reverse=True,
    )
    top_langs = [ext.lstrip(".") for ext, _ in sorted_langs[:4] if ext]
    lang_str = ", ".join(top_langs) if top_langs else "mixed"

    # Module count
    module_count = len(dep_graph.modules)
    edge_count = len(dep_graph.edges)
    ext_dep_count = len(dep_graph.external_deps)

    # Top modules by centrality
    top_modules = sorted(
        dep_graph.modules.keys(),
        key=lambda m: sum(dep_graph.centrality.get(f, 0) for f in dep_graph.modules[m]),
        reverse=True,
    )[:3]
    top_module_str = ", ".join(top_modules) if top_modules else "root"

    lines = [
        f"**{repo_name}** is a {framework} project written primarily in {lang_str}.",
        f"The repository contains {total_files:,} analyzed files organized across {module_count} top-level modules.",
        f"Core source files: {core_files:,}."
        + (f" Test coverage: {test_files:,} test files." if test_files else "")
        + (f" Documentation: {doc_files:,} files." if doc_files else ""),
    ]

    if edge_count > 0:
        lines.append(
            f"The dependency graph contains {edge_count:,} internal import edges"
            + (f", with {ext_dep_count} external dependencies." if ext_dep_count else ".")
        )

    if top_modules:
        lines.append(f"Most-imported modules: {top_module_str}.")

    entry_basenames = [os.path.basename(ep) for ep in entry_points[:5]]
    if entry_basenames:
        lines.append(f"Entry points detected: {', '.join(entry_basenames)}.")

    return " ".join(lines)


def _section(title: str, content: str, lang: str = "") -> str:
    """Build a markdown section."""
    if not content.strip():
        return ""
    fence = f"```{lang}" if lang else "```"
    return f"## {title}\n\n{fence}\n{content}\n```\n\n"


def _plain_section(title: str, content: str) -> str:
    if not content.strip():
        return ""
    return f"## {title}\n\n{content}\n\n"


def _render_semantic_section(semantic: SemanticAnalysisResult) -> str:
    """Render the architectural layers, data flow, and hotspots section."""
    lines: list[str] = []

    # Architectural layers
    layers = {
        role: files for role, files in semantic.architectural_layers.items()
        if files and role not in ("unknown", "utility")
    }
    if layers:
        lines.append("### Detected Layers\n")
        role_order = [
            "route_handler", "controller", "middleware", "service",
            "repository", "model", "serializer", "validator",
            "factory", "observer", "scheduler", "config", "cli_command",
        ]
        for role in role_order:
            if role not in layers:
                continue
            files = layers[role]
            label = role.replace("_", " ").title()
            sample = ", ".join(f"`{f}`" for f in files[:4])
            if len(files) > 4:
                sample += f" +{len(files) - 4} more"
            lines.append(f"- **{label}** ({len(files)} files): {sample}")
        lines.append("")

    # Data flow chains
    if semantic.data_flow_chains:
        lines.append("### Data Flow\n")
        lines.append("```")
        for chain in semantic.data_flow_chains[:3]:
            lines.append(" → ".join(chain))
        lines.append("```\n")

    # Hotspots
    if semantic.hotspots:
        lines.append("### Hotspots (most connected)\n")
        for i, fp in enumerate(semantic.hotspots[:5], 1):
            mod = semantic.modules.get(fp)
            summary = f" — {mod.summary_line}" if mod else ""
            lines.append(f"{i}. `{fp}`{summary}")
        lines.append("")

    return "\n".join(lines)


def assemble_context(
    repo_url: str,
    repo_name: str,
    scan_result: CloneScanResult,
    filter_result: FilterResult,
    extractions: dict[str, str],
    dep_graph: DependencyGraph,
    centrality: dict[str, float],
    token_budget: int,
    semantic_result: SemanticAnalysisResult | None = None,
) -> AssemblyResult:
    """Assemble the final markdown context document."""
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    framework = detect_framework(
        scan_result.entry_points, scan_result.language_breakdown, scan_result.repo_dir
    )
    arch_summary = generate_architecture_summary(
        repo_name, framework, scan_result.language_breakdown,
        scan_result.entry_points, dep_graph, filter_result.tier_counts,
    )
    file_tree = render_file_tree(scan_result.repo_dir, max_depth=3)
    dep_text = render_dependency_text(dep_graph)

    budget = allocate_budget(filter_result.tier_counts, token_budget)

    # Sort files within tiers by centrality (descending)
    def sorted_by_centrality(tier_key: str) -> list:
        files = filter_result.classified.get(tier_key, [])
        return sorted(files, key=lambda f: -centrality.get(f.path.replace("\\", "/"), 0.0))

    # Build sections
    meta_lines = [
        f"- **Repository**: [{repo_url}]({repo_url})",
        f"- **Framework**: {framework}",
        f"- **Generated**: {now}",
        f"- **Token budget**: {token_budget:,}",
        f"- **Files scanned**: {scan_result.total_files:,}",
        f"- **Files analyzed**: {sum(filter_result.tier_counts.values()):,}",
    ]
    meta = "\n".join(meta_lines)

    semantic_section = _render_semantic_section(semantic_result) if semantic_result else ""

    parts: list[str] = [
        f"# Repository Context: {repo_name}\n\n",
        _plain_section("Meta", meta),
        _plain_section("Architecture Overview", arch_summary),
        _section("File Tree", file_tree),
        _plain_section("Module Dependency Map", dep_text),
    ]
    if semantic_section:
        parts.append(_plain_section("Architectural Layers & Hotspots", semantic_section))

    section_tokens: dict[str, int] = {}
    truncated_files: list[str] = []

    def add_tier_section(
        tier_key: str,
        section_title: str,
        tier_budget: int,
        lang: str = "",
    ) -> None:
        files = sorted_by_centrality(tier_key)
        if not files:
            return
        used = 0
        chunk_lines: list[str] = []
        skipped = 0
        for fi in files:
            text = extractions.get(fi.path, "")
            if not text:
                continue
            toks = count_tokens(text)
            if used + toks > tier_budget and used > 0:
                truncated_files.append(fi.path)
                skipped += 1
            else:
                # Build semantic annotation for file header
                annotation = ""
                if semantic_result and fi.path in semantic_result.modules:
                    mod = semantic_result.modules[fi.path]
                    role = mod.primary_role.value.replace("_", " ")
                    effects = [e.value for e in mod.side_effect_profile
                               if e.value != "pure"]
                    callers = sum(len(fn.called_by) for fn in mod.functions)
                    parts_ann = [role]
                    if effects:
                        parts_ann.append(", ".join(effects[:2]))
                    if callers > 0:
                        parts_ann.append(f"called by {callers}")
                    annotation = " · ".join(parts_ann)

                header = f"### {fi.path}"
                if annotation:
                    header += f" [{annotation}]"
                chunk_lines.append(f"{header}\n\n```{lang}\n{text}\n```")
                used += toks
        if skipped:
            chunk_lines.append(f"\n*... {skipped} more files truncated to fit token budget.*")
        if chunk_lines:
            section_tokens[tier_key] = used
            parts.append(f"## {section_title}\n\n" + "\n\n".join(chunk_lines) + "\n\n")

    add_tier_section("T0", "Entry Points & Configuration", budget.get("T0", 0))
    add_tier_section("T1", "Core Source", budget.get("T1", 0))
    add_tier_section("T2", "Supporting Modules", budget.get("T2", 0))
    add_tier_section("T3", "Test Coverage Summary", budget.get("T3", 0))
    add_tier_section("T4", "Documentation Outline", budget.get("T4", 0))

    parts.append(f"\n---\n*Generated by [git-context](https://github.com/RamachandraKulkarni/git-context) v{__version__}*\n")

    content = "".join(parts)
    actual_tokens = count_tokens(content)

    # Rough compression ratio: estimate original content size as tokens
    approx_original_tokens = scan_result.total_size_bytes // 4
    compression_ratio = approx_original_tokens / max(actual_tokens, 1)

    return AssemblyResult(
        content=content,
        actual_tokens=actual_tokens,
        compression_ratio=compression_ratio,
        section_tokens=section_tokens,
        truncated_files=truncated_files,
    )
