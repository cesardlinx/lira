"""
Unit tests for timestamp normalization
"""

import pytest
from insights.openai_provider import normalize_timestamp


class TestNormalizeTimestamp:
    """Tests for the normalize_timestamp function"""
    
    def test_numeric_float_passthrough(self):
        """Test that numeric floats pass through unchanged"""
        assert normalize_timestamp(970.5) == 970.5
        assert normalize_timestamp(0.0) == 0.0
        assert normalize_timestamp(123.456) == 123.456
    
    def test_numeric_int_to_float(self):
        """Test that integers are converted to floats"""
        assert normalize_timestamp(45) == 45.0
        assert normalize_timestamp(0) == 0.0
        assert normalize_timestamp(3600) == 3600.0
    
    def test_mmss_format(self):
        """Test MM:SS string format conversion"""
        assert normalize_timestamp("16:10") == 970.0  # 16*60 + 10
        assert normalize_timestamp("00:45") == 45.0   # 0*60 + 45
        assert normalize_timestamp("01:00") == 60.0   # 1*60 + 0
        assert normalize_timestamp("59:59") == 3599.0 # 59*60 + 59
    
    def test_mmss_with_decimal_seconds(self):
        """Test MM:SS.s format with decimal seconds"""
        assert normalize_timestamp("16:10.5") == 970.5   # 16*60 + 10.5
        assert normalize_timestamp("00:45.25") == 45.25  # 0*60 + 45.25
    
    def test_hhmmss_format(self):
        """Test HH:MM:SS string format conversion"""
        assert normalize_timestamp("01:02:03") == 3723.0  # 1*3600 + 2*60 + 3
        assert normalize_timestamp("00:16:10") == 970.0   # 0*3600 + 16*60 + 10
        assert normalize_timestamp("02:30:45") == 9045.0  # 2*3600 + 30*60 + 45
    
    def test_hhmmss_with_decimal_seconds(self):
        """Test HH:MM:SS.s format with decimal seconds"""
        assert normalize_timestamp("01:02:03.5") == 3723.5  # 1*3600 + 2*60 + 3.5
        assert normalize_timestamp("00:00:45.75") == 45.75  # 45.75 seconds
    
    def test_ss_format(self):
        """Test plain seconds string format"""
        assert normalize_timestamp("45") == 45.0
        assert normalize_timestamp("0") == 0.0
        assert normalize_timestamp("123.456") == 123.456
    
    def test_empty_string(self):
        """Test empty string returns 0.0"""
        assert normalize_timestamp("") == 0.0
        assert normalize_timestamp("   ") == 0.0  # Whitespace only
    
    def test_invalid_string(self):
        """Test invalid strings return 0.0"""
        assert normalize_timestamp("invalid") == 0.0
        assert normalize_timestamp("12:34:56:78") == 0.0  # Too many colons
        assert normalize_timestamp("abc:def") == 0.0
    
    def test_none_and_invalid_types(self):
        """Test None and invalid types return 0.0"""
        assert normalize_timestamp(None) == 0.0
        assert normalize_timestamp([]) == 0.0
        assert normalize_timestamp({}) == 0.0
    
    def test_negative_numbers(self):
        """Test negative numbers are handled (passed through as negative)"""
        # The function currently doesn't validate negative, but returns them
        # This documents current behavior; we may want to clamp to 0.0 later
        assert normalize_timestamp(-10.0) == -10.0
    
    def test_whitespace_handling(self):
        """Test that leading/trailing whitespace is stripped"""
        assert normalize_timestamp("  16:10  ") == 970.0
        assert normalize_timestamp("\t45\n") == 45.0
    
    def test_real_world_examples(self):
        """Test real-world timestamp examples"""
        # 16 minutes 10 seconds (user's reported bug case)
        assert normalize_timestamp("16:10") == 970.0
        
        # 1 hour 2 minutes 3 seconds
        assert normalize_timestamp("01:02:03") == 3723.0
        
        # Short interviews
        assert normalize_timestamp("5:30") == 330.0
        
        # Long interviews
        assert normalize_timestamp("02:15:45") == 8145.0  # 2h 15m 45s


