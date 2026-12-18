#!/usr/bin/env python3
"""Download a reproducible, bounded FLEURS evaluation subset without dataset scripts.

FLEURS is CC-BY-4.0. Audio stays outside Git; only a manifest and local files
are written. Validation and test splits remain separate.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
from pathlib import Path


def safe_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", value)


def config_from_parquet_path(path: str) -> str | None:
    parts = path.split("/")
    if len(parts) == 3 and parts[0] == "parquet-data":
        return parts[1]
    if len(parts) == 2:
        return parts[0]
    return None


def available_configs(repo_files: list[str]) -> list[str]:
    return sorted({
        config
        for path in repo_files
        if path.endswith(".parquet")
        and (config := config_from_parquet_path(path)) is not None
        and config != "all"
    })


def split_parquet_files(repo_files: list[str], config: str, split: str) -> list[str]:
    prefixes = (f"parquet-data/{config}/{split}-", f"{config}/{split}-")
    return sorted(
        path for path in repo_files
        if path.startswith(prefixes) and path.endswith(".parquet")
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("data/fleurs"))
    parser.add_argument("--languages", nargs="*", help="FLEURS config names; default: all")
    parser.add_argument("--per-split", type=int, default=200)
    parser.add_argument("--splits", nargs="+", default=["validation", "test"])
    parser.add_argument(
        "--revision",
        default="70bb2e84b976b7e960aa89f1c648e09c59f894dd",
        help="Pinned Hugging Face dataset revision.",
    )
    parser.add_argument("--seed", type=int, default=17)
    args = parser.parse_args()
    if args.per_split < 1:
        parser.error("--per-split must be positive")

    import soundfile as sf
    from datasets import Audio, load_dataset
    from huggingface_hub import hf_hub_download, list_repo_files

    repo_files = list_repo_files(
        "google/fleurs", repo_type="dataset", revision=args.revision
    )
    configs = available_configs(repo_files)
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
            parquet_files = split_parquet_files(repo_files, config, split)
            if not parquet_files:
                raise RuntimeError(f"No {split} Parquet files found for FLEURS config {config}.")
            local_files = [
                hf_hub_download(
                    repo_id="google/fleurs",
                    filename=filename,
                    repo_type="dataset",
                    revision=args.revision,
                )
                for filename in parquet_files
            ]
            dataset = load_dataset(
                "parquet",
                data_files={split: local_files},
                split=split,
                streaming=True,
            ).cast_column("audio", Audio(decode=False))
            dataset = dataset.shuffle(seed=args.seed, buffer_size=1000)
            for index, item in enumerate(dataset.take(args.per_split)):
                audio = item["audio"]
                source = (
                    io.BytesIO(audio["bytes"])
                    if audio.get("bytes") is not None
                    else audio["path"]
                )
                array, rate = sf.read(source, dtype="float32")
                if array.ndim == 2:
                    array = array.mean(axis=1)
                speaker = str(item.get("speaker_id", "unknown"))
                text = str(item.get("transcription", "")).strip()
                digest = hashlib.sha256(
                    f"{config}:{split}:{index}:{speaker}:{text}".encode()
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
