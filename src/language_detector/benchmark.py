#!/usr/bin/env python3
"""Evaluate language predictions from a labelled CSV file.

CSV columns: gold,predicted
The script reports accuracy, macro-F1, per-language recall, and confusion pairs.
It does not download data or fabricate benchmark samples.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


def calculate(rows: list[tuple[str, str]]) -> dict:
    if not rows:
        raise ValueError("No labelled rows were supplied.")
    labels = sorted({gold for gold, _ in rows} | {pred for _, pred in rows})
    support = Counter(gold for gold, _ in rows)
    true_positive = Counter(gold for gold, pred in rows if gold == pred)
    predicted_count = Counter(pred for _, pred in rows)
    recalls = {
        label: true_positive[label] / support[label]
        for label in labels if support[label]
    }
    f1_values = []
    for label in labels:
        precision = true_positive[label] / predicted_count[label] if predicted_count[label] else 0.0
        recall = recalls.get(label, 0.0)
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        f1_values.append(f1)
    confusion = Counter((gold, pred) for gold, pred in rows if gold != pred)
    return {
        "samples": len(rows),
        "accuracy": sum(gold == pred for gold, pred in rows) / len(rows),
        "macro_f1": sum(f1_values) / len(f1_values),
        "per_language_recall": recalls,
        "support": dict(support),
        "confusion_pairs": [
            {"gold": gold, "predicted": pred, "count": count}
            for (gold, pred), count in confusion.most_common()
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    with args.csv_file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"gold", "predicted"}.issubset(reader.fieldnames or []):
            parser.error("CSV must contain gold and predicted columns.")
        rows = [
            (row["gold"].strip(), row["predicted"].strip())
            for row in reader if row["gold"].strip() and row["predicted"].strip()
        ]
    report = calculate(rows)
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
