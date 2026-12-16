#!/usr/bin/env python3
"""Download a reproducible, bounded FLEURS evaluation subset.

FLEURS is CC-BY-4.0. Audio stays outside Git; only a manifest and local files
are written. Validation and test splits remain separate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
from pathlib import Path

import soundfile as sf
from datasets import get_dataset_config_names, load_dataset


def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", value)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/fleurs"))
    parser.add_argument("--languages", nargs="*", help="FLEURS config names; default: all")
    parser.add_argument("--per-split", type=int, default=200)
    parser.add_argument("--splits", nargs="+", default=["validation", "test"])
    parser.add_argument(
        "--revision",
        default="36545a982ce95588f2fedbbaa28ea9a6a76e417d",
        help="Pinned Hugging Face dataset revision.",
    )
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    if args.per_split < 1:
        parser.error("--per-split must be positive")

    configs = get_dataset_config_names("google/fleurs", revision=args.revision)
    selected = args.languages or configs
    unknown = sorted(set(selected) - set(configs))
    if unknown:
        parser.error(f"Unknown FLEURS configs: {', '.join(unknown)}")

    args.output.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output / "manifest.csv"
    fields = [
        "sample_id", "audio_path", "gold", "reference_text", "split",
        "speaker_id", "dataset", "dataset_config", "dataset_version",
        "license", "duration_seconds", "sample_rate",
    ]
    rows: list[dict[str, str | int | float]] = []
    for config in selected:
        language = config.split("_", maxsplit=1)[0].lower()
        for split in args.splits:
            dataset = load_dataset(
                "google/fleurs", config, split=split, revision=args.revision
            )
            # Deterministic bounded selection; upstream validation/test speakers
            # are separate from train speakers.
            if len(dataset) > args.per_split:
                dataset = dataset.shuffle(seed=args.seed).select(range(args.per_split))
            for index, item in enumerate(dataset):
                audio = item["audio"]
                array = audio["array"]
                rate = int(audio["sampling_rate"])
                speaker = str(item.get("speaker_id", "unknown"))
                text = str(item.get("transcription", "")).strip()
                digest = hashlib.sha256(
                    f"{config}:{split}:{index}:{speaker}:{text}".encode("utf-8")
                ).hexdigest()[:16]
                relative = Path(safe_name(config)) / split / f"{digest}.wav"
                destination = args.output / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                sf.write(destination, array, rate)
                rows.append({
                    "sample_id": digest,
                    "audio_path": str(destination.as_posix()),
                    "gold": language,
                    "reference_text": text,
                    "split": split,
                    "speaker_id": speaker,
                    "dataset": "google/fleurs",
                    "dataset_config": config,
                    "dataset_version": args.revision,
                    "license": "CC-BY-4.0",
                    "duration_seconds": round(len(array) / rate, 4),
                    "sample_rate": rate,
                })

    with manifest_path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} samples across {len(selected)} language configs.")
    print(f"Manifest: {manifest_path}")
    print("Record the exact Hugging Face dataset revision before publishing results.")


if __name__ == "__main__":
    main()
