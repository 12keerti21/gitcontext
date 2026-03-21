<div align="center">

<h1>⚡ git-context</h1>

<p><strong>Compress any GitHub repository into a single, token-budgeted context file — ready for Claude, GPT-4, Gemini, or any LLM.</strong></p>

<p>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.13-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python"></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI"></a>
  <a href="https://react.dev"><img src="https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React"></a>
  <a href="https://tree-sitter.github.io"><img src="https://img.shields.io/badge/tree--sitter-0.24%2B-4CAF50?style=flat-square" alt="tree-sitter"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-F59E0B?style=flat-square" alt="MIT License"></a>
</p>

<p>
  <a href="#-quick-start">Quick Start</a> ·
  <a href="#-how-it-works">How It Works</a> ·
  <a href="#-usage">Usage</a> ·
  <a href="#-web-ui">Web UI</a> ·
  <a href="#-api">API</a> ·
  <a href="#-development">Development</a>
</p>

</div>

---

## The Problem

You find a GitHub repo. Maybe it's a library you want to use, a codebase you need to debug, or an open-source project you're trying to understand. You open ChatGPT, Claude, or Gemini and want to ask something smart about it.

Now what?

- You can't paste the whole repo — it's too large for any context window
- You manually copy a few files — but you miss the ones that matter most
- You use a web search plugin — it skims READMEs and surfaces irrelevant snippets
- You spend 20 minutes cherry-picking files, lose context, start over

**The real problem:** LLMs are powerful at reasoning about code, but getting the *right* code into the context window is entirely manual, error-prone, and slow. Nobody has time to curate a repo before every conversation.

---

## The Solution

`git-context` automates that curation. It clones any GitHub repository, runs it through a 4-phase intelligence pipeline, and produces a **single structured Markdown file** that:

- Fits precisely within your chosen token budget (32k / 64k / 128k / 200k)
- Prioritizes the files that matter most using AST analysis and import-graph centrality
- Strips all noise — build artifacts, lock files, images, generated code, binaries
- Includes the right level of detail per file — full source for entry points, signatures for utilities, outlines for docs
- Is ready to paste directly into any LLM — no preprocessing, no chunking, no embeddings

The output isn't a raw dump. It's an **intelligently compressed representation** of the repository — architecture overview, dependency map, file tree, and ranked source content — all in one document.

---

## The Idea

You're on a GitHub repo page. Change one word in the URL:

```
https://github.com/expressjs/express
                 ↓
https://git-context.com/expressjs/express
```

The app detects the path, clones the repo, runs it through a 4-phase intelligence pipeline, and streams you a structured Markdown file that fits exactly within your LLM's context window. **No copy-paste. No forms. No API keys. No data stored.**

---

## What It Produces

```markdown
# Repository Context: express

## Meta
- Repository: https://github.com/expressjs/express
- Framework: Express.js
- Token budget: 128,000
- Files scanned: 412  →  Files analyzed: 89

## Architecture Overview
express is an Express.js project written primarily in js, ts.
The repository contains 89 analyzed files across 8 top-level modules.
Core source: 61 files. Test coverage: 14 test files.
Most-imported modules: lib, middleware, test.

## File Tree
## Module Dependency Map
## Entry Points & Configuration   ← full source
## Core Source                    ← AST-extracted signatures + bodies
## Supporting Modules             ← public API signatures only
## Test Coverage Summary          ← test names + docstrings
## Documentation Outline          ← heading structure only
```

Drop that file into any LLM and ask anything about the codebase.

---

## ✦ Features

| | Feature | Detail |
|---|---|---|
| **AST** | Tree-sitter Extraction | Real symbol parsing for Python, JS/TS, Rust, Go, Java — not regex guessing |
| **Graph** | Dependency Analysis | Import graph + in-degree centrality; high-centrality files auto-promoted |
| **Budget** | Token Control | 32k / 64k / 128k / 200k — mathematically bounded, never overflows |
| **Tiers** | 6-Level Classification | Files ranked T0→T5; budget allocated proportionally per importance |
| **Detection** | Framework Recognition | Reads entry files to detect 25+ frameworks (Next.js, FastAPI, Rails, Spring…) |
| **Languages** | 15+ Supported | AST extractors for major languages, regex fallback for everything else |
| **Streaming** | Live SSE Progress | Phase-by-phase progress streamed from server to browser in real time |
| **Privacy** | Zero Storage | Repos cloned to temp dirs, deleted immediately after processing |
| **Portable** | CLI + Web + API | Terminal tool, browser UI, and REST endpoint — all from one `pip install` |

