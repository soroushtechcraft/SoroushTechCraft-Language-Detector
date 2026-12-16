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
