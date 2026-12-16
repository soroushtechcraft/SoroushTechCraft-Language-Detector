from __future__ import annotations

from language_detector import voxlingua as module


def test_voxlingua_normalizes_label_and_score(tmp_path, monkeypatch):
    audio = tmp_path / "speech.wav"
    audio.write_bytes(b"audio")

    class FakeModel:
        def classify_file(self, _path):
            return None, [0.87], None, ["fa: Persian"]

    monkeypatch.setattr(module, "_load_model", lambda: FakeModel())
    result = module.detect_audio_language_voxlingua(audio)

    assert result.language == "fa"
    assert result.score == 0.87
    assert result.model == "VoxLingua107 ECAPA-TDNN"