---

## Pipeline Architecture

```
  GitHub URL
      │
      ▼
  ╔═══════════════════════════════════════════════════════╗
  ║  PHASE 1  ·  Clone & Scan                            ║
  ║                                                       ║
  ║  git clone --depth 1 --single-branch                 ║
  ║  → Walk filesystem → FileInfo(path, ext, size)       ║
  ║  → Detect entry points (main.py, index.js, go.mod…)  ║
  ║  → Measure language breakdown by byte count          ║
  ╚═══════════════════════════════╤═══════════════════════╝
                                  │  CloneScanResult
                                  ▼
  ╔═══════════════════════════════════════════════════════╗
  ║  PHASE 2  ·  Filter & Classify                       ║
  ║                                                       ║
  ║  Strip:  node_modules, dist, build, __pycache__,     ║
  ║          binaries, images, lock files, minified JS   ║
  ║          (40+ exclusion patterns, 40+ dir names)     ║
  ║                                                       ║
  ║  Rank remaining files into tiers:                    ║
  ║   T0 ████████░░  Entry points, README, configs  10%  ║
  ║   T1 ████████████████████████████  Core src     55%  ║
  ║   T2 ██████░░░░  Utils, helpers, middleware     15%  ║
  ║   T3 ██░░░░░░░░  Tests & specs                  5%  ║
  ║   T4 ██░░░░░░░░  Docs & markdown                5%  ║
  ║   T5 ░░░░░░░░░░  Generated / migrations     skipped  ║
  ╚═══════════════════════════════╤═══════════════════════╝
                                  │  FilterResult
                                  ▼
  ╔═══════════════════════════════════════════════════════╗
  ║  PHASE 3  ·  Parse & Extract                         ║
  ║                                                       ║
  ║  Per-tier extraction strategy:                       ║
  ║   T0 → verbatim source                               ║
  ║   T1 → docstring + imports + class/fn signatures     ║
  ║         + decorators + route handlers + small bodies ║
  ║   T2 → public API signatures only                    ║
  ║   T3 → test names + docstrings (no bodies)           ║
  ║   T4 → heading outline only                          ║
  ║   T5 → skip                                          ║
  ║                                                       ║
  ║  Build import graph → in-degree centrality           ║
  ║  Promote T2 files with centrality ≥ 0.5 → T1        ║
  ╚═══════════════════════════════╤═══════════════════════╝
                                  │  extractions + dep_graph
                                  ▼
  ╔═══════════════════════════════════════════════════════╗
  ║  PHASE 4  ·  Assemble Context                        ║
  ║                                                       ║
  ║  Sort each tier by centrality (hottest files first)  ║
  ║  Fill token budget section by section                ║
  ║  Detect framework from entry-point content           ║
  ║  Render structured Markdown document                 ║
  ╚═══════════════════════════════╤═══════════════════════╝
                                  │
                                  ▼
                        repo-context.md
                   (fits your token budget)
```

---

## Quick Start

**Requirements:** Python 3.11+, `git` on PATH

```bash
# 1. Clone and install
git clone https://github.com/RamachandraKulkarni/git-context.git
cd git-context
pip install -e .

# 2. Generate a context file
git-context generate https://github.com/expressjs/express -o express.md

# 3. Or launch the web UI
git-context serve
# → open http://localhost:3000
```

---

## Usage

### CLI

```bash
git-context generate <repo_url> [options]
```

| Option | Default | Description |
|:---|:---:|:---|
| `--budget` / `-b` | `128000` | Token budget: `32000` `64000` `128000` `200000` |
| `--output` / `-o` | stdout | Write output to a file path |
| `--no-tests` | — | Exclude test files from output |
| `--no-docs` | — | Exclude documentation files |
| `--verbose` / `-v` | — | Print detailed phase-by-phase logs |
| `--quiet` / `-q` | — | Suppress all output except the result |

**Examples:**

```bash
# Slim context for a quick chat
git-context generate https://github.com/tiangolo/fastapi \
  --budget 32000 --no-tests --no-docs --output fastapi.md

# Verbose mode to debug pipeline behaviour
git-context generate https://github.com/rust-lang/cargo --verbose

# Pipe straight into pbcopy / xclip
git-context generate https://github.com/pallets/flask -q | pbcopy
```

