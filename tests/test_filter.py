"""Tests for the filter & classify phase."""

import pytest
from git_context.pipeline.models import FileInfo, FileTier
from git_context.pipeline.filter import should_exclude, classify_file, filter_and_classify


def make_file(path: str, size: int = 100) -> FileInfo:
    import os
    ext = os.path.splitext(path)[1].lower()
    return FileInfo(path=path, size_bytes=size, extension=ext)


class TestExclusion:
    def test_node_modules_excluded(self):
        assert should_exclude(make_file("node_modules/lodash/index.js"))

    def test_pycache_excluded(self):
        assert should_exclude(make_file("__pycache__/app.cpython-312.pyc"))

    def test_dist_excluded(self):
        assert should_exclude(make_file("dist/bundle.js"))

    def test_png_excluded(self):
        assert should_exclude(make_file("assets/logo.png"))

    def test_lock_excluded(self):
        assert should_exclude(make_file("package-lock.json"))

    def test_min_js_excluded(self):
        assert should_exclude(make_file("public/vendor.min.js"))

    def test_normal_py_not_excluded(self):
        assert not should_exclude(make_file("src/app.py"))

    def test_normal_ts_not_excluded(self):
        assert not should_exclude(make_file("src/server.ts"))


class TestClassification:
    def test_readme_is_t0(self):
        assert classify_file(make_file("README.md"), []) == FileTier.T0_ENTRY_CONFIG

    def test_license_is_t0(self):
        assert classify_file(make_file("LICENSE"), []) == FileTier.T0_ENTRY_CONFIG

    def test_package_json_is_t0(self):
        assert classify_file(make_file("package.json"), []) == FileTier.T0_ENTRY_CONFIG

    def test_github_workflow_is_t0(self):
        assert classify_file(make_file(".github/workflows/ci.yml"), []) == FileTier.T0_ENTRY_CONFIG

    def test_src_py_is_t1(self):
        assert classify_file(make_file("src/app.py"), []) == FileTier.T1_CORE_SOURCE

    def test_lib_ts_is_t1(self):
        assert classify_file(make_file("lib/auth.ts"), []) == FileTier.T1_CORE_SOURCE

    def test_utils_is_t2(self):
        assert classify_file(make_file("utils/helpers.py"), []) == FileTier.T2_SUPPORTING

    def test_test_file_is_t3(self):
        assert classify_file(make_file("tests/test_app.py"), []) == FileTier.T3_TESTS

    def test_test_prefix_is_t3(self):
        assert classify_file(make_file("test_app.py"), []) == FileTier.T3_TESTS

    def test_spec_suffix_is_t3(self):
        assert classify_file(make_file("app.spec.ts"), []) == FileTier.T3_TESTS

    def test_docs_is_t4(self):
        assert classify_file(make_file("docs/guide.md"), []) == FileTier.T4_DOCS

    def test_migrations_is_t5(self):
        assert classify_file(make_file("migrations/0001_initial.py"), []) == FileTier.T5_GENERATED


class TestFilterAndClassify:
    def _sample_files(self):
        return [
            make_file("README.md"),
            make_file("package.json"),
            make_file("node_modules/express/index.js"),
            make_file("src/app.py"),
            make_file("utils/helpers.py"),
            make_file("tests/test_app.py"),
            make_file("docs/guide.md"),
            make_file("assets/logo.png"),
            make_file("src/big_file.py", size=2_000_000),
        ]

    def test_node_modules_excluded(self):
        result = filter_and_classify(self._sample_files(), [])
        all_paths = [
            fi.path
            for files in result.classified.values()
            for fi in files
        ]
        assert not any("node_modules" in p for p in all_paths)

    def test_png_excluded(self):
        result = filter_and_classify(self._sample_files(), [])
        all_paths = [fi.path for files in result.classified.values() for fi in files]
        assert "assets/logo.png" not in all_paths

    def test_oversized_excluded(self):
        result = filter_and_classify(self._sample_files(), [])
        all_paths = [fi.path for files in result.classified.values() for fi in files]
        assert "src/big_file.py" not in all_paths

    def test_no_tests_excludes_t3(self):
        result = filter_and_classify(self._sample_files(), [], include_tests=False)
        assert result.tier_counts.get("T3", 0) == 0

    def test_no_docs_excludes_t4(self):
        result = filter_and_classify(self._sample_files(), [], include_docs=False)
        assert result.tier_counts.get("T4", 0) == 0

    def test_readme_in_t0(self):
        result = filter_and_classify(self._sample_files(), [])
        t0_paths = [fi.path for fi in result.classified.get("T0", [])]
        assert "README.md" in t0_paths
