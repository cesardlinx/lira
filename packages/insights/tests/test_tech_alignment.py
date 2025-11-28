"""
Unit tests for technology alignment utilities
"""

import pytest
from insights.tech_alignment import (
    _normalize,
    _create_search_patterns,
    find_tech_occurrences_in_transcript,
    align_technologies_with_transcript,
    extract_snippet_from_transcript,
)


class TestNormalize:
    """Tests for the _normalize function"""

    def test_lowercase(self):
        assert _normalize("Python") == "python"
        assert _normalize("JAVASCRIPT") == "javascript"

    def test_strip_whitespace(self):
        assert _normalize("  Python  ") == "python"
        assert _normalize("\tReact\n") == "react"

    def test_collapse_spaces(self):
        assert _normalize("Vue   .js") == "vue .js"
        assert _normalize("Python  3.11") == "python 3.11"

    def test_remove_accents(self):
        assert _normalize("Café") == "cafe"
        assert _normalize("naïve") == "naive"

    def test_empty_string(self):
        assert _normalize("") == ""
        assert _normalize("   ") == ""

    def test_combined(self):
        assert _normalize("  Vue.JS  ") == "vue.js"


class TestCreateSearchPatterns:
    """Tests for the _create_search_patterns function"""

    def test_simple_name(self):
        patterns = _create_search_patterns("Python")
        assert "python" in patterns

    def test_dotjs_variants(self):
        patterns = _create_search_patterns("Vue.js")
        assert "vue.js" in patterns
        assert "vuejs" in patterns
        assert "vue" in patterns

    def test_reactjs(self):
        patterns = _create_search_patterns("React.js")
        assert "react.js" in patterns
        assert "reactjs" in patterns
        assert "react" in patterns

    def test_nodejs(self):
        patterns = _create_search_patterns("Node.js")
        assert "node.js" in patterns
        assert "nodejs" in patterns
        assert "node" in patterns

    def test_javascript_abbreviation(self):
        patterns = _create_search_patterns("JavaScript")
        assert "javascript" in patterns
        assert "js" in patterns


