from __future__ import annotations

import sys
from types import SimpleNamespace

from language_detector import voxlingua as module


def test_voxlingua_normalizes_label_and_score(tmp_path, monkeypatch):
    audio = tmp_path / "speech.wav"
    audio.write_bytes(b"audio")

    class FakeSamples(list):
        ndim = 1

    class FakeTensor:
        def unsqueeze(self, _dimension):
            return self

    class FakeModel:
        def classify_batch(self, _waveform, _lengths):
            return None, [0.87], None, ["fa: Persian"]

    fake_numpy = SimpleNamespace(ascontiguousarray=lambda value: value)
    fake_soundfile = SimpleNamespace(
        read=lambda *_args, **_kwargs: (FakeSamples([0.0, 0.1]), 16_000)
    )
    fake_torch = SimpleNamespace(
        from_numpy=lambda _value: FakeTensor(),
        ones=lambda _count: FakeTensor(),
    )
    fake_torchaudio = SimpleNamespace(
        functional=SimpleNamespace(resample=lambda waveform, **_kwargs: waveform)
    )
    monkeypatch.setitem(sys.modules, "numpy", fake_numpy)
    monkeypatch.setitem(sys.modules, "soundfile", fake_soundfile)
    monkeypatch.setitem(sys.modules, "torch", fake_torch)
    monkeypatch.setitem(sys.modules, "torchaudio", fake_torchaudio)
    monkeypatch.setattr(module, "_load_model", lambda: FakeModel())

    result = module.detect_audio_language_voxlingua(audio)

    assert result.language == "fa"
    assert result.score == 0.87
    assert result.model == "VoxLingua107 ECAPA-TDNN"
