from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .voxlingua import _load_model


@dataclass(frozen=True)
class AcousticLanguageSegment:
    start: float
    end: float
    language: str
    score: float
    method: str = "voxlingua107_sliding_window"


def detect_acoustic_language_segments(
    audio_path: str | Path,
    window_seconds: float = 3.0,
    hop_seconds: float = 1.5,
    min_window_seconds: float = 1.5,
) -> list[AcousticLanguageSegment]:
    """Detect language changes directly from overlapping audio windows.

    This is acoustic window-level LID, independent of ASR transcripts. The
    classifier is closed-set; short windows and unsupported languages remain
    a known limitation. Adjacent equal labels are coalesced.
    """
    path = Path(audio_path)
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if window_seconds < min_window_seconds or hop_seconds <= 0:
        raise ValueError("Invalid acoustic window or hop duration.")

    try:
        import numpy as np
        import soundfile as sf
        import torch
        import torchaudio
    except ImportError as exc:
        raise RuntimeError(
            'Acoustic segmentation requires pip install -e ".[low-resource]"'
        ) from exc

    audio, sample_rate = sf.read(path, dtype="float32")
    if audio.size == 0:
        raise ValueError("Audio file contains no samples.")
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    waveform = torch.from_numpy(np.ascontiguousarray(audio)).unsqueeze(0)
    if sample_rate != 16_000:
        waveform = torchaudio.functional.resample(
            waveform, orig_freq=sample_rate, new_freq=16_000
        )

    samples = waveform.squeeze(0)
    total_seconds = samples.numel() / 16_000
    if total_seconds < min_window_seconds:
        raise ValueError(
            f"Audio is too short; at least {min_window_seconds:.1f} seconds are required."
        )

    window_size = int(window_seconds * 16_000)
    hop_size = max(1, int(hop_seconds * 16_000))
    model = _load_model()
    predictions: list[AcousticLanguageSegment] = []

    for start_sample in range(0, samples.numel(), hop_size):
        chunk = samples[start_sample : start_sample + window_size]
        if chunk.numel() < int(min_window_seconds * 16_000):
            break
        chunk = chunk.unsqueeze(0)
        lengths = torch.ones(1, device=chunk.device)
        scores, _score, _index, labels = model.classify_batch(chunk, lengths)
        label = str(labels[0]).strip().lower().split(":", maxsplit=1)[0].strip()
        posterior = scores.softmax(dim=-1).max().item()
        start = start_sample / 16_000
        end = min(total_seconds, start + chunk.shape[-1] / 16_000)
        current = AcousticLanguageSegment(
            start=start,
            end=end,
            language=label or "und",
            score=max(0.0, min(float(posterior), 1.0)),
        )
        if predictions and predictions[-1].language == current.language:
            previous = predictions[-1]
            predictions[-1] = AcousticLanguageSegment(
                start=previous.start,
                end=current.end,
                language=current.language,
                score=min(previous.score, current.score),
            )
        else:
            predictions.append(current)
        if start_sample + window_size >= samples.numel():
            break

    return predictions
