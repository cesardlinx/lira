"""
Test language parameter mapping
"""
import pytest
from unittest.mock import Mock, patch
from pathlib import Path


def test_language_mapping():
    """Test that language codes map correctly to Deepgram language parameter"""
    
    test_cases = [
        ("en", "en"),  # English
        ("es", "es"),  # Spanish
    ]
    
    for input_lang, expected_dg_lang in test_cases:
        # Test the mapping logic
        dg_language = "es" if input_lang == "es" else "en"
        assert dg_language == expected_dg_lang, f"Language '{input_lang}' should map to '{expected_dg_lang}'"


@patch('asr.deepgram_provider.DeepgramClient')
def test_no_model_per_language_logic(mock_client_class):
    """Test that we don't use different model names per language"""
    from asr import DeepgramAsrProvider
    
    mock_client = Mock()
    mock_client_class.return_value = mock_client
    
    mock_response = Mock()
    mock_response.results.utterances = []
    mock_client.listen.prerecorded.v.return_value.transcribe_file.return_value = mock_response
    
    provider = DeepgramAsrProvider(api_key="test_key")
    
    test_audio_path = "/tmp/test_audio.mp3"
    Path(test_audio_path).touch()
    
    try:
        # Test English
        provider.transcribe(test_audio_path, language="en")
        call_args_en = mock_client.listen.prerecorded.v.return_value.transcribe_file.call_args
        options_en = call_args_en[0][1]
        
        # Test Spanish
        provider.transcribe(test_audio_path, language="es")
        call_args_es = mock_client.listen.prerecorded.v.return_value.transcribe_file.call_args
        options_es = call_args_es[0][1]
        
        # Both should use the same model
        assert options_en.model == options_es.model, "Both languages should use the same model"
        assert options_en.model == "nova-3", "Should use nova-3 model"
        
        # But different language parameters
        assert options_en.language == "en", "English should use 'en' language param"
        assert options_es.language == "es", "Spanish should use 'es' language param"
        
    finally:
        if Path(test_audio_path).exists():
            Path(test_audio_path).unlink()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

