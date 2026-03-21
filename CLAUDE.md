# CLAUDE.md — git-context

## What is this project?
git-context is an open-source CLI + web tool that compresses GitHub repositories into token-budgeted, semantically structured markdown context files — optimized for feeding entire codebases to LLMs.

**User flow**: Paste a GitHub URL → tool shallow-clones the repo → filters out noise → extracts code structure via tree-sitter AST parsing → assembles a markdown document within a token budget (32k/64k/128k/200k) → user downloads or copies the result.

**No LLM calls. No external APIs. No storage. No auth. Pure static analysis.**

## Architecture

Single Python package with two interfaces:
1. **CLI**: `git-context generate https://github.com/user/repo` → outputs `repo-context.md`
2. **Web UI**: `git-context serve` → FastAPI serves React SPA + API on one port

```
git_context/               # Python package (pip install git-context)
├── cli.py                 # Click CLI with Rich terminal output
├── server.py              # FastAPI: API routes + serves built React frontend
├── config.py              # Constants, language maps, budget presets
├── pipeline/
│   ├── orchestrator.py    # Runs all phases, yields SSE events (async generator)
│   ├── clone.py           # Phase 1: git clone --depth 1, file scan
│   ├── filter.py          # Phase 2: dead weight removal, tier classification (T0-T5)
│   ├── graph.py           # Phase 3b: dependency graph + centrality scoring
│   ├── assemble.py        # Phase 4: token-budgeted markdown assembly
│   ├── models.py          # Dataclasses: FileInfo, CloneScanResult, FilterResult, etc.
│   └── errors.py          # GitContextError (user-facing errors)
├── extractors/
│   ├── base.py            # Abstract BaseExtractor with tier dispatch
│   ├── python_ext.py      # tree-sitter Python extractor
│   ├── javascript_ext.py  # tree-sitter JS/TS extractor
│   ├── rust_ext.py        # tree-sitter Rust extractor
│   ├── go_ext.py          # tree-sitter Go extractor
│   ├── java_ext.py        # tree-sitter Java extractor
│   └── generic_ext.py     # Regex fallback for all other languages
└── utils/
    ├── tokens.py           # tiktoken cl100k_base counting
    ├── tree.py             # File tree rendering
    └── cleanup.py          # /tmp cleanup

web/                        # React frontend (built output goes to git_context/web/static/)
├── src/
│   ├── App.tsx             # Single-page app, no routing
│   ├── stores/useGeneratorStore.ts  # Zustand state + SSE handling
│   └── components/generator/        # URLInput, BudgetSelector, ProgressStream, OutputPreview, etc.
├── vite.config.ts          # Build output: ../git_context/web/static
└── tailwind.config.ts
```

## Key dependencies (Python)
- tree-sitter>=0.24.0 + tree-sitter-python/javascript/typescript/rust/go/java
- tiktoken>=0.9.0
- click>=8.1, rich>=13.0
- fastapi>=0.115, uvicorn[standard]>=0.34, sse-starlette>=2.0

## Commands
- `.venv/Scripts/pip install -e ".[dev]"` — install in dev mode
- `.venv/Scripts/pytest tests/ -v` — run tests
- `.venv/Scripts/git-context generate <url>` — CLI
- `.venv/Scripts/git-context serve` — web UI on :3000
- `cd web && npm run dev` — frontend dev server
- `cd web && npm run build` — build frontend into git_context/web/static/