---

## Web UI

```bash
git-context serve              # default: http://localhost:3000
git-context serve --port 8080  # custom port
```

**URL shortcut** — works locally the same way it works on the hosted site:

```
github.com/owner/repo   →   localhost:3000/owner/repo
```

Navigate to any `/{owner}/{repo}` path and generation starts automatically. Browser history (back/forward) is fully supported.

---

## API

The server exposes one streaming endpoint plus a health check.

### `GET /api/stream`

Streams pipeline progress and the final result as [Server-Sent Events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events).

**Query parameters**

| Parameter | Type | Required | Description |
|:---|:---:|:---:|:---|
| `repo_url` | string | ✓ | Full GitHub HTTPS URL |
| `budget` | integer | — | Token budget (default `128000`) |
| `include_tests` | boolean | — | Include test files (default `true`) |
| `include_docs` | boolean | — | Include docs (default `true`) |

**Event stream**

```
event: phase
data: {"phase": "clone|filter|parse|assemble", "message": "...", "progress": 0.35}

event: complete
data: {
  "content": "# Repository Context: ...",
  "stats": {
    "total_files": 412,
    "filtered_files": 89,
    "actual_tokens": 118432,
    "compression_ratio": 8.3,
    "processing_time_ms": 4201
  }
}

event: error
data: {"message": "Repository too large (> 500 MB)"}
```

**curl example**

```bash
curl -N --header "Accept: text/event-stream" \
  "http://localhost:3000/api/stream?repo_url=https://github.com/expressjs/express&budget=64000"
```

### `GET /api/health`

```json
{ "status": "ok", "version": "0.1.0" }
```

---

## Language Support

<table>
<thead>
<tr><th>Language</th><th>Extensions</th><th>Extractor</th></tr>
</thead>
<tbody>
<tr><td><strong>Python</strong></td><td><code>.py</code> <code>.pyi</code></td><td>tree-sitter — classes, functions, decorators, FastAPI/Flask routes</td></tr>
<tr><td><strong>JavaScript</strong></td><td><code>.js</code> <code>.jsx</code> <code>.mjs</code> <code>.cjs</code></td><td>tree-sitter — functions, classes, named exports</td></tr>
<tr><td><strong>TypeScript</strong></td><td><code>.ts</code> <code>.tsx</code> <code>.mts</code> <code>.cts</code></td><td>tree-sitter — interfaces, type aliases, classes</td></tr>
<tr><td><strong>Rust</strong></td><td><code>.rs</code></td><td>tree-sitter — structs, impls, fns, traits, pub items</td></tr>
<tr><td><strong>Go</strong></td><td><code>.go</code></td><td>tree-sitter — funcs, types, interfaces, methods</td></tr>
<tr><td><strong>Java</strong></td><td><code>.java</code></td><td>tree-sitter — classes, methods, annotations</td></tr>
<tr><td>Ruby, C, C++, C#, Swift, Kotlin, PHP, Scala, Lua, Shell</td><td>various</td><td>Regex signature extraction</td></tr>
<tr><td>YAML, TOML, JSON, SQL, GraphQL, HCL, Terraform, Markdown</td><td>various</td><td>Full text, budget-capped</td></tr>
</tbody>
</table>

---

## Token Budget Allocation

Every run distributes the total budget across sections. The most critical content always wins space first.

```
T0  Entry Points & Config    ████████░░░░░░░░░░░░  10%  verbatim source
T1  Core Source              ██████████████████░░  55%  AST signatures + bodies
T2  Supporting Modules       ██████░░░░░░░░░░░░░░  15%  public API only
T3  Test Coverage            ██░░░░░░░░░░░░░░░░░░   5%  names + docstrings
T4  Documentation            ██░░░░░░░░░░░░░░░░░░   5%  heading outline
    Meta + Tree + Dep Map    ░░░░░░░░░░░░░░░░░░░░   5%  always included
    Buffer                   ░░░░░░░░░░░░░░░░░░░░   5%  headroom

If a tier has zero files → its allocation rolls into T1.
Files within each tier are sorted by import centrality (hottest first).
```

---

## Project Structure

