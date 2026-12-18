#!/usr/bin/env python3
"""Create controlled concatenated multilingual speech with exact time labels.

This is a boundary-detection stress test, not a natural conversational
code-switch corpus: utterances are concatenated with silence between speakers.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import random
from collections import defaultdict
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly


def load_audio(path: Path) -> tuple[np.ndarray, int]:
    audio, rate = sf.read(path, dtype="float32")
    if audio.ndim == 2:
        audio = audio.mean(axis=1)
    if rate != 16_000:
        from math import gcd

        divisor = gcd(rate, 16_000)
        audio = resample_poly(audio, 16_000 // divisor, rate // divisor)
        rate = 16_000
    return audio, rate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, default=Path("data/mixed"))
    parser.add_argument("--languages", nargs="+", required=True)
    parser.add_argument("--sequences", type=int, default=40)
    parser.add_argument("--utterances", type=int, default=4)
    parser.add_argument("--min-utterance-seconds", type=float, default=1.5)
    parser.add_argument("--max-utterance-seconds", type=float, default=8.0)
    parser.add_argument("--seed", type=int, default=41)
    args = parser.parse_args()
    if args.min_utterance_seconds < 1.5:
        parser.error("--min-utterance-seconds must be at least 1.5 for VoxLingua107.")
    rng = random.Random(args.seed)
    with args.manifest.open(encoding="utf-8-sig", newline="") as stream:
        manifest = list(csv.DictReader(stream))

    pool: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in manifest:
        if row["split"] != "test" or row["gold"] not in args.languages:
            continue
        if float(row.get("duration_seconds") or 0) >= args.min_utterance_seconds:
            pool[row["gold"]].append(row)
    missing = [lang for lang in args.languages if not pool[lang]]
    if missing:
        parser.error(
            f"No test utterances at least {args.min_utterance_seconds:.1f}s long for: "
            f"{', '.join(missing)}"
        )

    args.output.mkdir(parents=True, exist_ok=True)
    audio_rows, segment_rows = [], []
    silence = np.zeros(int(0.35 * 16_000), dtype=np.float32)
    for sequence in range(args.sequences):
        chosen: list[dict[str, str]] = []
        previous = None
        for _ in range(args.utterances):
            choices = [lang for lang in args.languages if lang != previous]
            language = rng.choice(choices)
            chosen.append(rng.choice(pool[language]))
            previous = language

        chunks, timeline = [], []
        cursor = 0.0
        for position, row in enumerate(chosen):
            source = Path(row["audio_path"])
            if not source.is_absolute():
                source = Path.cwd() / source
            audio, rate = load_audio(source)
            if rate != 16_000 or len(audio) < int(args.min_utterance_seconds * 16_000):
                raise RuntimeError(f"Manifest duration mismatch for {row['sample_id']}")
            audio = audio[: int(args.max_utterance_seconds * 16_000)]
            start = cursor
            chunks.append(audio)
            cursor += len(audio) / 16_000
            timeline.append({
                "recording_id": f"mix-{sequence:05d}",
                "start": round(start, 4),
                "end": round(cursor, 4),
                "gold": row["gold"],
                "source_sample_id": row["sample_id"],
                "source_speaker_id": row.get("speaker_id", ""),
            })
            if position < len(chosen) - 1:
                chunks.append(silence)
                cursor += len(silence) / 16_000

        recording_id = f"mix-{sequence:05d}"
        digest = hashlib.sha256(recording_id.encode()).hexdigest()[:12]
        destination = args.output / f"{digest}.wav"
        sf.write(destination, np.concatenate(chunks), 16_000)
        audio_rows.append({
            "sample_id": recording_id,
            "audio_path": str(destination.as_posix()),
            "split": "test",
            "duration_seconds": round(cursor, 4),
        })
        segment_rows.extend(timeline)

    with (args.output / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream, fieldnames=["sample_id", "audio_path", "split", "duration_seconds"]
        )
        writer.writeheader()
        writer.writerows(audio_rows)
    with (args.output / "segments.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "recording_id", "start", "end", "gold",
                "source_sample_id", "source_speaker_id",
            ],
        )
        writer.writeheader()
        writer.writerows(segment_rows)
    print(f"Created {len(audio_rows)} controlled mixed-language recordings.")


if __name__ == "__main__":
    main()
