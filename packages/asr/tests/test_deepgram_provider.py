"""
Unit tests for DeepgramAsrProvider language mapping
"""

from unittest.mock import MagicMock, patch

import pytest
from asr.deepgram_provider import DeepgramAsrProvider
from deepgram import DeepgramClient, FileSource, PrerecordedOptions


@pytest.fixture
def mock_deepgram_client():
    """Mock Deepgram client"""
    with patch("asr.deepgram_provider.DeepgramClient") as MockClient:
        mock_instance = MockClient.return_value
        mock_listen = MagicMock()
        mock_prerecorded = MagicMock()
        mock_v = MagicMock()
        mock_transcribe = MagicMock()

        # Setup the chain: listen.prerecorded.v("1").transcribe_file
        mock_instance.listen = mock_listen
        mock_listen.prerecorded = mock_prerecorded
        mock_prerecorded.v.return_value = mock_v
        mock_v.transcribe_file = mock_transcribe

        # Mock successful response
        mock_response = MagicMock()
        mock_response.results.utterances = []
        mock_transcribe.return_value = mock_response

        yield mock_instance


@pytest.fixture
def deepgram_provider(mock_deepgram_client):
    """Create DeepgramAsrProvider instance with mocked client"""
    return DeepgramAsrProvider(api_key="test_key")


def test_transcribe_english_model_and_language(
    deepgram_provider, mock_deepgram_client, tmp_path
):
    """Test that English transcription uses nova-3 with language='en'"""
    audio_file = tmp_path / "test_en.mp3"
    audio_file.write_bytes(b"dummy_audio_data")

    deepgram_provider.transcribe(str(audio_file), language="en")

    # Verify the API was called
    mock_deepgram_client.listen.prerecorded.v.assert_called_once_with("1")

    # Get the call arguments
    args, kwargs = (
        mock_deepgram_client.listen.prerecorded.v.return_value.transcribe_file.call_args
    )

    # Verify the file source
    assert isinstance(args[0], dict)
    assert args[0]["buffer"] == b"dummy_audio_data"

    # Verify the options
    options = kwargs["options"]
    assert options.model == "nova-3"
    assert options.language == "en"
    assert options.diarize is True
    assert options.utterances is True
    assert options.smart_format is True
    assert options.detect_language is False


def test_transcribe_spanish_model_and_language(
    deepgram_provider, mock_deepgram_client, tmp_path
):
    """Test that Spanish transcription uses nova-3 with language='es'"""
    audio_file = tmp_path / "test_es.mp3"
    audio_file.write_bytes(b"dummy_audio_data")

    deepgram_provider.transcribe(str(audio_file), language="es")

    # Verify the API was called
    mock_deepgram_client.listen.prerecorded.v.assert_called_once_with("1")

    # Get the call arguments
    args, kwargs = (
        mock_deepgram_client.listen.prerecorded.v.return_value.transcribe_file.call_args
    )

    # Verify the file source
    assert isinstance(args[0], dict)
    assert args[0]["buffer"] == b"dummy_audio_data"

    # Verify the options
    options = kwargs["options"]
    assert options.model == "nova-3"
    assert options.language == "es"
    assert options.diarize is True
    assert options.utterances is True
    assert options.smart_format is True
    assert options.detect_language is False


def test_transcribe_file_not_found(deepgram_provider):
    """Test that FileNotFoundError is raised for non-existent files"""
    with pytest.raises(FileNotFoundError, match="Audio file not found"):
        deepgram_provider.transcribe("non_existent_file.mp3", language="en")


def test_transcribe_deepgram_api_failure(
    deepgram_provider, mock_deepgram_client, tmp_path
):
    """Test that RuntimeError is raised on Deepgram API failure"""
    audio_file = tmp_path / "test_fail.mp3"
    audio_file.write_bytes(b"dummy_audio_data")

    mock_deepgram_client.listen.prerecorded.v.return_value.transcribe_file.side_effect = Exception(
        "API Error"
    )

    with pytest.raises(RuntimeError, match="Deepgram transcription failed: API Error"):
        deepgram_provider.transcribe(str(audio_file), language="en")


def test_transcribe_timeout_error(deepgram_provider, mock_deepgram_client, tmp_path):
    """Test that RuntimeError is raised on timeout"""
    audio_file = tmp_path / "test_timeout.mp3"
    audio_file.write_bytes(b"dummy_audio_data")

    mock_deepgram_client.listen.prerecorded.v.return_value.transcribe_file.side_effect = TimeoutError(
        "The read operation timed out"
    )

    with pytest.raises(
        RuntimeError, match="Deepgram transcription timed out after 600.0s"
    ):
        deepgram_provider.transcribe(str(audio_file), language="en")


def test_language_mapping_invalid_defaults_to_english(
    deepgram_provider, mock_deepgram_client, tmp_path
):
    """Test that invalid language codes default to English"""
    audio_file = tmp_path / "test_invalid.mp3"
    audio_file.write_bytes(b"dummy_audio_data")

    # Pass an invalid language code
    deepgram_provider.transcribe(str(audio_file), language="fr")

    args, kwargs = (
        mock_deepgram_client.listen.prerecorded.v.return_value.transcribe_file.call_args
    )
    options = kwargs["options"]

    # Should default to English
    assert options.language == "en"
    assert options.model == "nova-3"
