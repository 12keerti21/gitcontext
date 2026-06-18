from __future__ import annotations

from git_context.extractors.base import BaseExtractor
from git_context.extractors.generic_ext import GenericExtractor


def get_extractor(language: str | None) -> BaseExtractor:
    """Return the appropriate extractor for a given language name."""
    match language:
        case "python":
            from git_context.extractors.python_ext import PythonExtractor
            return PythonExtractor()
        case "typescript":
            from git_context.extractors.typescript_ext import TypeScriptExtractor
            return TypeScriptExtractor()
        case "javascript":
            from git_context.extractors.javascript_ext import JavaScriptExtractor
            return JavaScriptExtractor()
        case "rust":
            from git_context.extractors.rust_ext import RustExtractor
            return RustExtractor()
        case "go":
            from git_context.extractors.go_ext import GoExtractor
            return GoExtractor()
        case "java":
            from git_context.extractors.java_ext import JavaExtractor
            return JavaExtractor()
        case _:
            return GenericExtractor()
