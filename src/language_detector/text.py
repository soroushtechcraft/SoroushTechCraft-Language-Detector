from __future__ import annotations

import os
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

MODEL_URL = "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz"
DEFAULT_MODEL_PATH = Path(os.getenv("FASTTEXT_MODEL_PATH", "models/lid.176.ftz"))
MINIMUM_MODEL_SIZE = 100_000


@dataclass(frozen=True)
class TextPrediction:
    """One language candidate and its FastText model score."""

    language: str
    probability: float


def _ensure_model(model_path: Path) -> Path:
    """Download the compressed FastText model atomically when it is absent."""
    if model_path.is_file() and model_path.stat().st_size > MINIMUM_MODEL_SIZE:
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = model_path.with_suffix(model_path.suffix + ".download")
    request = urllib.request.Request(
        MODEL_URL,
        headers={"User-Agent": "SoroushTechCraft-Language-Detector/0.1"},
    )
    try:
        with (
            urllib.request.urlopen(request, timeout=120) as response,
            temporary_path.open("wb") as output,
        ):
            while chunk := response.read(1024 * 1024):
                output.write(chunk)

        if temporary_path.stat().st_size <= MINIMUM_MODEL_SIZE:
            raise RuntimeError("Downloaded FastText model is unexpectedly small.")

        temporary_path.replace(model_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()

    return model_path


@lru_cache(maxsize=2)
def _load_model(model_path_string: str):
    """Load and cache the FastText model."""
    import fasttext

    model_path = _ensure_model(Path(model_path_string))
    return fasttext.load_model(str(model_path))


def detect_text_languages(text: str, top_k: int = 5) -> list[TextPrediction]:
    """Return the top FastText language candidates for a text sample."""
    if not isinstance(text, str):
        raise TypeError("text must be a string.")

    cleaned = " ".join(text.strip().split())
    if len(cleaned) < 3:
        raise ValueError("Text is too short. Provide at least a few characters.")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or not 1 <= top_k <= 10:
        raise ValueError("top_k must be an integer between 1 and 10.")

    model = _load_model(str(DEFAULT_MODEL_PATH.resolve()))
    labels, scores = model.predict(cleaned, k=top_k)

    from .common import normalize_language_code

    return [
        TextPrediction(
            language=normalize_language_code(label),
            probability=float(score),
        )
        for label, score in zip(labels, scores, strict=True)
    ]
