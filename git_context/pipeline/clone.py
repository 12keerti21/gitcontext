"""Phase 1: Clone/download a GitHub repo and scan its contents."""

from __future__ import annotations

import asyncio
import os
import re
import shutil
import tarfile
import tempfile
import time
from fnmatch import fnmatch
from io import BytesIO

from git_context.config import (
    GIT_CLONE_TIMEOUT,
    MAX_REPO_SIZE_MB,
    TEMP_DIR_PREFIX,
)
from git_context.pipeline.errors import GitContextError
from git_context.pipeline.models import CloneScanResult, FileInfo, LanguageStats

GITHUB_URL_RE = re.compile(
    r"^https://github\.com/([A-Za-z0-9_.\-]+)/([A-Za-z0-9_.\-]+?)(?:\.git)?/?$"
)

ENTRY_POINT_NAMES = {
    "package.json",
    "cargo.toml",
    "go.mod",
    "setup.py",
    "pyproject.toml",
    "makefile",
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "gemfile",
    "mix.exs",
    "cmakelists.txt",
    "requirements.txt",
    "tsconfig.json",
    "vite.config.ts",
    "vite.config.js",
    "webpack.config.js",
    "webpack.config.ts",
    "next.config.js",
    "next.config.ts",
    "nuxt.config.ts",
    "nuxt.config.js",
    "deno.json",
    "bun.lockb",
}

ENTRY_POINT_PATTERNS = [
    "*.github/workflows/*.yml",
    "*.github/workflows/*.yaml",
    "docker-compose*.yml",
    "docker-compose*.yaml",
]


def _validate_url(url: str) -> tuple[str, str]:
    """Validate and parse a GitHub URL, returning (owner, repo)."""
    url = url.strip().rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]
    m = GITHUB_URL_RE.match(url)
    if not m:
        raise GitContextError(
            "Invalid GitHub URL. Expected: https://github.com/{owner}/{repo}"
        )
    return m.group(1), m.group(2)


def _has_git() -> bool:
    """Check if git is available on PATH."""
    return shutil.which("git") is not None


