from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .audio import _load_whisper_model
from .text import detect_text_languages


@dataclass(frozen=True)
class LanguageSegment:
    """A transcript segment with a text-derived language estimate."""

    start: float
    end: float
    text: str
    language: str
    score: float
    method: str


def detect_audio_segments(
    audio_path: str | Path,
    model_size: str = "small",
    min_segment_chars: int = 8,
    top_k: int = 3,
) -> list[LanguageSegment]:
    """Estimate language changes across Whisper speech segments.

    Whisper transcribes the recording first. FastText then estimates the
    language of each sufficiently long transcript segment. This is a
    transcript-based heuristic, not acoustic diarization or word-level LID.
    """
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if min_segment_chars < 3:
        raise ValueError("min_segment_chars must be at least 3")

    model = _load_whisper_model(model_size)
    raw_segments, _info = model.transcribe(
        str(path), task="transcribe", language=None, beam_size=5, vad_filter=True
    )

    results: list[LanguageSegment] = []
    for segment in raw_segments:
        text = (getattr(segment, "text", "") or "").strip()
        if not text:
            continue
        if len(text) >= min_segment_chars:
            try:
                prediction = detect_text_languages(text, top_k=top_k)[0]
                language, score = prediction.language, prediction.probability
                method = "fasttext_on_whisper_transcript"
            except (ValueError, RuntimeError):
                language, score = "und", 0.0
                method = "insufficient_text"
        else:
            language, score = "und", 0.0
            method = "segment_too_short"

        results.append(
            LanguageSegment(
                start=float(getattr(segment, "start", 0.0)),
                end=float(getattr(segment, "end", 0.0)),
                text=text,
                language=language,
                score=max(0.0, min(float(score), 1.0)),
                method=method,
            )
        )
    return results
