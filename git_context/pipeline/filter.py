"""Phase 2: Filter dead weight and classify files into tiers."""

from __future__ import annotations

import fnmatch
import os

from git_context.config import MAX_SINGLE_FILE_SIZE, SOURCE_EXTENSIONS
from git_context.pipeline.models import FileInfo, FileTier, FilterResult

# Directories that are always excluded (check every path component)
ALWAYS_EXCLUDE_DIRS: frozenset[str] = frozenset({
    "node_modules", ".git", "__pycache__", ".next", ".nuxt", "dist", "build",
    "out", ".output", "target", "vendor", ".venv", "venv", "env", ".tox",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", "coverage", ".nyc_output",
    ".turbo", ".cache", ".parcel-cache", "bower_components", ".gradle", ".idea",
    ".vscode", ".vs", "bin", "obj", "Pods", ".dart_tool", ".pub-cache", ".svn",
    ".hg", ".eggs", "__pypackages__", ".sass-cache", ".webpack", ".angular",
    ".serverless", ".terraform", ".pulumi", "cdk.out", ".rollup.cache",
    ".esbuild", "storybook-static", ".docusaurus", ".expo", ".metro",
    "__snapshots__",
})

# File patterns that are always excluded
ALWAYS_EXCLUDE_PATTERNS: tuple[str, ...] = (
    # Compiled / binary
    "*.pyc", "*.pyo", "*.pyd", "*.class", "*.o", "*.so", "*.dylib",
    "*.wasm", "*.exe", "*.dll", "*.bin", "*.a", "*.lib",
    # Images
    "*.png", "*.jpg", "*.jpeg", "*.gif", "*.svg", "*.ico", "*.webp",
    "*.bmp", "*.tiff", "*.tga", "*.raw",
    # Audio / Video
    "*.mp3", "*.mp4", "*.wav", "*.avi", "*.mov", "*.flv", "*.wmv",
    "*.webm", "*.ogg", "*.m4a", "*.m4v",
    # Archives
    "*.zip", "*.tar", "*.gz", "*.rar", "*.7z", "*.bz2", "*.xz", "*.zst",
    "*.tar.gz", "*.tar.bz2",
    # Documents
    "*.pdf", "*.doc", "*.docx", "*.xls", "*.xlsx", "*.ppt", "*.pptx",
    # Fonts
    "*.woff", "*.woff2", "*.ttf", "*.eot", "*.otf",
    # Databases
    "*.db", "*.sqlite", "*.sqlite3", "*.mdb",
    # Minified / bundled
    "*.map", "*.min.js", "*.min.css", "*.chunk.js", "*.bundle.js",
    "*.min.js.map", "*.chunk.js.map",
    # OS clutter
    ".DS_Store", "Thumbs.db", "desktop.ini",
    # Lock files
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb",
    "Gemfile.lock", "Pipfile.lock", "poetry.lock", "composer.lock",
    "Cargo.lock", "go.sum", "flake.lock", "mix.lock",
    # Generated code
    "*.pb.go", "*_generated.*", "*.generated.*", "*_pb2.py", "*_pb2_grpc.py",
    "*.swagger.json", "*.openapi.json",
    # Test snapshots
    "*.snap",
)

# Root-level config files that are classified T0
ROOT_CONFIG_NAMES: frozenset[str] = frozenset({
    "package.json", "cargo.toml", "go.mod", "setup.py", "pyproject.toml",
    "dockerfile", "docker-compose.yml", "docker-compose.yaml", "makefile",
    "pom.xml", "build.gradle", "build.gradle.kts", "gemfile", "mix.exs",
    "cmakelists.txt", "requirements.txt", "tsconfig.json", "tsconfig.base.json",
    "vite.config.ts", "vite.config.js", "webpack.config.js", "webpack.config.ts",
    "next.config.js", "next.config.ts", "nuxt.config.ts", "nuxt.config.js",
    ".eslintrc.js", ".eslintrc.json", ".eslintrc.yml", ".eslintrc.yaml",
    ".prettierrc", ".prettierrc.js", ".prettierrc.json",
    ".babelrc", "babel.config.js", "babel.config.ts",
    "jest.config.js", "jest.config.ts", "vitest.config.ts",
    "rollup.config.js", "rollup.config.ts",
    "tailwind.config.js", "tailwind.config.ts",
    "postcss.config.js", "postcss.config.ts",
    "deno.json", "deno.jsonc",
    ".env.example", ".env.sample",
    "setup.cfg", "tox.ini", "pytest.ini", "mypy.ini",
    ".flake8", ".ruff.toml", "ruff.toml",
    "go.sum",  # Keep go.sum but usually filtered, so T0 is fine
    "pubspec.yaml", "pubspec.lock",
    "project.clj", "deps.edn", "shadow-cljs.edn",
    "stack.yaml", "package.yaml",
    "mix.exs", "rebar.config",
})

