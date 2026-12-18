#!/usr/bin/env python3
"""Run real model inference on a FLEURS-style labelled manifest."""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import time
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import psutil

from language_detector.audio import detect_audio_language
from language_detector.text import detect_text_languages
from language_detector.voxlingua import detect_audio_language_voxlingua


def audio_path_for(row: dict[str, str]) -> Path:
    path = Path(row["audio_path"])
    return path if path.is_absolute() else Path.cwd() / path


def warm_up(rows: list[dict[str, str]], whisper_size: str, skip_voxlingua: bool) -> dict:
    if not rows:
        return {}
    first = rows[0]
    audio = audio_path_for(first)
    timings = {}
    whisper_result = None
    started = time.perf_counter()
    try:
        whisper_result = detect_audio_language(audio, whisper_size)
        timings["whisper_seconds"] = time.perf_counter() - started
    except Exception as exc:  # noqa: BLE001
        timings["whisper_error"] = f"{type(exc).__name__}: {exc}"
    if first.get("reference_text"):
        started = time.perf_counter()
        try:
            detect_text_languages(first["reference_text"], top_k=1)
            timings["fasttext_reference_seconds"] = time.perf_counter() - started
        except Exception as exc:  # noqa: BLE001
            timings["fasttext_reference_error"] = f"{type(exc).__name__}: {exc}"
    if whisper_result and whisper_result.transcription.strip():
        started = time.perf_counter()
        try:
            detect_text_languages(whisper_result.transcription, top_k=1)
            timings["fasttext_cascade_seconds"] = time.perf_counter() - started
        except Exception as exc:  # noqa: BLE001
            timings["fasttext_cascade_error"] = f"{type(exc).__name__}: {exc}"
    if not skip_voxlingua:
        started = time.perf_counter()
        try:
            detect_audio_language_voxlingua(audio)
            timings["voxlingua107_seconds"] = time.perf_counter() - started
        except Exception as exc:  # noqa: BLE001
            timings["voxlingua107_error"] = f"{type(exc).__name__}: {exc}"
    return timings


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/predictions.csv"))
    parser.add_argument("--limit", type=int, help="Optional smoke-test cap")
    parser.add_argument("--whisper-size", default="small")
    parser.add_argument("--skip-voxlingua", action="store_true")
    args = parser.parse_args()

    with args.manifest.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if args.limit:
        rows = rows[: args.limit]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "sample_id", "gold", "split", "speaker_id", "model",
        "predicted", "score", "latency_seconds", "error",
    ]
    warmup_timings = warm_up(rows, args.whisper_size, args.skip_voxlingua)
    output_rows: list[dict[str, str | float]] = []
    for index, row in enumerate(rows, start=1):
        audio = audio_path_for(row)
        jobs: list[tuple[str, str, float | str, float, str]] = []
        whisper_started = time.perf_counter()
        whisper_error = ""
        whisper_result = None
        try:
            whisper_result = detect_audio_language(audio, args.whisper_size)
        except Exception as exc:  # noqa: BLE001
            whisper_error = f"{type(exc).__name__}: {exc}"
        whisper_latency = time.perf_counter() - whisper_started
        jobs.append((
            "whisper",
            whisper_result.language if whisper_result else "",
            whisper_result.probability if whisper_result else "",
            whisper_latency,
            whisper_error,
        ))

        if row.get("reference_text"):
            started = time.perf_counter()
            try:
                prediction = detect_text_languages(row["reference_text"], top_k=1)[0]
                error = ""
                score = prediction.probability
                language = prediction.language
            except Exception as exc:  # noqa: BLE001
                language, score, error = "", "", f"{type(exc).__name__}: {exc}"
            jobs.append((
                "fasttext_reference_transcript",
                language,
                score,
                time.perf_counter() - started,
                error,
            ))

        if whisper_result and whisper_result.transcription.strip():
            started = time.perf_counter()
            try:
                prediction = detect_text_languages(
                    whisper_result.transcription, top_k=1
                )[0]
                language, score, error = prediction.language, prediction.probability, ""
            except Exception as exc:  # noqa: BLE001
                language, score, error = "", "", f"{type(exc).__name__}: {exc}"
            jobs.append((
                "fasttext_on_whisper_transcript",
                language,
                score,
                time.perf_counter() - started,
                error,
            ))

        if not args.skip_voxlingua:
            started = time.perf_counter()
            try:
                prediction = detect_audio_language_voxlingua(audio)
                language, score, error = prediction.language, prediction.score, ""
            except Exception as exc:  # noqa: BLE001
                language, score, error = "", "", f"{type(exc).__name__}: {exc}"
            jobs.append((
                "voxlingua107",
                language,
                score,
                time.perf_counter() - started,
                error,
            ))

        for model_name, prediction, score, latency, error in jobs:
            output_rows.append({
                "sample_id": row["sample_id"],
                "gold": row["gold"],
                "split": row["split"],
                "speaker_id": row.get("speaker_id", ""),
                "model": model_name,
                "predicted": prediction,
                "score": score,
                "latency_seconds": round(latency, 6),
                "error": error,
            })
        if index % 10 == 0:
            print(f"Processed {index}/{len(rows)} manifest samples")

    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    package_versions = {}
    for package in (
        "faster-whisper", "fasttext-wheel", "speechbrain", "torch", "torchaudio", "psutil"
    ):
        try:
            package_versions[package] = version(package)
        except PackageNotFoundError:
            package_versions[package] = None
    try:
        import torch

        cuda_available = torch.cuda.is_available()
        gpu_name = torch.cuda.get_device_name(0) if cuda_available else None
    except ImportError:
        cuda_available, gpu_name = False, None
    metadata = {
        "python": platform.python_version(),
        "processor": platform.processor(),
        "cpu_count": os.cpu_count(),
        "cuda_available": cuda_available,
        "gpu_name": gpu_name,
        "rss_bytes_after_run": psutil.Process().memory_info().rss,
        "package_versions": package_versions,
        "platform": platform.platform(),
        "whisper_size": args.whisper_size,
        "manifest": str(args.manifest),
        "samples": len(rows),
        "predictions": len(output_rows),
        "errors": sum(bool(item["error"]) for item in output_rows),
        "warmup_timings_seconds": warmup_timings,
        "latency_note": "Per-sample latency is measured after one model warm-up pass.",
        "fasttext_reference_note": (
            "Reference transcript is a text-only diagnostic, not an audio model."
        ),
    }
    args.output.with_suffix(".metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
