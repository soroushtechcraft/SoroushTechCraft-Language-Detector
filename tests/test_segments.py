from __future__ import annotations

from types import SimpleNamespace

import pytest

from language_detector import segments as segment_module


def test_segment_detection_uses_transcript_language_predictions(tmp_path, monkeypatch):
    audio = tmp_path / "sample.wav"
    audio.write_bytes(b"placeholder")

    class FakeModel:
        def transcribe(self, *_args, **_kwargs):
            return iter([
                SimpleNamespace(start=0.0, end=2.0, text="Good morning everyone"),
                SimpleNamespace(start=2.0, end=4.0, text="Bonjour tout le monde"),
                SimpleNamespace(start=4.0, end=4.2, text="Hi"),
            ]), SimpleNamespace(language="en")

    monkeypatch.setattr(segment_module, "_load_whisper_model", lambda _size: FakeModel())

    class Prediction:
        def __init__(self, language, probability):
            self.language = language
            self.probability = probability

    def fake_text_detection(text, top_k):
        assert top_k == 3
        return [Prediction("fr" if text.startswith("Bonjour") else "en", 0.9)]

    monkeypatch.setattr(segment_module, "detect_text_languages", fake_text_detection)
    result = segment_module.detect_audio_segments(audio)

    assert [item.language for item in result] == ["en", "fr", "und"]
    assert result[1].start == 2.0
    assert result[2].method == "segment_too_short"


def test_segment_detection_rejects_too_small_minimum(tmp_path):
    audio = tmp_path / "sample.wav"
    audio.write_bytes(b"placeholder")
    with pytest.raises(ValueError, match="at least 3"):
        segment_module.detect_audio_segments(audio, min_segment_chars=2)
