from __future__ import annotations

import pytest

from language_detector.audio import detect_audio_language


def test_audio_detection_rejects_missing_file(tmp_path):
    missing_file = tmp_path / "missing.wav"

    with pytest.raises(FileNotFoundError):
        detect_audio_language(missing_file)


def test_audio_detection_rejects_unknown_model_size(tmp_path):
    audio_file = tmp_path / "sample.wav"
    audio_file.write_bytes(b"placeholder")

    with pytest.raises(ValueError, match="Unsupported model size"):
        detect_audio_language(audio_file, model_size="not-a-model")
