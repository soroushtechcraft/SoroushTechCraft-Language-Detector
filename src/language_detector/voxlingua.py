from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from os import getenv
from pathlib import Path


MODEL_SOURCE = "speechbrain/lang-id-voxlingua107-ecapa"
MODEL_DIR = Path(getenv("VOXLINGUA_MODEL_DIR", "models/voxlingua107"))


@dataclass(frozen=True)
class SpeechLanguagePrediction:
    language: str
    score: float
    model: str = "VoxLingua107 ECAPA-TDNN"


@lru_cache(maxsize=1)
def _load_model():
    """Load the optional VoxLingua107 model on first use."""
    try:
        from speechbrain.inference.classifiers import EncoderClassifier
    except ImportError as exc:
        raise RuntimeError(
            'VoxLingua107 requires the optional dependencies: pip install -e ".[low-resource]"'
        ) from exc

    device = os.getenv("VOXLINGUA_DEVICE", "cpu")
    return EncoderClassifier.from_hparams(
        source=MODEL_SOURCE,
        savedir=str(MODEL_DIR),
        run_opts={"device": device},
    )


def detect_audio_language_voxlingua(
    audio_path: str | Path,
) -> SpeechLanguagePrediction:
    """Identify an utterance using the independent VoxLingua107 speech model.

    The upstream model card describes 107 language classes. It is a closed-set
    classifier: it always chooses among its known labels and is not an
    unknown-language detector.
    """
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")

    model = _load_model()
    _all_scores, score, _index, labels = model.classify_file(str(path))
    raw_label = str(labels[0]).strip().lower()
    language = raw_label.split(":", maxsplit=1)[0].strip()
    if not language:
        raise RuntimeError("VoxLingua107 returned an empty language label.")

    if hasattr(_all_scores, "softmax"):
        score_value = float(_all_scores.softmax(dim=-1).max().item())
    else:
        raw_score = score[0]
        score_value = (
            float(raw_score.detach().cpu())
            if hasattr(raw_score, "detach")
            else float(raw_score)
        )
        if score_value < 0:
            import math

            score_value = math.exp(score_value)
    return SpeechLanguagePrediction(
        language=language,
        score=max(0.0, min(score_value, 1.0)),
    )
