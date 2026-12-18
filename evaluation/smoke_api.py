#!/usr/bin/env python3
"""Exercise the REST audio endpoint with a real labelled benchmark recording."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from fastapi.testclient import TestClient

from language_detector.api import app


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/api-audio-smoke.json"))
    args = parser.parse_args()
    with args.manifest.open(encoding="utf-8-sig", newline="") as stream:
        row = next(csv.DictReader(stream))
    audio_path = Path(row["audio_path"])
    if not audio_path.is_absolute():
        audio_path = Path.cwd() / audio_path

    client = TestClient(app)
    with audio_path.open("rb") as audio_file:
        response = client.post(
            "/detect/audio",
            files={"file": (audio_path.name, audio_file, "audio/wav")},
            data={
                "engine": "whisper",
                "segment_analysis": "false",
                "acoustic_analysis": "true",
            },
        )
    response.raise_for_status()
    payload = response.json()
    if not payload.get("language") or not payload.get("acoustic_segments"):
        raise RuntimeError("Audio API response is missing language or acoustic segment results.")

    report = {
        "status_code": response.status_code,
        "sample_id": row["sample_id"],
        "expected_language": row["gold"],
        "whisper_language": payload["language"],
        "acoustic_segment_count": len(payload["acoustic_segments"]),
        "acoustic_method": payload.get("acoustic_method"),
        "test": "real audio multipart REST endpoint with acoustic analysis",
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
