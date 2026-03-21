"""Abstract base extractor with tier dispatch."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod

from git_context.pipeline.models import FileTier


class BaseExtractor(ABC):
    """Abstract base class for all language extractors."""

    def extract_by_tier(self, source: str, filepath: str, tier: FileTier) -> str:
        """Dispatch extraction based on tier."""
        if self._is_binary(source):
            return f"# {filepath} (binary — skipped)"

        match tier:
            case FileTier.T0_ENTRY_CONFIG:
                return source  # Full content
            case FileTier.T1_CORE_SOURCE:
                return self.extract_full(source, filepath)
            case FileTier.T2_SUPPORTING:
                return self.extract_signatures(source, filepath)
            case FileTier.T3_TESTS:
                return self.extract_test_summary(source, filepath)
            case FileTier.T4_DOCS:
                return self.extract_doc_outline(source, filepath)
            case FileTier.T5_GENERATED:
                return f"# {filepath} (skipped — generated/boilerplate)"
            case _:
                return self.extract_signatures(source, filepath)

    @abstractmethod
    def extract_signatures(self, source: str, filepath: str) -> str:
        """Extract function/class signatures without bodies."""
        ...

    @abstractmethod
    def extract_full(self, source: str, filepath: str) -> str:
        """Extract signatures + bodies for small/important functions."""
        ...

    @abstractmethod
    def extract_imports(self, source: str) -> list[str]:
        """Return list of imported module paths."""
        ...

    def extract_test_summary(self, source: str, filepath: str) -> str:
        """Extract test names as a bullet list."""
        lines = source.splitlines()
        tests: list[str] = []
        for line in lines:
            stripped = line.strip()
            # Python-style: def test_
            m = re.match(r"def (test_\w+)\s*\(", stripped)
            if m:
                tests.append(f"- {m.group(1)}")
                continue
            # JS-style: it('...', / test('...', / describe('...',
            m = re.match(r"""(?:it|test|describe)\s*\(\s*['"`]([^'"`]+)['"`]""", stripped)
            if m:
                tests.append(f"- {m.group(1)}")
                continue
        if not tests:
            return f"# {filepath}\n(no test names found)"
        return f"# {filepath}\n" + "\n".join(tests[:100])

    def extract_doc_outline(self, source: str, filepath: str) -> str:
        """Extract markdown headings and first sentence after each."""
        lines = source.splitlines()
        result = [f"# {filepath}"]
        i = 0
        while i < len(lines):
            line = lines[i]
            if line.startswith("#"):
                result.append(line)
                # Find first non-empty line after heading
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and not lines[j].startswith("#"):
                    first = lines[j].strip()
                    if first:
                        sentence = first.split(".")[0][:120]
                        result.append(f"  {sentence}")
            i += 1
        return "\n".join(result) if len(result) > 1 else f"# {filepath}\n(no headings found)"

    @staticmethod
    def _is_binary(source: str) -> bool:
        """Detect binary content by looking for null bytes."""
        return "\x00" in source[:1024]
