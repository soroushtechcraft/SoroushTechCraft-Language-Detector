from __future__ import annotations

import pytest

from language_detector import text as text_module
from language_detector.text import TextPrediction, detect_text_languages


class FakeFastTextModel:
    def predict(self, text: str, k: int):
        assert text == "Hello world"
        return ["__label__en", "__label__fr"][:k], [0.98, 0.01][:k]


def test_text_detection_returns_normalized_candidates(monkeypatch):
    monkeypatch.setattr(
        text_module,
        "_load_model",
        lambda _path: FakeFastTextModel(),
    )

    predictions = detect_text_languages("  Hello   world  ", top_k=2)

    assert predictions == [
        TextPrediction(language="en", probability=0.98),
        TextPrediction(language="fr", probability=0.01),
    ]


@pytest.mark.parametrize("value", ["", "  ", "hi"])
def test_text_detection_rejects_short_text(value):
    with pytest.raises(ValueError, match="too short"):
        detect_text_languages(value)


@pytest.mark.parametrize("top_k", [0, 11, 1.5, True])
def test_text_detection_rejects_invalid_top_k(top_k):
    with pytest.raises(ValueError, match="top_k"):
        detect_text_languages("A sufficiently long sample", top_k=top_k)


def test_text_detection_rejects_non_string_input():
    with pytest.raises(TypeError, match="string"):
        detect_text_languages(None)  # type: ignore[arg-type]
