#!/usr/bin/env python3
"""Compute split-aware metrics, bootstrap intervals and dev-only model choice."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path


def metrics(rows: list[dict[str, str]], seed: int = 19, bootstrap: int = 1000) -> dict:
    valid = [r for r in rows if r.get("predicted") and not r.get("error")]
    if not valid:
        return {"samples": 0, "accuracy": None, "macro_f1": None}
    labels = sorted({r["gold"] for r in valid} | {r["predicted"] for r in valid})
    support = Counter(r["gold"] for r in valid)
    tp = Counter(r["gold"] for r in valid if r["gold"] == r["predicted"])
    predicted = Counter(r["predicted"] for r in valid)
    recalls = {lang: tp[lang] / count for lang, count in support.items()}
    f1s = []
    for lang in labels:
        precision = tp[lang] / predicted[lang] if predicted[lang] else 0.0
        recall = recalls.get(lang, 0.0)
        f1s.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    accuracy = sum(r["gold"] == r["predicted"] for r in valid) / len(valid)
    rng = random.Random(seed)
    boot = []
    for _ in range(bootstrap):
        sample = [valid[rng.randrange(len(valid))] for _ in valid]
        boot.append(sum(r["gold"] == r["predicted"] for r in sample) / len(sample))
    boot.sort()
    return {
        "samples": len(valid),
        "errors": len(rows) - len(valid),
        "accuracy": accuracy,
        "accuracy_95pct_bootstrap_ci": [
            boot[int(0.025 * (bootstrap - 1))],
            boot[int(0.975 * (bootstrap - 1))],
        ],
        "macro_f1": sum(f1s) / len(f1s),
        "per_language_recall": recalls,
        "support": dict(support),
        "mean_latency_seconds": sum(float(r["latency_seconds"]) for r in valid) / len(valid),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("predictions", type=Path)
    parser.add_argument("--output", type=Path, default=Path("reports/comparison.json"))
    args = parser.parse_args()
    with args.predictions.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    groups: dict[tuple[str, str], list[dict[str, str]]] = defaultdict(list)
    for row in rows:
        groups[(row["split"], row["model"])].append(row)

    report: dict = {"by_split_and_model": {}, "selected_by_dev_macro_f1": {}}
    for (split, model), group in sorted(groups.items()):
        report["by_split_and_model"].setdefault(split, {})[model] = metrics(group)
    dev = report["by_split_and_model"].get("validation", {})
    if dev:
        best = max(
            dev,
            key=lambda name: dev[name]["macro_f1"] if dev[name]["macro_f1"] is not None else -1,
        )
        report["selected_by_dev_macro_f1"] = {
            "global_model": best,
            "note": "Selection uses validation only; test results must remain untouched.",
        }
        language_models: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(lambda: defaultdict(list))
        for row in groups.get(("validation", best), []):
            language_models[row["gold"]][best].append(row)
        report["per_language_dev_choice"] = {
            language: max(
                (
                    (model, metrics(model_rows)["macro_f1"])
                    for model, model_rows in [
                        (candidate, [r for r in groups[("validation", candidate)] if r["gold"] == language])
                        for candidate in dev
                    ]
                    if model_rows
                ),
                key=lambda pair: pair[1] if pair[1] is not None else -1,
            )[0]
            for language in sorted({r["gold"] for r in groups[("validation", best)]})
        }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
