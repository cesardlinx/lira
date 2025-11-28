"""
Unit tests for dynamic chapter calculation logic.

Tests the _calculate_chapter_range method to ensure correct chapter counts
are generated based on audio duration.
"""

import sys
from pathlib import Path

import pytest

# Add src to path
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from insights.openai_provider import OpenAIInsightProvider  # noqa: E402


class TestChapterCalculation:
    """Test suite for dynamic chapter count calculation."""

    @pytest.fixture
    def provider(self):
        """Create OpenAIInsightProvider instance for testing."""
        # Use a dummy API key since we're only testing the calculation logic
        return OpenAIInsightProvider(api_key="test-key")

    def test_short_audio_under_10_minutes(self, provider):
        """Test chapter range for audio < 10 minutes."""
        # Test cases for < 10 minutes (< 600 seconds)
        test_cases = [
            (60, (3, 4)),    # 1 minute
            (300, (3, 4)),   # 5 minutes
            (360, (3, 4)),   # 6 minutes
            (540, (3, 4)),   # 9 minutes
            (599, (3, 4)),   # 9 minutes 59 seconds
        ]

        for duration_seconds, expected in test_cases:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            assert (min_chap, max_chap) == expected, (
                f"For {duration_seconds}s ({duration_seconds/60:.1f} min), "
                f"expected {expected}, got ({min_chap}, {max_chap})"
            )

    def test_medium_audio_10_to_30_minutes(self, provider):
        """Test chapter range for audio 10-30 minutes."""
        # Test cases for 10-30 minutes (600-1800 seconds)
        test_cases = [
            (600, (5, 6)),    # 10 minutes (boundary)
            (900, (5, 6)),    # 15 minutes
            (1320, (5, 6)),   # 22 minutes
            (1800, (5, 6)),   # 30 minutes (upper boundary)
        ]

        for duration_seconds, expected in test_cases:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            assert (min_chap, max_chap) == expected, (
                f"For {duration_seconds}s ({duration_seconds/60:.1f} min), "
                f"expected {expected}, got ({min_chap}, {max_chap})"
            )

    def test_long_audio_30_to_60_minutes(self, provider):
        """Test chapter range for audio 30-60 minutes."""
        # Test cases for 30-60 minutes (1800-3600 seconds)
        test_cases = [
            (1801, (6, 8)),   # Just over 30 minutes
            (2700, (6, 8)),   # 45 minutes
            (3000, (6, 8)),   # 50 minutes
            (3600, (6, 8)),   # 60 minutes (upper boundary)
        ]

        for duration_seconds, expected in test_cases:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            assert (min_chap, max_chap) == expected, (
                f"For {duration_seconds}s ({duration_seconds/60:.1f} min), "
                f"expected {expected}, got ({min_chap}, {max_chap})"
            )

    def test_very_long_audio_over_60_minutes(self, provider):
        """Test chapter range for audio > 60 minutes."""
        # Test cases for > 60 minutes (> 3600 seconds)
        test_cases = [
            (3601, (8, 10)),  # Just over 60 minutes
            (4800, (8, 10)),  # 80 minutes
            (5400, (8, 10)),  # 90 minutes
            (7200, (8, 10)),  # 120 minutes (2 hours)
        ]

        for duration_seconds, expected in test_cases:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            assert (min_chap, max_chap) == expected, (
                f"For {duration_seconds}s ({duration_seconds/60:.1f} min), "
                f"expected {expected}, got ({min_chap}, {max_chap})"
            )

    def test_none_duration_returns_default(self, provider):
        """Test that None duration returns default range."""
        min_chap, max_chap = provider._calculate_chapter_range(None)
        assert (min_chap, max_chap) == (4, 6), (
            "None duration should return default (4, 6)"
        )

    def test_boundary_conditions(self, provider):
        """Test exact boundary values."""
        # Test exact boundaries
        boundaries = [
            (599, (3, 4)),    # Just under 10 minutes
            (600, (5, 6)),    # Exactly 10 minutes
            (1799, (5, 6)),   # Just under 30 minutes
            (1800, (5, 6)),   # Exactly 30 minutes
            (3599, (6, 8)),   # Just under 60 minutes
            (3600, (6, 8)),   # Exactly 60 minutes
            (3601, (8, 10)),  # Just over 60 minutes
        ]

        for duration_seconds, expected in boundaries:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            assert (min_chap, max_chap) == expected, (
                f"Boundary test: {duration_seconds}s ({duration_seconds/60:.1f} min), "
                f"expected {expected}, got ({min_chap}, {max_chap})"
            )

    def test_realistic_interview_durations(self, provider):
        """Test with realistic interview durations."""
        # Common interview lengths with expected chapter ranges
        realistic_cases = [
            (360, (3, 4)),    # 6-minute quick screen
            (900, (5, 6)),    # 15-minute phone screen
            (1800, (5, 6)),   # 30-minute initial interview
            (2700, (6, 8)),   # 45-minute technical interview
            (3600, (6, 8)),   # 60-minute on-site interview
            (4800, (8, 10)),  # 80-minute panel interview
        ]

        for duration_seconds, expected in realistic_cases:
            min_chap, max_chap = provider._calculate_chapter_range(duration_seconds)
            duration_minutes = duration_seconds / 60
            assert (min_chap, max_chap) == expected, (
                f"Realistic case: {duration_minutes:.0f}-minute interview "
                f"expected {expected} chapters, got ({min_chap}, {max_chap})"
            )

    def test_chapter_range_is_always_valid(self, provider):
        """Test that min_chapters is always less than or equal to max_chapters."""
        # Test a wide range of durations
        test_durations = [60, 300, 600, 900, 1800, 2700, 3600, 4800, 7200]

        for duration in test_durations:
            min_chap, max_chap = provider._calculate_chapter_range(duration)
            assert min_chap <= max_chap, (
                f"Invalid range for {duration}s: min ({min_chap}) > max ({max_chap})"
            )
            assert min_chap >= 3, f"Minimum chapters too low: {min_chap} < 3"
            assert max_chap <= 10, f"Maximum chapters too high: {max_chap} > 10"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

