"""Tests for language extractors."""

import pytest
from git_context.pipeline.models import FileTier

PYTHON_SAMPLE = '''"""Module docstring."""
import os
from pathlib import Path
from typing import Optional

CONSTANT = 42
__all__ = ["MyClass", "helper"]


class MyClass:
    """A sample class."""

    def __init__(self, name: str) -> None:
        """Initialize with name."""
        self.name = name

    def greet(self) -> str:
        """Return a greeting."""
        return f"Hello, {self.name}"

    def long_method(self) -> None:
        """A long method."""
        x = 1
        y = 2
        z = x + y
        a = z * 2
        b = a + 1
        c = b - 1
        d = c * 3
        e = d + 4
        f = e - 5
        g = f * 6
        h = g + 7
        i = h - 8
        j = i * 9
        k = j + 10
        return k


def helper(x: int, y: int = 0) -> int:
    """A small helper function."""
    return x + y
'''

JS_SAMPLE = '''import express from 'express';
import { readFile } from 'fs/promises';
const router = express.Router();

class UserService {
    constructor(db) {
        this.db = db;
    }
    async findUser(id) {
        return this.db.find(id);
    }
}

const handler = async (req, res) => {
    res.json({ ok: true });
};

export default router;
'''

GO_SAMPLE = '''package main

import (
    "fmt"
    "net/http"
)

type Server struct {
    Port int
}

func main() {
    fmt.Println("Starting server")
}

func (s *Server) Run() error {
    return http.ListenAndServe(fmt.Sprintf(":%d", s.Port), nil)
}
'''


class TestPythonExtractor:
    def _extractor(self):
        from git_context.extractors.python_ext import PythonExtractor
        return PythonExtractor()

    def test_signatures_contains_class(self):
        ext = self._extractor()
        result = ext.extract_signatures(PYTHON_SAMPLE, "sample.py")
        assert "class MyClass" in result

    def test_signatures_contains_method(self):
        ext = self._extractor()
        result = ext.extract_signatures(PYTHON_SAMPLE, "sample.py")
        assert "def greet" in result

    def test_signatures_contains_imports(self):
        ext = self._extractor()
        result = ext.extract_signatures(PYTHON_SAMPLE, "sample.py")
        assert "import os" in result

    def test_signatures_no_long_body(self):
        ext = self._extractor()
        result = ext.extract_signatures(PYTHON_SAMPLE, "sample.py")
        # Should not contain the full body of long_method
        assert "x = 1" not in result

    def test_full_includes_small_function_body(self):
        ext = self._extractor()
        result = ext.extract_full(PYTHON_SAMPLE, "sample.py")
        # helper is small, should include body
        assert "return x + y" in result

    def test_tier_dispatch_t0_returns_full(self):
        ext = self._extractor()
        result = ext.extract_by_tier(PYTHON_SAMPLE, "sample.py", FileTier.T0_ENTRY_CONFIG)
        assert result == PYTHON_SAMPLE

    def test_tier_dispatch_t2_returns_signatures(self):
        ext = self._extractor()
        result = ext.extract_by_tier(PYTHON_SAMPLE, "sample.py", FileTier.T2_SUPPORTING)
        assert "class MyClass" in result
        assert "x = 1" not in result

    def test_extract_imports(self):
        ext = self._extractor()
        imports = ext.extract_imports(PYTHON_SAMPLE)
        assert "os" in imports
        assert "pathlib" in imports or "Path" in str(imports)

    def test_binary_detection(self):
        ext = self._extractor()
        result = ext.extract_by_tier("hello\x00world", "file.py", FileTier.T1_CORE_SOURCE)
        assert "binary" in result


class TestJavaScriptExtractor:
    def _extractor(self):
        from git_context.extractors.javascript_ext import JavaScriptExtractor
        return JavaScriptExtractor()

    def test_signatures_contains_class(self):
        ext = self._extractor()
        result = ext.extract_signatures(JS_SAMPLE, "sample.js")
        assert "UserService" in result

    def test_signatures_contains_import(self):
        ext = self._extractor()
        result = ext.extract_signatures(JS_SAMPLE, "sample.js")
        assert "express" in result

    def test_extract_imports(self):
        ext = self._extractor()
        imports = ext.extract_imports(JS_SAMPLE)
        assert "express" in imports
        assert "fs/promises" in imports


class TestGenericExtractor:
    def _extractor(self):
        from git_context.extractors.generic_ext import GenericExtractor
        return GenericExtractor()

    def test_extracts_go_functions(self):
        ext = self._extractor()
        result = ext.extract_signatures(GO_SAMPLE, "main.go")
        assert "func main" in result

    def test_extracts_go_type(self):
        ext = self._extractor()
        result = ext.extract_signatures(GO_SAMPLE, "main.go")
        assert "type Server struct" in result

    def test_extract_imports(self):
        ext = self._extractor()
        # Generic extractor uses line-by-line regex — test with a single-line import style
        simple_go = 'import "fmt"\nimport "net/http"\n'
        imports = ext.extract_imports(simple_go)
        assert any("fmt" in i for i in imports)


class TestExtractorDispatch:
    def test_python_dispatch(self):
        from git_context.extractors import get_extractor
        from git_context.extractors.python_ext import PythonExtractor
        assert isinstance(get_extractor("python"), PythonExtractor)

    def test_js_dispatch(self):
        from git_context.extractors import get_extractor
        from git_context.extractors.javascript_ext import JavaScriptExtractor
        assert isinstance(get_extractor("javascript"), JavaScriptExtractor)

    def test_ts_dispatch(self):
        from git_context.extractors import get_extractor
        from git_context.extractors.javascript_ext import JavaScriptExtractor
        assert isinstance(get_extractor("typescript"), JavaScriptExtractor)

    def test_unknown_dispatch(self):
        from git_context.extractors import get_extractor
        from git_context.extractors.generic_ext import GenericExtractor
        assert isinstance(get_extractor(None), GenericExtractor)
        assert isinstance(get_extractor("ruby"), GenericExtractor)
