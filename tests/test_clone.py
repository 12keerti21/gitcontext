"""Tests for the clone & scan phase."""

import pytest
from git_context.pipeline.clone import _validate_url
from git_context.pipeline.errors import GitContextError


class TestURLValidation:
    def test_valid_url(self):
        owner, repo = _validate_url("https://github.com/expressjs/express")
        assert owner == "expressjs"
        assert repo == "express"

    def test_valid_url_with_git_suffix(self):
        owner, repo = _validate_url("https://github.com/expressjs/express.git")
        assert owner == "expressjs"
        assert repo == "express"

    def test_valid_url_with_trailing_slash(self):
        owner, repo = _validate_url("https://github.com/expressjs/express/")
        assert owner == "expressjs"
        assert repo == "express"

    def test_invalid_not_github(self):
        with pytest.raises(GitContextError):
            _validate_url("https://gitlab.com/user/repo")

    def test_invalid_no_repo(self):
        with pytest.raises(GitContextError):
            _validate_url("https://github.com/expressjs")

    def test_invalid_empty(self):
        with pytest.raises(GitContextError):
            _validate_url("")

    def test_invalid_http(self):
        with pytest.raises(GitContextError):
            _validate_url("http://github.com/user/repo")


@pytest.mark.network
@pytest.mark.asyncio
async def test_clone_small_repo():
    """Integration test: clone a real small repo."""
    from git_context.pipeline.clone import clone_and_scan
    import shutil

    result = await clone_and_scan("https://github.com/kelektiv/node-cron")
    try:
        assert result.total_files > 0
        assert result.total_size_bytes > 0
        assert len(result.files) > 0
        # node-cron is JS
        assert any(ext in result.language_breakdown for ext in (".js", ".ts"))
        # Should detect package.json as entry point
        assert any("package.json" in ep for ep in result.entry_points)
    finally:
        shutil.rmtree(result.temp_dir, ignore_errors=True)


@pytest.mark.network
@pytest.mark.asyncio
async def test_clone_nonexistent_repo():
    """Should raise GitContextError for nonexistent repo."""
    from git_context.pipeline.clone import clone_and_scan

    with pytest.raises(GitContextError, match="not found|Not Found|failed"):
        await clone_and_scan("https://github.com/NONEXISTENT_USER_XYZ_ABC/FAKE_REPO_123")
