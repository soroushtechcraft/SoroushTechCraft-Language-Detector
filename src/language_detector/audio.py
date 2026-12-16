from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class AudioDetection:
    language: str
    probability: float
    transcription: str


@lru_cache(maxsize=3)
def _load_whisper_model(model_size: str):
    """Load and cache a faster-whisper model."""
    from faster_whisper import WhisperModel

    device = os.getenv("WHISPER_DEVICE", "auto")
    compute_type = os.getenv("WHISPER_COMPUTE_TYPE", "int8")
    return WhisperModel(model_size, device=device, compute_type=compute_type)


def detect_audio_language(
    audio_path: str,
    model_size: str = "small",
) -> AudioDetection:
    """Identify the dominant spoken language in an audio file.

    The returned language probability is Whisper's estimate for the detected
    language. It should not be interpreted as a calibrated correctness score.
    """
    if not os.path.isfile(audio_path):
        raise FileNotFoundError(f"Audio file does not exist: {audio_path}")

    model = _load_whisper_model(model_size)
    segments, info = model.transcribe(
        audio_path,
        task="transcribe",
        language=None,
        beam_size=5,
        vad_filter=True,
    )
    transcription = " ".join(
        segment.text.strip() for segment in segments if segment.text.strip()
    ).strip()

    language = getattr(info, "language", None)
    if not language:
        raise RuntimeError("The speech model could not identify a language.")

    probability = float(getattr(info, "language_probability", 0.0) or 0.0)
    return AudioDetection(
        language=language.lower(),
        probability=max(0.0, min(probability, 1.0)),
        transcription=transcription,
    )
