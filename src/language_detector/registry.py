"""Machine-readable model coverage metadata.

Coverage is model-specific. These registries intentionally avoid claiming
that either engine supports every language or dialect.
"""
from __future__ import annotations

FASTTEXT_LABEL_COUNT = 176
FASTTEXT_MODEL_ID = "lid.176.ftz"
WHISPER_MODEL_FAMILY = "Whisper multilingual"

MODEL_COVERAGE = {
    "text": {
        "model": FASTTEXT_MODEL_ID,
        "label_count": FASTTEXT_LABEL_COUNT,
        "inventory_source": "FastText official language-identification model documentation",
        "notes": (
            "The model predicts among 176 labels. This is not a claim of "
            "complete world-language coverage or equal accuracy."
        ),
    },
    "speech": {
        "model": WHISPER_MODEL_FAMILY,
        "notes": (
            "Coverage and performance vary by model size, language, dialect, "
            "recording quality, and domain. Validate per language."
        ),
    },
    "low_resource_speech": {
        "model": "SpeechBrain VoxLingua107 ECAPA-TDNN",
        "label_count": 107,
        "model_card": "https://huggingface.co/speechbrain/lang-id-voxlingua107-ecapa",
        "license": "Apache-2.0",
        "notes": (
            "Independent closed-set utterance classifier. Coverage is not "
            "equivalent to equal accuracy; low-resource performance requires "
            "language-specific validation."
        ),
    },
}


def get_model_coverage() -> dict:
    """Return a copy of the documented model coverage metadata."""
    return {key: value.copy() for key, value in MODEL_COVERAGE.items()}
