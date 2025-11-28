"""
Unit tests for time alignment utilities
"""

import pytest
from insights.time_alignment import (
    snap_to_transcript_anchor,
    snap_insights_to_transcript,
)


class TestSnapToTranscriptAnchor:
    """Tests for the snap_to_transcript_anchor function"""

    def test_exact_match_with_segment_start(self):
        """Test that exact segment start returns unchanged"""
        transcript = [
            {"t_start": 0.0, "t_end": 10.0, "text": "Hello"},
            {"t_start": 10.5, "t_end": 20.0, "text": "World"},
        ]
        result = snap_to_transcript_anchor(10.5, transcript)
        assert result == 10.5

    def test_time_within_segment_snaps_to_start(self):
        """Test that time within a segment snaps to its t_start"""
        transcript = [
            {"t_start": 0.0, "t_end": 10.0, "text": "Hello"},
            {"t_start": 10.5, "t_end": 20.0, "text": "World"},
            {"t_start": 420.0, "t_end": 445.0, "text": "Question here"},
        ]
        # 440.1 is within [420.0 - 2.0, 445.0 + 2.0]
        result = snap_to_transcript_anchor(440.1, transcript, tolerance=2.0)
        assert result == 420.0

    def test_time_just_before_segment_with_tolerance(self):
        """Test that time just before segment (within tolerance) snaps"""
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]
        # 419.0 is within tolerance of 420.0 start
        result = snap_to_transcript_anchor(419.0, transcript, tolerance=2.0)
        assert result == 420.0

    def test_time_just_after_segment_with_tolerance(self):
        """Test that time just after segment (within tolerance) snaps"""
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]
        # 446.5 is within tolerance of 445.0 end
        result = snap_to_transcript_anchor(446.5, transcript, tolerance=2.0)
        assert result == 420.0

    def test_closest_segment_within_max_distance(self):
        """Test snapping to closest segment when not within any segment"""
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "Earlier"},
            {"t_start": 420.0, "t_end": 430.0, "text": "Target"},
            {"t_start": 500.0, "t_end": 510.0, "text": "Later"},
        ]
        # 440.0 is not within any segment, but closest to 420.0
        # Distance is 20.0, which is within max_distance=30.0
        result = snap_to_transcript_anchor(440.0, transcript, max_distance=30.0)
        assert result == 420.0

    def test_no_snap_beyond_max_distance(self):
        """Test that timestamp is unchanged if beyond max_distance"""
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "Earlier"},
            {"t_start": 500.0, "t_end": 510.0, "text": "Later"},
        ]
        # 440.0 is 60 seconds from 500.0, beyond max_distance=30.0
        result = snap_to_transcript_anchor(440.0, transcript, max_distance=30.0)
        assert result == 440.0  # Unchanged

    def test_empty_transcript(self):
        """Test that empty transcript returns original timestamp"""
        result = snap_to_transcript_anchor(440.0, [])
        assert result == 440.0

    def test_negative_timestamp_returns_zero(self):
        """Test that negative timestamps are clamped to 0.0"""
        transcript = [{"t_start": 10.0, "t_end": 20.0, "text": "Test"}]
        result = snap_to_transcript_anchor(-5.0, transcript)
        assert result == 0.0

    def test_none_transcript(self):
        """Test that None transcript returns original timestamp"""
        result = snap_to_transcript_anchor(440.0, None)
        assert result == 440.0

    def test_multiple_segments_picks_closest(self):
        """Test that when multiple segments are close, picks the closest"""
        transcript = [
            {"t_start": 400.0, "t_end": 410.0, "text": "A"},
            {"t_start": 420.0, "t_end": 430.0, "text": "B"},
            {"t_start": 450.0, "t_end": 460.0, "text": "C"},
        ]
        # 425.0 is closest to 420.0 (5 seconds away)
        result = snap_to_transcript_anchor(425.0, transcript, max_distance=30.0)
        assert result == 420.0

    def test_real_world_example(self):
        """Test the reported bug scenario"""
        transcript = [
            {"t_start": 0.0, "t_end": 60.0, "text": "Introduction", "speaker": "A"},
            {"t_start": 60.5, "t_end": 120.0, "text": "Question 1", "speaker": "B"},
            {
                "t_start": 420.0,
                "t_end": 445.0,
                "text": "Technical question",
                "speaker": "B",
            },
            {"t_start": 445.5, "t_end": 490.0, "text": "Answer", "speaker": "A"},
        ]
        # LLM returned 440.1 for a signal, should snap to 420.0
        result = snap_to_transcript_anchor(440.1, transcript, tolerance=2.0)
        assert result == 420.0

    def test_tolerance_affects_segment_matching(self):
        """Test that tolerance parameter affects which segments match"""
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "Test"},
        ]
        # With tolerance=1.0, 112.0 is outside [100.0-1.0, 110.0+1.0]
        result1 = snap_to_transcript_anchor(112.0, transcript, tolerance=1.0)
        # Should snap to closest (100.0) if within max_distance
        assert result1 == 100.0

        # With tolerance=5.0, 112.0 is within [100.0-5.0, 110.0+5.0]
        result2 = snap_to_transcript_anchor(112.0, transcript, tolerance=5.0)
        # Should snap to segment start
        assert result2 == 100.0

    def test_segment_without_t_end(self):
        """Test handling of segments without t_end field"""
        transcript = [
            {"t_start": 100.0, "text": "Test"},  # No t_end
        ]
        # Should still work, treating t_end as t_start
        result = snap_to_transcript_anchor(100.5, transcript, tolerance=2.0)
        assert result == 100.0