class TestTimestampNormalizationIntegration:
    """Integration tests for timestamp normalization in OpenAIInsightProvider"""
    
    def test_normalize_insight_timestamps_all_fields(self):
        """Test that all timestamp fields are normalized"""
        from insights.openai_provider import OpenAIInsightProvider
        
        provider = OpenAIInsightProvider(api_key="test_key")
        
        # Mock insights with string timestamps
        raw_insights = {
            "summary": {"bullets": [], "paragraph": ""},
            "questions": [
                {"question": "What is your experience?", "t_start": "16:10"},
                {"question": "Tell me about a project", "t_start": 120.5},
            ],
            "chapters": [
                {"title": "Intro", "t_start": "00:00", "t_end": "5:30"},
                {"title": "Technical", "t_start": 330.0, "t_end": "16:10"},
            ],
            "technologies": [
                {"name": "Python", "timestamps": ["2:15", 450.0, "16:10"], "snippet": "..."},
            ],
            "key_moments": [
                {"label": "Great answer", "reason": "...", "t_start": "10:30"},
            ],
            "recruiter_signals": [
                {"signal": "positive", "quote": "...", "t_start": "8:45"},
            ],
        }
        
        # Normalize
        normalized = provider._normalize_insight_timestamps(raw_insights)
        
        # Verify questions
        assert normalized["questions"][0]["t_start"] == 970.0  # "16:10"
        assert normalized["questions"][1]["t_start"] == 120.5  # Already numeric
        
        # Verify chapters
        assert normalized["chapters"][0]["t_start"] == 0.0     # "00:00"
        assert normalized["chapters"][0]["t_end"] == 330.0     # "5:30"
        assert normalized["chapters"][1]["t_start"] == 330.0   # Already numeric
        assert normalized["chapters"][1]["t_end"] == 970.0     # "16:10"
        
        # Verify technologies
        assert normalized["technologies"][0]["timestamps"][0] == 135.0  # "2:15"
        assert normalized["technologies"][0]["timestamps"][1] == 450.0  # Already numeric
        assert normalized["technologies"][0]["timestamps"][2] == 970.0  # "16:10"
        
        # Verify key_moments
        assert normalized["key_moments"][0]["t_start"] == 630.0  # "10:30"
        
        # Verify recruiter_signals
        assert normalized["recruiter_signals"][0]["t_start"] == 525.0  # "8:45"
    
    def test_normalize_handles_missing_fields(self):
        """Test that normalization handles missing or empty fields gracefully"""
        from insights.openai_provider import OpenAIInsightProvider
        
        provider = OpenAIInsightProvider(api_key="test_key")
        
        # Minimal insights
        raw_insights = {
            "summary": {"bullets": [], "paragraph": ""},
            "questions": [],
            "chapters": [],
            "technologies": [],
            "key_moments": [],
            "recruiter_signals": [],
        }
        
        # Should not raise an error
        normalized = provider._normalize_insight_timestamps(raw_insights)
        
        assert normalized["questions"] == []
        assert normalized["chapters"] == []
    
    def test_normalize_handles_malformed_entries(self):
        """Test that normalization handles entries missing timestamp fields"""
        from insights.openai_provider import OpenAIInsightProvider
        
        provider = OpenAIInsightProvider(api_key="test_key")
        
        # Insights with some entries missing timestamps
        raw_insights = {
            "summary": {"bullets": [], "paragraph": ""},
            "questions": [
                {"question": "Has timestamp", "t_start": "5:00"},
                {"question": "Missing timestamp"},  # No t_start field
            ],
            "chapters": [],
            "technologies": [],
            "key_moments": [],
            "recruiter_signals": [],
        }
        
        # Should not raise an error
        normalized = provider._normalize_insight_timestamps(raw_insights)
        
        # First question should be normalized
        assert normalized["questions"][0]["t_start"] == 300.0
        
        # Second question should be unchanged (missing field not added)
        assert "t_start" not in normalized["questions"][1]


class TestFormatTimeConsistency:
    """Tests to ensure backend and frontend timestamp handling is consistent"""
    
    def test_backend_normalizes_string_timestamps(self):
        """Test that backend normalizes string timestamps to numeric"""
        # This verifies the bug fix: "16:10" should become 970.0
        result = normalize_timestamp("16:10")
        assert isinstance(result, float)
        assert result == 970.0
    
    def test_backend_preserves_numeric_timestamps(self):
        """Test that backend preserves already-numeric timestamps"""
        result = normalize_timestamp(970.0)
        assert isinstance(result, float)
        assert result == 970.0
    
    def test_format_examples_for_frontend(self):
        """Document expected frontend formatting (for reference)"""
        # Frontend should receive: 970.0 (numeric seconds)
        # Frontend should display: "16:10" (formatted string)
        # Frontend should seek with: 970.0 (numeric seconds)
        
        # These are the values the backend will send
        backend_values = [
            normalize_timestamp("16:10"),    # 970.0
            normalize_timestamp("01:02:03"),  # 3723.0
            normalize_timestamp("00:45"),     # 45.0
        ]
        
        assert backend_values == [970.0, 3723.0, 45.0]

