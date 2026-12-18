#!/usr/bin/env python3
"""Evaluate raw-audio window LID against time-aligned mixed-audio annotations."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

from language_detector.acoustic_segments import detect_acoustic_language_segments


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("annotations", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/acoustic-mixed.json"))
    parser.add_argument("--frame-seconds", type=float, default=0.5)
    parser.add_argument("--boundary-tolerance", type=float, default=1.5)
    parser.add_argument("--window-seconds", type=float, default=3.0)
    parser.add_argument("--hop-seconds", type=float, default=1.5)
    parser.add_argument("--min-window-seconds", type=float, default=1.5)
    args = parser.parse_args()

    with args.manifest.open(encoding="utf-8-sig", newline="") as stream:
        recordings = list(csv.DictReader(stream))
    gold: dict[str, list[dict[str, str]]] = defaultdict(list)
    with args.annotations.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            gold[row["recording_id"]].append(row)

    confusion: Counter[tuple[str, str]] = Counter()
    gold_boundaries, predicted_boundaries = [], []
    evaluated_frames = 0
    for recording in recordings:
        path = Path(recording["audio_path"])
        if not path.is_absolute():
            path = Path.cwd() / path
        predicted = detect_acoustic_language_segments(
            path,
            window_seconds=args.window_seconds,
            hop_seconds=args.hop_seconds,
            min_window_seconds=args.min_window_seconds,
        )
        truth = sorted(gold[recording["sample_id"]], key=lambda item: float(item["start"]))
        duration = float(recording["duration_seconds"])
        cursor = args.frame_seconds / 2
        while cursor < duration:
            true_segment = next(
                (
                    item for item in truth
                    if float(item["start"]) <= cursor < float(item["end"])
                ),
                None,
            )
            if true_segment:
                predicted_segment = next(
                    (
                        item for item in predicted
                        if item.start <= cursor < item.end
                    ),
                    None,
                )
                pred_label = predicted_segment.language if predicted_segment else "und"
                confusion[(true_segment["gold"], pred_label)] += 1
                evaluated_frames += 1
            cursor += args.frame_seconds
        gold_boundaries.extend(
            float(item["start"]) for item in truth[1:]
        )
        predicted_boundaries.extend(
            item.start for item in predicted[1:]
        )

    labels = sorted({gold_label for gold_label, _ in confusion})
    recalls = {}
    f1s = []
    total = sum(confusion.values())
    correct = sum(count for (actual, predicted), count in confusion.items() if actual == predicted)
    for label in labels:
        support = sum(count for (actual, _), count in confusion.items() if actual == label)
        tp = confusion[(label, label)]
        predicted_count = sum(
            count
            for (_, predicted), count in confusion.items()
            if predicted == label
        )
        recall = tp / support if support else 0.0
        precision = tp / predicted_count if predicted_count else 0.0
        recalls[label] = recall
        f1s.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)

    matched_predictions = set()
    matched_gold = 0
    for boundary in gold_boundaries:
        candidates = [
            (abs(candidate - boundary), index)
            for index, candidate in enumerate(predicted_boundaries)
            if index not in matched_predictions
            and abs(candidate - boundary) <= args.boundary_tolerance
        ]
        if candidates:
            _distance, index = min(candidates)
            matched_predictions.add(index)
            matched_gold += 1
    boundary_precision = matched_gold / len(predicted_boundaries) if predicted_boundaries else 0.0
    boundary_recall = matched_gold / len(gold_boundaries) if gold_boundaries else 0.0
    report = {
        "recordings": len(recordings),
        "evaluated_speech_frames": evaluated_frames,
        "frame_accuracy": correct / total if total else None,
        "macro_f1": sum(f1s) / len(f1s) if f1s else None,
        "per_language_recall": recalls,
        "confusion": [
            {"gold": actual, "predicted": prediction, "count": count}
            for (actual, prediction), count in sorted(confusion.items())
        ],
        "boundary_tolerance_seconds": args.boundary_tolerance,
        "gold_transitions": len(gold_boundaries),
        "predicted_transitions": len(predicted_boundaries),
        "boundary_precision": boundary_precision,
        "boundary_recall": boundary_recall,
        "boundary_f1": (
            2 * boundary_precision * boundary_recall / (boundary_precision + boundary_recall)
            if boundary_precision + boundary_recall else 0.0
        ),
        "limitation": (
            "Controlled concatenation of monolingual utterances with silence; "
            "not a natural within-sentence code-switch benchmark."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