class TestFindTechOccurrencesInTranscript:
    """Tests for find_tech_occurrences_in_transcript"""

    def test_single_occurrence(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python for backend"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 1
        assert occurrences[0] == (100.0, 0)

    def test_multiple_occurrences(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
            {"t_start": 200.0, "t_end": 210.0, "text": "Python is great"},
            {"t_start": 300.0, "t_end": 310.0, "text": "Love Python"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 3
        assert occurrences[0] == (100.0, 0)
        assert occurrences[1] == (200.0, 1)
        assert occurrences[2] == (300.0, 2)

    def test_no_occurrences(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Java"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 0

    def test_case_insensitive(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use PYTHON"},
            {"t_start": 200.0, "t_end": 210.0, "text": "python is great"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 2

    def test_vuejs_variants(self):
        """Test that Vue.js matches various forms"""
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Vue.js"},
            {"t_start": 200.0, "t_end": 210.0, "text": "VueJS is great"},
            {"t_start": 300.0, "t_end": 310.0, "text": "Vue framework"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Vue.js", transcript)
        assert len(occurrences) == 3

    def test_word_level_timing(self):
        """Test that word-level timings are used when available"""
        transcript = [
            {
                "t_start": 100.0,
                "t_end": 110.0,
                "text": "I really love Python for backend",
                "words": [
                    {"start": 100.0, "end": 100.5, "text": "I"},
                    {"start": 100.6, "end": 101.2, "text": "really"},
                    {"start": 101.3, "end": 101.8, "text": "love"},
                    {"start": 101.9, "end": 102.5, "text": "Python"},
                    {"start": 102.6, "end": 103.0, "text": "for"},
                    {"start": 103.1, "end": 103.8, "text": "backend"},
                ],
            }
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 1
        # Should use word timing (101.9) not segment timing (100.0)
        assert occurrences[0][0] == 101.9

    def test_deduplication_within_5_seconds(self):
        """Test that occurrences within 5 seconds are deduplicated"""
        transcript = [
            {"t_start": 100.0, "t_end": 103.0, "text": "Python"},
            {"t_start": 102.0, "t_end": 105.0, "text": "Python again"},
            {"t_start": 200.0, "t_end": 210.0, "text": "Python later"},
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        # First two should be deduplicated (within 5s), third should remain
        assert len(occurrences) == 2
        assert occurrences[0][0] == 100.0
        assert occurrences[1][0] == 200.0

    def test_empty_transcript(self):
        occurrences = find_tech_occurrences_in_transcript("Python", [])
        assert len(occurrences) == 0

    def test_segment_without_text(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0},  # No text field
        ]
        occurrences = find_tech_occurrences_in_transcript("Python", transcript)
        assert len(occurrences) == 0

    def test_real_world_vuejs_example(self):
        """Test the reported bug scenario with Vue.js"""
        transcript = [
            {
                "t_start": 1193.0,
                "t_end": 1198.0,
                "text": "I've worked with Vue.js on several projects",
            },
        ]
        occurrences = find_tech_occurrences_in_transcript("Vue.js", transcript)
        assert len(occurrences) == 1
        assert occurrences[0][0] == 1193.0


class TestAlignTechnologiesWithTranscript:
    """Tests for align_technologies_with_transcript"""

    def test_align_single_technology(self):
        """Test aligning a single technology with one real occurrence"""
        insights = {
            "technologies": [
                {
                    "name": "Python",
                    "timestamps": [440.0, 1198.4],  # Hallucinated + slightly off
                    "snippet": "test",
                }
            ]
        }
        transcript = [
            {"t_start": 1193.0, "t_end": 1198.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(insights, transcript)

        # Should only have one timestamp (1193.0), the real occurrence
        assert len(result["technologies"]) == 1
        tech = result["technologies"][0]
        assert tech["name"] == "Python"
        assert len(tech["timestamps"]) == 1
        assert 1193.0 in tech["timestamps"]
        assert 440.0 not in tech["timestamps"]  # Hallucination dropped

    def test_drop_hallucinated_technology(self):
        """Test that technologies with no transcript match are dropped"""
        insights = {
            "technologies": [
                {"name": "Python", "timestamps": [100.0], "snippet": "test"},
                {"name": "Rust", "timestamps": [200.0], "snippet": "test"},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
            # No mention of Rust
        ]

        result = align_technologies_with_transcript(
            insights, transcript, drop_hallucinations=True
        )

        # Only Python should remain
        assert len(result["technologies"]) == 1
        assert result["technologies"][0]["name"] == "Python"

    def test_keep_hallucinated_technology_when_flag_false(self):
        """Test that hallucinations are kept when drop_hallucinations=False"""
        insights = {
            "technologies": [
                {"name": "Rust", "timestamps": [200.0], "snippet": "test"},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(
            insights, transcript, drop_hallucinations=False
        )

        # Rust should be kept even though not in transcript
        assert len(result["technologies"]) == 1
        assert result["technologies"][0]["name"] == "Rust"

    def test_multiple_real_occurrences(self):
        """Test technology mentioned multiple times"""
        insights = {
            "technologies": [
                {"name": "Python", "timestamps": [105.0], "snippet": "test"},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
            {"t_start": 200.0, "t_end": 210.0, "text": "Python is great"},
            {"t_start": 300.0, "t_end": 310.0, "text": "Love Python"},
        ]

        result = align_technologies_with_transcript(insights, transcript)

        tech = result["technologies"][0]
        # Should have all three real occurrences
        assert len(tech["timestamps"]) == 3
        assert 100.0 in tech["timestamps"]
        assert 200.0 in tech["timestamps"]
        assert 300.0 in tech["timestamps"]

    def test_llm_timestamp_matches_canonical(self):
        """Test LLM timestamp close to canonical is matched"""
        insights = {
            "technologies": [
                {
                    "name": "Python",
                    "timestamps": [1198.4],  # Slightly off from 1193.0
                    "snippet": "test",
                }
            ]
        }
        transcript = [
            {"t_start": 1193.0, "t_end": 1198.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(
            insights, transcript, max_time_drift=30.0
        )

        tech = result["technologies"][0]
        # Should use canonical timestamp, not LLM's
        assert len(tech["timestamps"]) == 1
        assert tech["timestamps"][0] == 1193.0

    def test_llm_timestamp_too_far_uses_all_canonical(self):
        """Test that if LLM timestamp is too far, all canonical are used"""
        insights = {
            "technologies": [
                {"name": "Python", "timestamps": [50.0], "snippet": "test"},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(
            insights, transcript, max_time_drift=10.0  # Tight tolerance
        )

        tech = result["technologies"][0]
        # LLM timestamp 50.0 is > 10s from 100.0, so use canonical
        assert len(tech["timestamps"]) == 1
        assert tech["timestamps"][0] == 100.0

    def test_no_llm_timestamps_uses_canonical(self):
        """Test that missing LLM timestamps uses all canonical"""
        insights = {
            "technologies": [
                {"name": "Python", "timestamps": [], "snippet": "test"},
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
            {"t_start": 200.0, "t_end": 210.0, "text": "Python again"},
        ]

        result = align_technologies_with_transcript(insights, transcript)

        tech = result["technologies"][0]
        assert len(tech["timestamps"]) == 2
        assert 100.0 in tech["timestamps"]
        assert 200.0 in tech["timestamps"]

    def test_preserves_other_fields(self):
        """Test that other technology fields are preserved"""
        insights = {
            "technologies": [
                {
                    "name": "Python",
                    "timestamps": [100.0],
                    "snippet": "I love Python",
                    "extra_field": "preserved",
                }
            ]
        }
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(insights, transcript)

        tech = result["technologies"][0]
        assert tech["name"] == "Python"
        assert tech["snippet"] == "I love Python"
        assert tech["extra_field"] == "preserved"

    def test_empty_technologies_list(self):
        """Test that empty technologies list doesn't cause errors"""
        insights = {"technologies": []}
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(insights, transcript)
        assert result["technologies"] == []

    def test_missing_technologies_section(self):
        """Test that missing technologies section is handled"""
        insights = {"summary": {"bullets": []}}
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]

        result = align_technologies_with_transcript(insights, transcript)
        assert "technologies" not in result or result["technologies"] == []


class TestExtractSnippetFromTranscript:
    """Tests for extract_snippet_from_transcript"""

    def test_extract_from_short_segment(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python for backend"},
        ]
        snippet = extract_snippet_from_transcript("Python", 105.0, transcript)
        assert snippet == "I use Python for backend"

    def test_extract_from_long_segment(self):
        """Test that long segments are truncated around the tech mention"""
        long_text = (
            "This is a very long transcript segment that goes on and on. "
            "We're talking about many different things here. "
            "Eventually we mention Python which is what we're looking for. "
            "Then we continue talking about other things for a while longer. "
            "More text here to make it really long."
        )
        transcript = [
            {"t_start": 100.0, "t_end": 150.0, "text": long_text},
        ]
        snippet = extract_snippet_from_transcript("Python", 105.0, transcript)
        
        # Should be truncated
        assert len(snippet) < len(long_text)
        # Should contain Python
        assert "Python" in snippet or "python" in snippet.lower()

    def test_segment_not_found(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0, "text": "I use Python"},
        ]
        snippet = extract_snippet_from_transcript("Python", 500.0, transcript)
        assert snippet == ""

    def test_segment_without_text(self):
        transcript = [
            {"t_start": 100.0, "t_end": 110.0},  # No text
        ]
        snippet = extract_snippet_from_transcript("Python", 105.0, transcript)
        assert snippet == ""