async def _clone_via_git(clean_url: str, repo_dir: str, timeout: int) -> None:
    """Clone using the git binary (preferred — supports full history depth)."""
    proc = await asyncio.create_subprocess_exec(
        "git", "clone", "--depth", "1", "--single-branch", clean_url, repo_dir,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        _, stderr_bytes = await asyncio.wait_for(proc.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        proc.kill()
        raise GitContextError(
            f"Clone timed out after {timeout}s. The repository may be too large."
        )

    stderr = stderr_bytes.decode(errors="replace")

    if proc.returncode != 0:
        if "Repository not found" in stderr or "not found" in stderr.lower():
            raise GitContextError(
                "Repository not found. Is it public? Check the URL."
            )
        if "Authentication required" in stderr or "could not read" in stderr.lower():
            raise GitContextError(
                "Authentication required. This appears to be a private repo. "
                "Run git-context locally with your credentials configured."
            )
        if "Could not resolve host" in stderr or "unable to connect" in stderr.lower():
            raise GitContextError(
                "Network error. Could not reach GitHub. Check your internet connection."
            )
        raise GitContextError(f"Git clone failed: {stderr.strip()[:300]}")


async def _clone_via_tarball(owner: str, repo_name: str, repo_dir: str) -> None:
    """Download via GitHub's tarball API (works without git binary — e.g. Vercel)."""
    import httpx

    tarball_url = f"https://api.github.com/repos/{owner}/{repo_name}/tarball"
    try:
        async with httpx.AsyncClient(follow_redirects=True, timeout=60.0) as client:
            resp = await client.get(tarball_url)

            if resp.status_code == 404:
                raise GitContextError(
                    "Repository not found. Is it public? Check the URL."
                )
            if resp.status_code == 403:
                raise GitContextError(
                    "GitHub API rate limit exceeded. Please try again in a minute."
                )
            if resp.status_code != 200:
                raise GitContextError(
                    f"GitHub API returned {resp.status_code}: {resp.text[:200]}"
                )

            data = resp.content
    except httpx.TimeoutException:
        raise GitContextError("Download timed out. The repository may be too large.")
    except GitContextError:
        raise
    except Exception as exc:
        raise GitContextError(f"Failed to download repository: {exc}") from exc

    # Extract tarball — GitHub wraps contents in a top-level directory
    try:
        with tarfile.open(fileobj=BytesIO(data), mode="r:gz") as tar:
            # Security: filter out absolute paths and path traversal
            members = [
                m for m in tar.getmembers()
                if not m.name.startswith("/") and ".." not in m.name
            ]
            tar.extractall(path=repo_dir, members=members)
    except tarfile.TarError as exc:
        raise GitContextError(f"Failed to extract repository archive: {exc}") from exc

    # GitHub tarballs have a single top-level dir like "owner-repo-sha/"
    # Move its contents up to repo_dir so paths are clean
    entries = os.listdir(repo_dir)
    if len(entries) == 1 and os.path.isdir(os.path.join(repo_dir, entries[0])):
        nested = os.path.join(repo_dir, entries[0])
        for item in os.listdir(nested):
            shutil.move(os.path.join(nested, item), os.path.join(repo_dir, item))
        os.rmdir(nested)


async def clone_and_scan(
    repo_url: str,
    timeout: int = GIT_CLONE_TIMEOUT,
) -> CloneScanResult:
    """Clone a GitHub repo and scan its file structure."""
    owner, repo_name = _validate_url(repo_url)
    clean_url = f"https://github.com/{owner}/{repo_name}"

    temp_dir = tempfile.mkdtemp(prefix=TEMP_DIR_PREFIX)
    repo_dir = os.path.join(temp_dir, "repo")

    t0 = time.monotonic()
    try:
        if _has_git():
            await _clone_via_git(clean_url, repo_dir, timeout)
        else:
            os.makedirs(repo_dir, exist_ok=True)
            await _clone_via_tarball(owner, repo_name, repo_dir)
    except GitContextError:
        raise
    except Exception as exc:
        raise GitContextError(f"Clone failed: {exc}") from exc

    clone_duration_ms = int((time.monotonic() - t0) * 1000)

    # Check repo size
    total_size = 0
    files: list[FileInfo] = []
    language_breakdown: dict[str, LanguageStats] = {}
    entry_points: list[str] = []

    for root, dirs, filenames in os.walk(repo_dir):
        # Skip .git in-place
        dirs[:] = [d for d in dirs if d != ".git"]

        for fname in filenames:
            full_path = os.path.join(root, fname)
            rel_path = os.path.relpath(full_path, repo_dir).replace("\\", "/")
            try:
                size = os.path.getsize(full_path)
            except OSError:
                size = 0

            ext = os.path.splitext(fname)[1].lower()
            fi = FileInfo(path=rel_path, size_bytes=size, extension=ext)
            files.append(fi)
            total_size += size

            # Language breakdown
            if ext not in language_breakdown:
                language_breakdown[ext] = LanguageStats(count=0, total_bytes=0)
            language_breakdown[ext].count += 1
            language_breakdown[ext].total_bytes += size

            # Entry point detection
            name_lower = fname.lower()
            depth = rel_path.count("/")
            if name_lower in ENTRY_POINT_NAMES and depth <= 1:
                entry_points.append(rel_path)
            elif rel_path.lower().startswith(".github/workflows/") and ext in (".yml", ".yaml"):
                entry_points.append(rel_path)

    # Size check
    size_mb = total_size / (1024 * 1024)
    if size_mb > MAX_REPO_SIZE_MB:
        raise GitContextError(
            f"Repository is too large ({size_mb:.0f} MB). "
            f"Maximum supported size is {MAX_REPO_SIZE_MB} MB."
        )

    return CloneScanResult(
        temp_dir=temp_dir,
        repo_dir=repo_dir,
        files=files,
        total_files=len(files),
        total_size_bytes=total_size,
        language_breakdown=language_breakdown,
        entry_points=entry_points,
        clone_duration_ms=clone_duration_ms,
    )
