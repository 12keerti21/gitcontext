"""Vercel serverless entrypoint — re-exports the FastAPI app."""
import os

# api/index.py is always in <repo_root>/api/ — use this to locate web/dist/
# regardless of where the git_context package is installed.
_repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("GIT_CONTEXT_REPO_ROOT", _repo_root)

from git_context.server import app  # noqa: F401
