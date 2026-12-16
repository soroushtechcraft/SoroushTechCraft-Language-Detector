from __future__ import annotations

from language_detector.acoustic_segments import detect_acoustic_language_segments


def test_rejects_missing_audio(tmp_path):
    missing = tmp_path / "missing.wav"
    try:
        detect_acoustic_language_segments(missing)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("Expected FileNotFoundError")