class TestSnapInsightsToTranscript:
    """Tests for the snap_insights_to_transcript function"""

    def test_snap_key_moments(self):
        """Test that key_moments timestamps are snapped"""
        insights = {
            "key_moments": [
                {"label": "Great answer", "reason": "...", "t_start": 440.1},
                {"label": "Good question", "reason": "...", "t_start": 100.5},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "Test"},
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        result = snap_insights_to_transcript(insights, transcript)

        assert result["key_moments"][0]["t_start"] == 420.0  # Snapped from 440.1
        assert result["key_moments"][1]["t_start"] == 100.0  # Snapped from 100.5

    def test_snap_recruiter_signals(self):
        """Test that recruiter_signals timestamps are snapped"""
        insights = {
            "recruiter_signals": [
                {"signal": "positive", "quote": "...", "t_start": 440.1},
                {"signal": "neutral", "quote": "...", "t_start": 200.3},
            ]
        }
        transcript = [
            {"t_start": 200.0, "t_end": 210.0, "text": "Normal"},
            {"t_start": 420.0, "t_end": 445.0, "text": "Positive"},
        ]

        result = snap_insights_to_transcript(insights, transcript)

        assert result["recruiter_signals"][0]["t_start"] == 420.0
        assert result["recruiter_signals"][1]["t_start"] == 200.0

    def test_does_not_snap_other_sections(self):
        """Test that questions and technologies are NOT snapped by default"""
        insights = {
            "questions": [{"question": "What?", "t_start": 440.1}],
            "technologies": [
                {"name": "Python", "timestamps": [440.1, 500.2], "snippet": "..."}
            ],
            "key_moments": [{"label": "Test", "reason": "...", "t_start": 440.1}],
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        result = snap_insights_to_transcript(insights, transcript)

        # Questions should NOT be snapped (not in default sections list)
        assert result["questions"][0]["t_start"] == 440.1  # Unchanged

        # Technologies should NOT be snapped
        assert result["technologies"][0]["timestamps"][0] == 440.1  # Unchanged
        assert result["technologies"][0]["timestamps"][1] == 500.2  # Unchanged

        # Key moments SHOULD be snapped
        assert result["key_moments"][0]["t_start"] == 420.0  # Snapped

    def test_custom_sections_list(self):
        """Test that custom sections parameter works"""
        insights = {
            "key_moments": [{"label": "Test", "reason": "...", "t_start": 440.1}],
            "recruiter_signals": [
                {"signal": "positive", "quote": "...", "t_start": 440.1}
            ],
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        # Only snap key_moments
        result = snap_insights_to_transcript(
            insights, transcript, sections=["key_moments"]
        )

        assert result["key_moments"][0]["t_start"] == 420.0  # Snapped
        assert result["recruiter_signals"][0]["t_start"] == 440.1  # NOT snapped

    def test_handles_missing_sections(self):
        """Test that missing sections don't cause errors"""
        insights = {
            "summary": {"bullets": [], "paragraph": "Test"},
            # No key_moments or recruiter_signals
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        # Should not raise an error
        result = snap_insights_to_transcript(insights, transcript)

        assert "summary" in result

    def test_handles_empty_sections(self):
        """Test that empty sections are handled correctly"""
        insights = {
            "key_moments": [],
            "recruiter_signals": [],
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        result = snap_insights_to_transcript(insights, transcript)

        assert result["key_moments"] == []
        assert result["recruiter_signals"] == []

    def test_preserves_other_fields(self):
        """Test that other fields in moments/signals are preserved"""
        insights = {
            "key_moments": [
                {
                    "label": "Great answer",
                    "reason": "Detailed explanation",
                    "t_start": 440.1,
                    "extra_field": "preserved",
                }
            ]
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        result = snap_insights_to_transcript(insights, transcript)

        moment = result["key_moments"][0]
        assert moment["t_start"] == 420.0  # Snapped
        assert moment["label"] == "Great answer"  # Preserved
        assert moment["reason"] == "Detailed explanation"  # Preserved
        assert moment["extra_field"] == "preserved"  # Preserved

    def test_tolerance_and_max_distance_parameters(self):
        """Test that tolerance and max_distance are passed through"""
        insights = {
            "key_moments": [
                {"label": "Far away", "reason": "...", "t_start": 500.0}
            ]
        }
        transcript = [
            {"t_start": 420.0, "t_end": 445.0, "text": "Question"},
        ]

        # With max_distance=50.0, should snap (distance = 80)
        result1 = snap_insights_to_transcript(
            insights.copy(), transcript, max_distance=50.0
        )
        # Won't snap because distance is 80, beyond 50
        assert result1["key_moments"][0]["t_start"] == 500.0

        # With max_distance=100.0, should snap
        result2 = snap_insights_to_transcript(
            insights.copy(), transcript, max_distance=100.0
        )
        assert result2["key_moments"][0]["t_start"] == 420.0  # Snapped

