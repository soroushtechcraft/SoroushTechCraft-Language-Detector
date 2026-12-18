from __future__ import annotations

import importlib

import pytest

pytest.importorskip("fastapi")
TestClient = importlib.import_module("fastapi.testclient").TestClient
api = importlib.import_module("language_detector.api")


def test_health_endpoint():
    client = TestClient(api.app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_text_endpoint_returns_ranked_candidates(monkeypatch):
    class Prediction:
        language = "fa"
        probability = 0.91

    monkeypatch.setattr(api, "detect_text_languages", lambda *_args, **_kwargs: [Prediction()])
    monkeypatch.setattr(api, "language_name", lambda _code: "Persian")
    client = TestClient(api.app)

    response = client.post("/detect/text", json={"text": "سلام، حال شما چطور است؟", "top_k": 1})

    assert response.status_code == 200
    assert response.json()["best"]["language"] == "fa"
    assert response.json()["best"]["language_name"] == "Persian"


def test_audio_endpoint_uses_whisper_engine(monkeypatch):
    from types import SimpleNamespace

    monkeypatch.setattr(
        api,
        "detect_audio_language",
        lambda *_args, **_kwargs: SimpleNamespace(
            language="fa",
            probability=0.88,
            transcription="سلام",
        ),
    )
    monkeypatch.setattr(api, "language_name", lambda _code: "Persian")
    client = TestClient(api.app)

    response = client.post(
        "/detect/audio",
        files={"file": ("sample.wav", b"fake-audio", "audio/wav")},
        data={"engine": "whisper", "segment_analysis": "false"},
    )

    assert response.status_code == 200
    assert response.json()["language"] == "fa"
    assert response.json()["transcription"] == "سلام"