# Name prefixes that go to T0
README_PREFIXES: tuple[str, ...] = (
    "readme", "license", "contributing", "changelog", "code_of_conduct",
    "authors", "notice", "copying", "security",
)

# Paths that indicate tests
TEST_PATH_PARTS: frozenset[str] = frozenset({
    "test", "tests", "spec", "specs", "__tests__", "e2e", "integration",
    "functional", "unit",
})
TEST_FILE_PATTERNS: tuple[str, ...] = (
    "*_test.*", "test_*.*", "*_spec.*", "*Test.*", "*Spec.*", "*.test.*", "*.spec.*",
)

# Paths that indicate documentation
DOC_PATH_PARTS: frozenset[str] = frozenset({
    "docs", "doc", "documentation", "wiki", "guides", "guide",
})

# Paths that indicate generated / boilerplate content
GENERATED_PATH_PARTS: frozenset[str] = frozenset({
    "migrations", "migrate", "fixtures", "fixture",
    "generated", "gen", "mock", "mocks", "__mocks__",
    "stubs", "seeds", "seed",
})

# Path prefixes that indicate core source
CORE_SOURCE_PREFIXES: tuple[str, ...] = (
    "src/", "lib/", "app/", "pkg/", "internal/", "cmd/", "core/",
    "api/", "server/", "client/", "backend/", "frontend/", "services/",
    "modules/", "components/", "pages/", "routes/", "controllers/",
    "handlers/", "middleware/", "models/", "schemas/", "views/",
)

# Path parts that indicate supporting code
SUPPORTING_PATH_PARTS: frozenset[str] = frozenset({
    "utils", "util", "helpers", "helper", "common", "shared",
    "middleware", "tools", "tool", "scripts", "script", "contrib",
    "support", "base", "abstract", "mixins", "decorators",
})


def _path_parts_lower(path: str) -> list[str]:
    return [p.lower() for p in path.replace("\\", "/").split("/")]


def should_exclude(file: FileInfo) -> bool:
    """Return True if this file should be completely excluded."""
    parts = _path_parts_lower(file.path)

    # Check each directory component against exclude list
    for part in parts[:-1]:  # all but filename
        if part in ALWAYS_EXCLUDE_DIRS:
            return True

    # Check file name patterns (case-insensitive)
    filename = parts[-1]
    for pattern in ALWAYS_EXCLUDE_PATTERNS:
        if fnmatch.fnmatch(filename, pattern):
            return True

    return False


def classify_file(file: FileInfo, entry_points: list[str]) -> FileTier:
    """Classify a file into a tier. First match wins."""
    path = file.path.replace("\\", "/")
    parts = _path_parts_lower(path)
    filename = parts[-1]
    name_no_ext = os.path.splitext(filename)[0]
    depth = len(parts) - 1  # 0 = root level

    # T0: README, LICENSE, CONTRIBUTING, etc. (any depth)
    for prefix in README_PREFIXES:
        if name_no_ext.startswith(prefix):
            return FileTier.T0_ENTRY_CONFIG

    # T0: root-level config files (depth 0 or 1)
    if depth <= 1 and filename in ROOT_CONFIG_NAMES:
        return FileTier.T0_ENTRY_CONFIG

    # T0: .github/workflows/
    if parts[0] == ".github" and len(parts) > 2 and parts[1] == "workflows":
        return FileTier.T0_ENTRY_CONFIG

    # T0: known entry points from scan
    if path in entry_points:
        return FileTier.T0_ENTRY_CONFIG

    # T3: test files
    for part in parts[:-1]:
        if part in TEST_PATH_PARTS:
            return FileTier.T3_TESTS
    for pattern in TEST_FILE_PATTERNS:
        if fnmatch.fnmatch(filename, pattern):
            return FileTier.T3_TESTS

    # T4: docs directories or markdown files (non-README)
    for part in parts[:-1]:
        if part in DOC_PATH_PARTS:
            return FileTier.T4_DOCS
    if file.extension in (".md", ".mdx", ".rst", ".adoc"):
        return FileTier.T4_DOCS

    # T5: generated / boilerplate
    for part in parts[:-1]:
        if part in GENERATED_PATH_PARTS:
            return FileTier.T5_GENERATED
    if fnmatch.fnmatch(filename, "*migration*") or fnmatch.fnmatch(filename, "*_generated.*"):
        return FileTier.T5_GENERATED

    # T1: core source directories
    for prefix in CORE_SOURCE_PREFIXES:
        if path.startswith(prefix):
            return FileTier.T1_CORE_SOURCE

    # T2: supporting directories
    for part in parts[:-1]:
        if part in SUPPORTING_PATH_PARTS:
            return FileTier.T2_SUPPORTING

    # T1: known source code extension
    if file.extension in SOURCE_EXTENSIONS:
        return FileTier.T1_CORE_SOURCE

    # Everything else — skip
    return FileTier.T5_GENERATED


