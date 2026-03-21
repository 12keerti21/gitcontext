"""FastAPI server — serves the API and the built React frontend."""

from __future__ import annotations

import json
import os
import time
import threading
from collections import defaultdict
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sse_starlette.sse import EventSourceResponse

from git_context import __version__
from git_context.config import LLM_PROFILES, LLM_CATEGORIES, DEFAULT_MODEL

app = FastAPI(
    title="git-context",
    description="Compress GitHub repos into LLM-ready context",
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Optional rate limiting ────────────────────────────────────────────────────

RATE_LIMIT_ENABLED = os.environ.get("RATE_LIMIT_ENABLED", "false").lower() == "true"
_ip_requests: dict[str, list[float]] = defaultdict(list)
_request_count = 0
RATE_LIMIT_MAX = 10
RATE_LIMIT_WINDOW = 3600  # 1 hour


def _check_rate_limit(ip: str) -> bool:
    """Return True if the request is allowed."""
    global _request_count
    now = time.time()
    cutoff = now - RATE_LIMIT_WINDOW

    _ip_requests[ip] = [t for t in _ip_requests[ip] if t > cutoff]
    if len(_ip_requests[ip]) >= RATE_LIMIT_MAX:
        return False
    _ip_requests[ip].append(now)

    _request_count += 1
    if _request_count % 100 == 0:
        # Prune old entries
        for k in list(_ip_requests.keys()):
            _ip_requests[k] = [t for t in _ip_requests[k] if t > cutoff]
    return True


# ── API routes ────────────────────────────────────────────────────────────────

@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.get("/api/models")
async def get_models() -> dict:
    """Return the full LLM profiles and categories for the frontend."""
    return {
        "profiles": {
            key: {
                "name": p.name,
                "provider": p.provider,
                "context_window": p.context_window,
                "recommended_budget": p.recommended_budget,
                "category": p.category,
            }
            for key, p in LLM_PROFILES.items()
        },
        "categories": LLM_CATEGORIES,
        "default": DEFAULT_MODEL,
    }


@app.get("/api/stream")
async def stream_generation(
    request: Request,
    repo_url: str,
    model: str = DEFAULT_MODEL,
    budget: int = 0,
    include_tests: bool = True,
    include_docs: bool = True,
) -> EventSourceResponse:
    """SSE endpoint that streams pipeline progress and returns the final context."""
    if RATE_LIMIT_ENABLED:
        client_ip = request.client.host if request.client else "unknown"
        if not _check_rate_limit(client_ip):
            return JSONResponse(
                {
                    "error": (
                        "Rate limit exceeded. "
                        "Self-host for unlimited usage: pip install git-context"
                    )
                },
                status_code=429,
                headers={"Retry-After": str(RATE_LIMIT_WINDOW)},
            )

    if not repo_url.startswith("https://github.com/"):
        return JSONResponse(
            {"error": "Invalid URL. Must be a GitHub repository URL."},
            status_code=400,
        )

    # Resolve token budget: model takes priority over explicit budget
    if model and model != "custom" and model in LLM_PROFILES:
        budget = LLM_PROFILES[model].recommended_budget
    elif budget <= 0:
        budget = LLM_PROFILES[DEFAULT_MODEL].recommended_budget

    async def event_generator() -> AsyncGenerator[dict, None]:
        from git_context.pipeline.orchestrator import run_pipeline

        try:
            async for event in run_pipeline(
                repo_url=repo_url,
                token_budget=budget,
                include_tests=include_tests,
                include_docs=include_docs,
            ):
                if await request.is_disconnected():
                    break
                yield {
                    "event": event["event"],
                    "data": json.dumps(event["data"]),
                }
        except Exception as exc:
            yield {
                "event": "error",
                "data": json.dumps({"message": f"Server error: {exc}"}),
            }

    return EventSourceResponse(event_generator())


# ── Static frontend ───────────────────────────────────────────────────────────

# Static file search order:
#   1. git_context/web/static/  — local `git-context serve` build
#   2. GIT_CONTEXT_REPO_ROOT/web/dist/ — Vercel: api/index.py sets this env var
#      using its own __file__ (always in the repo), because when git_context is
#      installed as a regular package __file__ here points to site-packages.
#   3. <package_parent>/web/dist/ — fallback for editable installs
_pkg_dir = os.path.dirname(os.path.abspath(__file__))
_project_root = os.path.dirname(_pkg_dir)
_repo_root = os.environ.get("GIT_CONTEXT_REPO_ROOT", _project_root)

STATIC_DIR = next(
    (p for p in [
        os.path.join(_pkg_dir, "web", "static"),
        os.path.join(_repo_root, "web", "dist"),
        os.path.join(_project_root, "web", "dist"),
    ] if os.path.exists(p)),
    None,
)

if STATIC_DIR is not None:
    assets_dir = os.path.join(STATIC_DIR, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{path:path}")
    async def serve_spa(path: str) -> FileResponse:
        # Don't intercept /api/* (those are registered above and take priority)
        file_path = os.path.join(STATIC_DIR, path)
        if path and os.path.isfile(file_path):
            return FileResponse(file_path)
        return FileResponse(os.path.join(STATIC_DIR, "index.html"))

else:
    @app.get("/")
    async def no_frontend() -> JSONResponse:
        return JSONResponse({
            "message": "git-context API is running. Frontend not built.",
            "hint": "Run 'cd web && npm run build' to build the frontend.",
            "api_docs": "/docs",
            "health": "/api/health",
        })


# ── Server runner ─────────────────────────────────────────────────────────────

def start_server(host: str = "0.0.0.0", port: int = 3000, open_browser: bool = True) -> None:
    import uvicorn
    import webbrowser

    if open_browser:
        def _open() -> None:
            time.sleep(1.5)
            webbrowser.open(f"http://localhost:{port}")
        threading.Thread(target=_open, daemon=True).start()

    uvicorn.run(app, host=host, port=port, log_level="warning")
