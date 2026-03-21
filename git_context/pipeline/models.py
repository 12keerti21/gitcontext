"""Dataclasses shared across pipeline phases."""

from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum


class FileTier(str, Enum):
    T0_ENTRY_CONFIG = "T0"   # README, package.json, Dockerfile, CI configs
    T1_CORE_SOURCE = "T1"    # Business logic in src/, lib/, app/
    T2_SUPPORTING = "T2"     # Utils, helpers, middleware
    T3_TESTS = "T3"          # Test files
    T4_DOCS = "T4"           # Documentation (non-README .md, docs/)
    T5_GENERATED = "T5"      # Migrations, fixtures, snapshots — skip


@dataclass
class FileInfo:
    path: str           # Relative to repo root
    size_bytes: int
    extension: str      # Including dot, e.g. ".py"


@dataclass
class LanguageStats:
    count: int
    total_bytes: int


@dataclass
class CloneScanResult:
    temp_dir: str
    repo_dir: str
    files: list[FileInfo]
    total_files: int
    total_size_bytes: int
    language_breakdown: dict[str, LanguageStats]  # extension → stats
    entry_points: list[str]                        # relative paths to detected entry files
    clone_duration_ms: int


@dataclass
class FilterResult:
    classified: dict[str, list[FileInfo]]  # FileTier value → files
    excluded_count: int
    excluded_size_bytes: int
    tier_counts: dict[str, int]            # FileTier value → count
    exclusion_reasons: dict[str, int] = field(default_factory=dict)  # reason → count


@dataclass
class DependencyGraph:
    nodes: list[str]                     # file paths
    edges: list[tuple[str, str]]         # (importer, imported)
    in_degree: dict[str, int]            # filepath → number of importers
    centrality: dict[str, float]         # filepath → 0.0–1.0
    external_deps: list[str]             # unresolved external packages
    modules: dict[str, list[str]]        # top-level dir → files


@dataclass
class AssemblyResult:
    content: str                  # Final markdown document
    actual_tokens: int
    compression_ratio: float
    section_tokens: dict[str, int]
    truncated_files: list[str]