```
git-context/
├── git_context/               Python package
│   ├── cli.py                 Click CLI: generate · serve · version
│   ├── server.py              FastAPI app + SSE streaming endpoint
│   ├── config.py              Language map, budget presets, limits
│   │
│   ├── pipeline/
│   │   ├── orchestrator.py    Wires all phases → SSE event generator
│   │   ├── clone.py           Phase 1: async shallow git clone + file scan
│   │   ├── filter.py          Phase 2: exclusion rules + tier classification
│   │   ├── graph.py           Phase 3b: import graph + centrality scoring
│   │   ├── assemble.py        Phase 4: token-budgeted markdown assembly
│   │   ├── models.py          FileInfo · FileTier · AssemblyResult · …
│   │   └── errors.py          GitContextError
│   │
│   ├── extractors/
│   │   ├── base.py            BaseExtractor ABC + tier-dispatch logic
│   │   ├── python_ext.py      tree-sitter Python
│   │   ├── javascript_ext.py  tree-sitter JS / TS
│   │   ├── rust_ext.py        tree-sitter Rust
│   │   ├── go_ext.py          tree-sitter Go
│   │   ├── java_ext.py        tree-sitter Java
│   │   └── generic_ext.py     Regex fallback (all other languages)
│   │
│   ├── utils/
│   │   ├── tokens.py          tiktoken cl100k_base counter (cached)
│   │   ├── tree.py            ASCII file-tree renderer (max depth 3)
│   │   └── cleanup.py         Temp directory lifecycle management
│   │
│   └── web/static/            Compiled React SPA — served by FastAPI
│
├── web/                       React + Vite frontend source
│   ├── src/
│   │   ├── App.tsx            URL-path detection + popstate routing
│   │   ├── stores/
│   │   │   └── useGeneratorStore.ts   Zustand + EventSource SSE client
│   │   └── components/
│   │       ├── generator/     URLInput · BudgetSelector · OptionsPanel
│   │       │                  GenerateButton · ProgressStream · StatsCard
│   │       │                  OutputPreview (tabs: Preview / Raw)
│   │       └── ui/            shadcn/ui — Button · Tabs · Progress · …
│   ├── vite.config.ts         Builds → ../git_context/web/static/
│   └── package.json
│
├── tests/
│   ├── test_filter.py         Tier classification unit tests
│   ├── test_extractors.py     Per-language AST extraction tests
│   ├── test_assemble.py       Budget allocation + assembly tests
│   └── test_clone.py          Clone validation tests
│
└── pyproject.toml             hatchling build · deps · entry point
```

---

## Development

```bash
# Install with dev extras
pip install -e ".[dev]"

# Run the test suite
pytest

# Lint and auto-fix
ruff check . --fix
ruff format .
```

**Frontend dev loop** (hot-reload UI against live backend):

```bash
# Terminal 1 — Python backend on :3000
git-context serve

# Terminal 2 — Vite dev server (proxies /api → :3000)
cd web && npm run dev     # → http://localhost:5173
```

**Rebuild frontend for production:**

```bash
cd web && npm run build   # outputs to ../git_context/web/static/
```

---

## Safety Limits

| Guard | Value |
|:---|---:|
| Max repository size | 500 MB |
| Max single file size | 1 MB |
| Max files after filtering | 5,000 |
| Git clone timeout | 60 s |
| Full pipeline timeout | 300 s |
| Temp directory lifetime | Deleted immediately on completion |

---

## Roadmap

- [ ] Private repository support via GitHub PAT
- [ ] GitLab / Bitbucket / any public git remote
- [ ] `--branch` / `--tag` flag to target non-default refs
- [ ] Incremental updates — diff-based re-generation
- [ ] Output format adapters: XML (Claude), plain text, JSON
- [ ] Cloud-hosted at `git-context.com`

---

## Contributing

PRs are welcome. For significant changes please open an issue first to discuss.

```bash
git checkout -b feat/your-feature
# ... make changes, add tests ...
pytest
# open a pull request
```

---

## License

[MIT](LICENSE) — free to use, modify, and distribute.

<div align="center">
<br/>
<sub>Built with <a href="https://tree-sitter.github.io">tree-sitter</a> · <a href="https://fastapi.tiangolo.com">FastAPI</a> · <a href="https://react.dev">React</a> · <a href="https://github.com/openai/tiktoken">tiktoken</a></sub>
</div>
