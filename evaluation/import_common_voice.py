#!/usr/bin/env python3
"""Import a locally downloaded Common Voice language release into a manifest.

The script never attempts to access Mozilla Data Collective credentials.
It expects the user to download the dataset through the official portal.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
from pathlib import Path


def speaker_split(client_id: str, seed: str) -> str:
    digest = hashlib.sha256(f"{seed}:{client_id}".encode()).digest()
    bucket = int.from_bytes(digest[:4], "big") % 100
    if bucket < 80:
        return "train"
    if bucket < 90:
        return "validation"
    return "test"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata_tsv", type=Path, help="Common Voice validated.tsv")
    parser.add_argument("--clips-dir", type=Path, required=True)
    parser.add_argument("--language", required=True, help="ISO language code, e.g. ab or am")
    parser.add_argument("--release", required=True, help="Exact Common Voice release identifier")
    parser.add_argument("--license", default="CC0-1.0")
    parser.add_argument("--seed", default="stc-cv-speaker-split-v1")
    parser.add_argument("--output", type=Path, default=Path("data/common_voice/manifest.csv"))
    args = parser.parse_args()
    if args.license != "CC0-1.0":
        parser.error(
            "This importer currently expects the Common Voice language dataset CC0-1.0 release."
        )
    if not args.metadata_tsv.is_file() or not args.clips_dir.is_dir():
        parser.error("Provide an existing metadata TSV and clips directory.")

    rows = []
    with args.metadata_tsv.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        required = {"client_id", "path", "sentence"}
        if not required.issubset(reader.fieldnames or []):
            parser.error("TSV must contain client_id, path and sentence columns.")
        for row in reader:
            clip = args.clips_dir / row["path"]
            if not clip.is_file() or not row["client_id"] or not row["sentence"].strip():
                continue
            speaker_hash = hashlib.sha256(
                f"{args.seed}:{row['client_id']}".encode()
            ).hexdigest()[:16]
            sample_id = hashlib.sha256(
                f"{args.release}:{args.language}:{row['path']}".encode()
            ).hexdigest()[:20]
            rows.append({
                "sample_id": sample_id,
                "audio_path": str(clip.resolve()),
                "gold": args.language,
                "reference_text": row["sentence"].strip(),
                "split": speaker_split(row["client_id"], args.seed),
                "speaker_id": speaker_hash,
                "dataset": "Mozilla Common Voice",
                "dataset_config": args.language,
                "dataset_version": args.release,
                "license": args.license,
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "sample_id", "audio_path", "gold", "reference_text", "split", "speaker_id",
        "dataset", "dataset_config", "dataset_version", "license",
    ]
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Imported {len(rows)} clips using speaker-disjoint deterministic splits.")
    print("Speaker IDs are one-way hashes; do not attempt to identify contributors.")


if __name__ == "__main__":
    main()
