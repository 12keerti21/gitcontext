"""Tests for token counting and assembly utilities."""

import pytest
from git_context.utils.tokens import count_tokens
from git_context.pipeline.assemble import allocate_budget, detect_framework


class TestCountTokens:
    def test_empty_string(self):
        assert count_tokens("") == 0

    def test_single_word(self):
        assert count_tokens("hello") > 0

    def test_longer_text(self):
        text = "def hello_world():\n    print('Hello, World!')\n"
        assert count_tokens(text) > 5

    def test_returns_int(self):
        assert isinstance(count_tokens("test"), int)


class TestAllocateBudget:
    def test_sum_approximately_equals_budget(self):
        budget = 128_000
        tier_counts = {"T0": 5, "T1": 50, "T2": 20, "T3": 10, "T4": 5, "T5": 0}
        alloc = allocate_budget(tier_counts, budget)
        total = sum(alloc.values())
        # Allow ±5% for rounding
        assert abs(total - budget) <= budget * 0.05

    def test_t1_gets_largest_share(self):
        tier_counts = {"T0": 5, "T1": 50, "T2": 20, "T3": 10, "T4": 5, "T5": 0}
        alloc = allocate_budget(tier_counts, 128_000)
        assert alloc.get("T1", 0) > alloc.get("T2", 0)
        assert alloc.get("T1", 0) > alloc.get("T0", 0)

    def test_empty_tiers_redistributed(self):
        tier_counts = {"T0": 5, "T1": 50, "T2": 20, "T3": 0, "T4": 0, "T5": 0}
        alloc_empty = allocate_budget(tier_counts, 128_000)
        tier_counts2 = {"T0": 5, "T1": 50, "T2": 20, "T3": 10, "T4": 5, "T5": 0}
        alloc_full = allocate_budget(tier_counts2, 128_000)
        # T1 should get more budget when T3/T4 are empty
        assert alloc_empty.get("T1", 0) >= alloc_full.get("T1", 0)


class TestDetectFramework:
    def test_fallback_with_no_entry_points(self):
        result = detect_framework([], {}, "/nonexistent")
        assert isinstance(result, str)

    def test_primary_language_fallback(self):
        from git_context.pipeline.models import LanguageStats
        lang = {".py": LanguageStats(count=10, total_bytes=5000)}
        result = detect_framework([], lang, "/nonexistent")
        assert "Python" in result
