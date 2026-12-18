#!/usr/bin/env python3
"""Split-aware model comparison with bootstrap intervals and exact paired tests."""
from __future__ import annotations

import argparse
import csv
import json
import random
from collections import Counter, defaultdict
from itertools import combinations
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


def exact_mcnemar(rows_a: list[dict[str, str]], rows_b: list[dict[str, str]]) -> dict:
    by_id_a = {r["sample_id"]: r for r in rows_a if r.get("predicted") and not r.get("error")}
    by_id_b = {r["sample_id"]: r for r in rows_b if r.get("predicted") and not r.get("error")}
    shared = sorted(set(by_id_a) & set(by_id_b))
    a_better = sum(
        by_id_a[key]["predicted"] == by_id_a[key]["gold"]
        and by_id_b[key]["predicted"] != by_id_b[key]["gold"]
        for key in shared
    )
    b_better = sum(
        by_id_b[key]["predicted"] == by_id_b[key]["gold"]
        and by_id_a[key]["predicted"] != by_id_a[key]["gold"]
        for key in shared
    )
    discordant = a_better + b_better
    if discordant == 0:
        p_value = 1.0
    else:
        tail = sum(
            __import__("math").comb(discordant, k)
            for k in range(min(a_better, b_better) + 1)
        ) / (2 ** discordant)
        p_value = min(1.0, 2 * tail)
    return {
        "paired_samples": len(shared),
        "model_a_only_correct": a_better,
        "model_b_only_correct": b_better,
        "exact_mcnemar_p": p_value,
    }


def holm_adjust(comparisons: list[dict]) -> None:
    ordered = sorted(range(len(comparisons)), key=lambda i: comparisons[i]["exact_mcnemar_p"])
    total = len(ordered)
    running = 0.0
    for rank, index in enumerate(ordered):
        adjusted = min(1.0, (total - rank) * comparisons[index]["exact_mcnemar_p"])
        running = max(running, adjusted)
        comparisons[index]["holm_adjusted_p"] = running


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

    report: dict = {"by_split_and_model": {}, "paired_tests": {}, "selected_by_dev_macro_f1": {}}
    for (split, model), group in sorted(groups.items()):
        report["by_split_and_model"].setdefault(split, {})[model] = metrics(group)

    comparable_audio_models = {
        "whisper",
        "voxlingua107",
        "fasttext_on_whisper_transcript",
    }
    for split in sorted({key[0] for key in groups}):
        models = sorted(
            model for current_split, model in groups
            if current_split == split and model in comparable_audio_models
        )
        comparisons = []
        for model_a, model_b in combinations(models, 2):
            comparison = exact_mcnemar(groups[(split, model_a)], groups[(split, model_b)])
            comparison.update({"model_a": model_a, "model_b": model_b})
            comparisons.append(comparison)
        holm_adjust(comparisons)
        report["paired_tests"][split] = comparisons

    dev = {
        name: result
        for name, result in report["by_split_and_model"].get("validation", {}).items()
        if name in comparable_audio_models
    }
    if dev:
        global_best = max(
            dev,
            key=lambda name: dev[name]["macro_f1"] if dev[name]["macro_f1"] is not None else -1,
        )
        report["selected_by_dev_macro_f1"] = {
            "global_model": global_best,
            "note": (
                "Audio-task model selection uses validation only. "
                "FastText on reference transcripts is a text-only diagnostic and is excluded. "
                "Test is a final untouched estimate."
            ),
        }
        language_best = {}
        languages = sorted({r["gold"] for r in groups[("validation", global_best)]})
        for language in languages:
            candidates = []
            for model in dev:
                language_rows = [
                    r for r in groups[("validation", model)] if r["gold"] == language
                ]
                if language_rows:
                    candidates.append((model, metrics(language_rows)["macro_f1"]))
            language_best[language] = max(
                candidates, key=lambda pair: pair[1] if pair[1] is not None else -1
            )[0]
        report["selected_by_dev_macro_f1"]["per_language"] = language_best

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
