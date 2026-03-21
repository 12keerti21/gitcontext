"""Regex-based fallback extractor for all other languages."""

from __future__ import annotations

import re

from git_context.extractors.base import BaseExtractor

# Lines likely to be function/class signatures
SIG_PATTERNS: tuple[re.Pattern, ...] = tuple(re.compile(p) for p in [
    r"^(pub\s+)?(async\s+)?fn\s+\w+",           # Rust
    r"^func\s+(\(\w+\s+\*?\w+\)\s+)?\w+",        # Go
    r"^(public|private|protected|internal|static|abstract|override|virtual|async)\s",
    r"^(def|class|struct|interface|enum|trait|impl|type|module|namespace)\s",
    r"^function\s+\w+",                           # JS
    r"^(export\s+)?(default\s+)?function\s",
    r"^(export\s+)?(abstract\s+)?class\s",
    r"^\w+\s+\w+\s*\(.*\)\s*(throws\s+\w+\s*)?[{:]?\s*$",  # Java-like
    r"^#\[.+\]",                                  # Rust attributes
    r"^@\w+",                                     # Python/Java/JS decorators
])

IMPORT_PATTERNS: tuple[re.Pattern, ...] = tuple(re.compile(p) for p in [
    r"^import\s+['\"]?([^'\"\s;]+)",
    r"^from\s+([^\s]+)\s+import",
    r"^use\s+([^;{]+)",
    r"^#include\s+[<\"]([^>\"]+)[>\"]",
    r"^require\s+['\"]([^'\"]+)",
    r"^using\s+([^;]+)",
])


class GenericExtractor(BaseExtractor):
    """Regex-based fallback for unrecognized languages."""

    def extract_signatures(self, source: str, filepath: str) -> str:
        lines_out: list[str] = [f"# {filepath}", ""]
        for line in source.splitlines():
            s = line.strip()
            if not s or s.startswith("//") or s.startswith("#") and not s.startswith("#["):
                continue
            for pat in SIG_PATTERNS:
                if pat.match(s):
                    lines_out.append(line.rstrip())
                    break
        return "\n".join(lines_out).rstrip()

    def extract_full(self, source: str, filepath: str) -> str:
        # For generic, full == signatures (we can't reliably extract bodies)
        return self.extract_signatures(source, filepath)

    def extract_imports(self, source: str) -> list[str]:
        imports: list[str] = []
        for line in source.splitlines():
            s = line.strip()
            for pat in IMPORT_PATTERNS:
                m = pat.match(s)
                if m:
                    raw = m.group(1).strip().rstrip(";").strip()
                    if raw:
                        imports.append(raw)
                    break
        return list(dict.fromkeys(imports))
