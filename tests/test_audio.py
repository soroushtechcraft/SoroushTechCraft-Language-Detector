from __future__ import annotations

from types import SimpleNamespace

import pytest

from language_detector import audio as audio_module
from language_detector.audio import AudioDetection, detect_audio_language


def test_audio_detection_rejects_missing_file(tmp_path):
    missing_file = tmp_path / "missing.wav"

    with pytest.raises(FileNotFoundError):
        detect_audio_language(missing_file)


def test_audio_detection_rejects_unknown_model_size(tmp_path):
    audio_file = tmp_path / "sample.wav"
    audio_file.write_bytes(b"placeholder")

    with pytest.raises(ValueError, match="Unsupported model size"):
        detect_audio_language(audio_file, model_size="not-a-model")


def test_audio_detection_returns_language_and_transcription(tmp_path, monkeypatch):
    audio_file = tmp_path / "sample.wav"
    audio_file.write_bytes(b"placeholder")

    class FakeModel:
        def transcribe(self, _path, **_kwargs):
            segments = [
                SimpleNamespace(text=" Hello "),
                SimpleNamespace(text=" world "),
                SimpleNamespace(text=" "),
            ]
            info = SimpleNamespace(language="en", language_probability=0.93)
            return iter(segments), info

    monkeypatch.setattr(audio_module, "_load_whisper_model", lambda _size: FakeModel())

    result = detect_audio_language(audio_file)

    assert result == AudioDetection(
        language="en",
        probability=0.93,
        transcription="Hello world",
    )
