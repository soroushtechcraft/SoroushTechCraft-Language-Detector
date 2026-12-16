from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

SUPPORTED_MODEL_SIZES = {"tiny", "base", "small", "medium", "large-v3"}


@dataclass(frozen=True)
class AudioDetection:
    """Language identification result returned by the speech engine."""

    language: str
    probability: float
    transcription: str


@lru_cache(maxsize=1)
def _load_whisper_model(model_size: str):
    """Load and cache a faster-whisper model."""
    from faster_whisper import WhisperModel

    device = os.getenv("WHISPER_DEVICE", "auto")
    compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    return WhisperModel(model_size, device=device, compute_type=compute_type)


def detect_audio_language(
    audio_path: str | Path,
    model_size: str = "small",
) -> AudioDetection:
    """Identify the dominant spoken language in an audio file.

    Whisper estimates a language for the audio sample. It does not provide
    reliable word-by-word language segmentation for code-switched speech.
    The returned language probability is not a calibrated accuracy measure.
    """
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if model_size not in SUPPORTED_MODEL_SIZES:
        choices = ", ".join(sorted(SUPPORTED_MODEL_SIZES))
        raise ValueError(f"Unsupported model size. Choose one of: {choices}")

    model = _load_whisper_model(model_size)
    segments, info = model.transcribe(
        str(path),
        task="transcribe",
        language=None,
        beam_size=5,
        vad_filter=True,
    )
    transcription_parts = [
        segment.text.strip()
        for segment in segments
        if segment.text and segment.text.strip()
    ]

    language = getattr(info, "language", None)
    if not language:
        raise RuntimeError("The speech model could not identify a language.")

    probability = float(getattr(info, "language_probability", 0.0) or 0.0)
    return AudioDetection(
        language=language.lower(),
        probability=max(0.0, min(probability, 1.0)),
        transcription=" ".join(transcription_parts),
    )
