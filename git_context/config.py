"""Constants, defaults, and configuration for git-context."""

from dataclasses import dataclass

# Timeouts (seconds)
GIT_CLONE_TIMEOUT = 60
PIPELINE_TIMEOUT = 300

# Size limits
MAX_REPO_SIZE_MB = 500
MAX_FILES_AFTER_FILTER = 5000
MAX_SINGLE_FILE_SIZE = 1_000_000  # 1 MB per file

# ── LLM Context Window Registry ───────────────────────────────────────────────

@dataclass
class LLMProfile:
    name: str               # Display name
    provider: str           # Company
    context_window: int     # Max tokens
    recommended_budget: int # What we target (leaves room for user's prompt)
    category: str           # "small" | "medium" | "large" | "xl"


LLM_PROFILES: dict[str, LLMProfile] = {
    # ── Small — quick overviews, signatures only ───────────────────────────────
    "gpt-4o-mini":      LLMProfile("GPT-4o mini",        "OpenAI",    128_000,  12_000, "small"),
    "gpt-4.1-nano":     LLMProfile("GPT-4.1 Nano",       "OpenAI",  1_047_576,  12_000, "small"),
    "o4-mini":          LLMProfile("o4 mini",             "OpenAI",    200_000,  28_000, "small"),
    "claude-haiku":     LLMProfile("Claude Haiku 4.5",   "Anthropic", 200_000,  12_000, "small"),
    "gemini-2.0-flash": LLMProfile("Gemini 2.0 Flash",   "Google",  1_048_576,  12_000, "small"),
    "gemini-2.5-flash": LLMProfile("Gemini 2.5 Flash",   "Google",  1_048_576,  28_000, "small"),
    "mistral-small":    LLMProfile("Mistral Small 3",     "Mistral",   128_000,  12_000, "small"),
    "llama-3.3-70b":    LLMProfile("Llama 3.3 70B",      "Meta",      128_000,  12_000, "small"),

    # ── Medium — balanced, key implementations included ───────────────────────
    "gpt-4o":           LLMProfile("GPT-4o",              "OpenAI",    128_000, 100_000, "medium"),
    "gpt-4.1-mini":     LLMProfile("GPT-4.1 Mini",        "OpenAI",  1_047_576,  64_000, "medium"),
    "o3-mini":          LLMProfile("o3 mini",             "OpenAI",    200_000,  56_000, "medium"),
    "claude-sonnet-3-5":LLMProfile("Claude Sonnet 3.5",  "Anthropic", 200_000,  64_000, "medium"),
    "deepseek-v3":      LLMProfile("DeepSeek V3",         "DeepSeek",  128_000,  56_000, "medium"),
    "deepseek-r1":      LLMProfile("DeepSeek R1",         "DeepSeek",  128_000,  56_000, "medium"),
    "grok-3-mini":      LLMProfile("Grok 3 Mini",         "xAI",       131_072,  64_000, "medium"),
    "qwen-2.5-72b":     LLMProfile("Qwen 2.5 72B",       "Alibaba",   128_000,  64_000, "medium"),
    "llama-4-scout":    LLMProfile("Llama 4 Scout",       "Meta",    10_000_000, 64_000, "medium"),

    # ── Large — full core logic, comprehensive context ────────────────────────
    "gpt-4.1":          LLMProfile("GPT-4.1",             "OpenAI",  1_047_576, 200_000, "large"),
    "o3":               LLMProfile("o3",                  "OpenAI",    200_000, 160_000, "large"),
    "claude-sonnet":    LLMProfile("Claude Sonnet 4.6",  "Anthropic", 200_000, 160_000, "large"),
    "claude-opus":      LLMProfile("Claude Opus 4.6",    "Anthropic", 200_000, 160_000, "large"),
    "gemini-2.5-pro":   LLMProfile("Gemini 2.5 Pro",     "Google",  1_048_576, 200_000, "large"),
    "gemini-1.5-pro":   LLMProfile("Gemini 1.5 Pro",     "Google",  2_097_152, 200_000, "large"),
    "grok-3":           LLMProfile("Grok 3",              "xAI",       131_072, 100_000, "large"),
    "llama-4-maverick": LLMProfile("Llama 4 Maverick",   "Meta",    1_048_576, 160_000, "large"),
    "mistral-large":    LLMProfile("Mistral Large 2",     "Mistral",   128_000, 100_000, "large"),

    # ── XL — maximum detail, near-complete codebases ──────────────────────────
    "gpt-4.1-xl":           LLMProfile("GPT-4.1 (Full)",          "OpenAI",  1_047_576, 500_000, "xl"),
    "gemini-2.5-pro-xl":    LLMProfile("Gemini 2.5 Pro (Full)",   "Google",  1_048_576, 500_000, "xl"),
    "gemini-1.5-pro-xl":    LLMProfile("Gemini 1.5 Pro (Full)",   "Google",  2_097_152, 800_000, "xl"),

    # ── Custom ────────────────────────────────────────────────────────────────
    "custom": LLMProfile("Custom", "—", 0, 0, "custom"),
}

