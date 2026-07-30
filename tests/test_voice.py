import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from unittest.mock import MagicMock, patch
import voice


def test_transcribe_audio_returns_string_on_failure(tmp_path):
    audio = tmp_path / "test.wav"
    audio.write_bytes(b"fake audio data")

    with patch('voice.Groq', side_effect=Exception("API down")):
        result = voice.transcribe_audio(str(audio), "Roman Urdu")

    assert result is None


def test_transcribe_audio_missing_file():
    result = voice.transcribe_audio("/nonexistent/audio.wav", "English")
    assert result is None


def test_handle_voice_query_returns_tuple(tmp_path):
    audio = tmp_path / "test.wav"
    audio.write_bytes(b"fake audio data")

    with patch('voice.transcribe_audio', return_value="Kitna profit hua?"):
        with patch('voice.call_model', return_value="Aap ka profit 20% hai."):
            transcript, response = voice.handle_voice_query(str(audio), "Roman Urdu")

    assert transcript == "Kitna profit hua?"
    assert response == "Aap ka profit 20% hai."


def test_handle_voice_query_none_audio():
    transcript, response = voice.handle_voice_query(None, "English")
    assert isinstance(transcript, str)
    assert isinstance(response, str)


def test_language_map_coverage():
    assert voice.LANGUAGE_MAP["Roman Urdu"] == "ur"
    assert voice.LANGUAGE_MAP["Urdu"] == "ur"
    assert voice.LANGUAGE_MAP["English"] == "en"