# Patterns for reason classification
_BINARY_MEDIA_EXTS: frozenset[str] = frozenset({
    ".pyc", ".pyo", ".pyd", ".class", ".o", ".so", ".dylib", ".wasm",
    ".exe", ".dll", ".bin", ".a", ".lib",
    ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".bmp",
    ".tiff", ".tga", ".raw", ".mp3", ".mp4", ".wav", ".avi", ".mov",
    ".flv", ".wmv", ".webm", ".ogg", ".m4a", ".m4v",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".db", ".sqlite", ".sqlite3", ".mdb",
    ".zip", ".tar", ".gz", ".rar", ".7z", ".bz2", ".xz", ".zst",
})
_LOCK_FILE_NAMES: frozenset[str] = frozenset({
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb",
    "gemfile.lock", "pipfile.lock", "poetry.lock", "composer.lock",
    "cargo.lock", "go.sum", "flake.lock", "mix.lock",
})
_MINIFIED_EXTS: frozenset[str] = frozenset({".map", ".snap"})
_MINIFIED_PATTERNS: tuple[str, ...] = ("*.min.js", "*.min.css", "*.chunk.js", "*.bundle.js")


def _exclusion_reason(fi: FileInfo) -> str:
    """Return the human-readable reason category for an excluded file."""
    parts = _path_parts_lower(fi.path)
    for part in parts[:-1]:
        if part in ALWAYS_EXCLUDE_DIRS:
            return "build_artifacts"
    filename = parts[-1]
    if filename in _LOCK_FILE_NAMES:
        return "lock_files"
    ext = fi.extension.lower()
    if ext in _BINARY_MEDIA_EXTS:
        return "binary_or_media"
    if ext in _MINIFIED_EXTS:
        return "minified_generated"
    for pat in _MINIFIED_PATTERNS:
        if fnmatch.fnmatch(filename, pat):
            return "minified_generated"
    return "binary_or_media"


def filter_and_classify(
    files: list[FileInfo],
    entry_points: list[str],
    include_tests: bool = True,
    include_docs: bool = True,
    max_file_size: int = MAX_SINGLE_FILE_SIZE,
) -> FilterResult:
    """Filter and classify a list of FileInfo objects."""
    excluded_count = 0
    excluded_size = 0
    exclusion_reasons: dict[str, int] = {}
    classified: dict[str, list[FileInfo]] = {tier.value: [] for tier in FileTier}

    def _bump(reason: str) -> None:
        exclusion_reasons[reason] = exclusion_reasons.get(reason, 0) + 1

    for fi in files:
        if should_exclude(fi):
            excluded_count += 1
            excluded_size += fi.size_bytes
            _bump(_exclusion_reason(fi))
            continue
        if fi.size_bytes > max_file_size:
            excluded_count += 1
            excluded_size += fi.size_bytes
            _bump("too_large")
            continue

        tier = classify_file(fi, entry_points)

        if tier == FileTier.T3_TESTS and not include_tests:
            excluded_count += 1
            excluded_size += fi.size_bytes
            _bump("tests_excluded")
            continue
        if tier == FileTier.T4_DOCS and not include_docs:
            excluded_count += 1
            excluded_size += fi.size_bytes
            _bump("docs_excluded")
            continue
        if tier == FileTier.T5_GENERATED:
            excluded_count += 1
            excluded_size += fi.size_bytes
            _bump("generated_code")
            continue

        classified[tier.value].append(fi)

    tier_counts = {tier: len(files_list) for tier, files_list in classified.items()}

    return FilterResult(
        classified=classified,
        excluded_count=excluded_count,
        excluded_size_bytes=excluded_size,
        tier_counts=tier_counts,
        exclusion_reasons=exclusion_reasons,
    )