LLM_CATEGORIES: dict[str, dict] = {
    "small": {
        "label": "Small",
        "description": "Quick overviews — signatures and structure only",
        "models": [
            "gpt-4o-mini", "gpt-4.1-nano", "o4-mini",
            "claude-haiku", "gemini-2.0-flash", "gemini-2.5-flash",
            "mistral-small", "llama-3.3-70b",
        ],
    },
    "medium": {
        "label": "Medium",
        "description": "Good balance — signatures + key implementations",
        "models": [
            "gpt-4o", "gpt-4.1-mini", "o3-mini",
            "claude-sonnet-3-5", "deepseek-v3", "deepseek-r1",
            "grok-3-mini", "qwen-2.5-72b", "llama-4-scout",
        ],
    },
    "large": {
        "label": "Large",
        "description": "Comprehensive — full core logic included",
        "models": [
            "gpt-4.1", "o3", "claude-sonnet", "claude-opus",
            "gemini-2.5-pro", "gemini-1.5-pro",
            "grok-3", "llama-4-maverick", "mistral-large",
        ],
    },
    "xl": {
        "label": "XL",
        "description": "Maximum detail — near-complete codebases",
        "models": ["gpt-4.1-xl", "gemini-2.5-pro-xl", "gemini-1.5-pro-xl"],
    },
}

DEFAULT_MODEL = "claude-sonnet"

# Token budgets — keep for backward compatibility
DEFAULT_TOKEN_BUDGET = LLM_PROFILES[DEFAULT_MODEL].recommended_budget
BUDGET_PRESETS = [6_000, 12_000, 28_000, 32_000, 56_000, 64_000, 100_000, 160_000, 200_000, 500_000]

# Server
DEFAULT_PORT = 3000
TEMP_DIR_PREFIX = "git-context-"

# Maps file extension (with dot) → tree-sitter language name
LANGUAGE_MAP: dict[str, str] = {
    # Python
    ".py": "python",
    ".pyi": "python",
    # JavaScript
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    # TypeScript
    ".ts": "typescript",
    ".tsx": "typescript",
    ".mts": "typescript",
    ".cts": "typescript",
    # Rust
    ".rs": "rust",
    # Go
    ".go": "go",
    # Java
    ".java": "java",
    # Ruby
    ".rb": "ruby",
    # C / C++
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".cc": "cpp",
    ".cxx": "cpp",
    ".hpp": "cpp",
    # C#
    ".cs": "c_sharp",
    # Swift
    ".swift": "swift",
    # Kotlin
    ".kt": "kotlin",
    ".kts": "kotlin",
    # PHP
    ".php": "php",
    # Scala
    ".scala": "scala",
    # Lua
    ".lua": "lua",
    # Shell
    ".sh": "bash",
    ".bash": "bash",
    # TOML / YAML / JSON (treated as generic text)
    ".toml": None,
    ".yaml": None,
    ".yml": None,
    ".json": None,
    # Markdown
    ".md": None,
    ".mdx": None,
    # Other text
    ".txt": None,
    ".env": None,
    ".ini": None,
    ".cfg": None,
    ".conf": None,
    ".xml": None,
    ".html": None,
    ".css": None,
    ".scss": None,
    ".sass": None,
    ".less": None,
    ".sql": None,
    ".graphql": None,
    ".gql": None,
    ".proto": None,
    ".tf": None,
    ".hcl": None,
    ".dockerfile": None,
    ".makefile": None,
    ".zig": None,
    ".ex": None,
    ".exs": None,
    ".erl": None,
    ".elm": None,
    ".hs": None,
    ".clj": None,
    ".cljs": None,
    ".r": None,
    ".jl": None,
}

# Source code extensions (used to classify unknown-tier files as T1)
SOURCE_EXTENSIONS: set[str] = {
    ext for ext, lang in LANGUAGE_MAP.items() if lang is not None
} | {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".rs", ".go", ".java", ".rb", ".c", ".h", ".cpp", ".cc",
    ".cxx", ".hpp", ".cs", ".swift", ".kt", ".kts", ".php",
    ".scala", ".lua", ".sh", ".bash", ".zig", ".ex", ".exs",
    ".erl", ".elm", ".hs", ".clj", ".cljs", ".r", ".jl",
}
