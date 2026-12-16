from __future__ import annotations

import os
import urllib.request
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

MODEL_URL = (
    "https://dl.fbaipublicfiles.com/fasttext/supervised-models/lid.176.ftz"
)
DEFAULT_MODEL_PATH = Path(
    os.getenv("FASTTEXT_MODEL_PATH", "models/lid.176.ftz")
)


@dataclass(frozen=True)
class TextPrediction:
    language: str
    probability: float


def _ensure_model(model_path: Path) -> Path:
    if model_path.is_file() and model_path.stat().st_size > 100_000:
        return model_path

    model_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = model_path.with_suffix(model_path.suffix + ".download")
    try:
        request = urllib.request.Request(
            MODEL_URL,
            headers={"User-Agent": "SoroushTechCraft-Language-Detector/0.1"},
        )
        with (
            urllib.request.urlopen(request, timeout=60) as response,
            temporary_path.open("wb") as output,
        ):
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
        if temporary_path.stat().st_size < 100_000:
            raise RuntimeError("Downloaded FastText model is unexpectedly small.")
        temporary_path.replace(model_path)
    finally:
        if temporary_path.exists():
            temporary_path.unlink()
    return model_path


@lru_cache(maxsize=2)
def _load_model(model_path_string: str):
    import fasttext

    model_path = _ensure_model(Path(model_path_string))
    return fasttext.load_model(str(model_path))


def detect_text_languages(
    text: str,
    top_k: int = 5,
) -> list[TextPrediction]:
    """Return the most likely language labels for a text sample."""
    cleaned = " ".join(text.strip().split())
    if len(cleaned) < 3:
        raise ValueError("Text is too short. Provide at least a few characters.")
    if not 1 <= top_k <= 10:
        raise ValueError("top_k must be between 1 and 10.")

    model = _load_model(str(DEFAULT_MODEL_PATH.resolve()))
    labels, scores = model.predict(cleaned, k=top_k)
    from .common import normalize_language_code

    return [
        TextPrediction(
            language=normalize_language_code(label),
            probability=float(score),
        )
        for label, score in zip(labels, scores)
    ]
