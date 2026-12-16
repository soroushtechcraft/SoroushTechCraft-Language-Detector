# Reproducible evaluation protocol

This folder contains tooling, not a pre-computed accuracy claim.

## Dataset contract

Prepare a UTF-8 CSV with these columns:

- `sample_id`: stable sample identifier (recommended)
- `gold`: verified ISO 639-1/639-3 language code
- `predicted`: model output language code

For audio experiments, keep audio files outside Git unless their licence explicitly permits redistribution. Maintain a separate manifest containing the file path, source dataset, dataset version, licence, split, duration, sampling rate, and annotation procedure.

## Experimental controls

1. Record model name, model size, package versions, hardware, device, and inference settings.
2. Split by speaker/source before tuning; do not allow the same speaker or source recording across train/validation/test.
3. Keep a held-out test split untouched until model selection is complete.
4. Report sample count and per-language support alongside accuracy and macro-F1.
5. Include per-language recall and a confusion matrix. Report confidence intervals when the sample size permits.
6. Measure latency and peak memory on documented hardware.
7. Do not compare scores across datasets with incompatible label inventories or annotation policies.

## Run

```bash
python evaluation/benchmark.py path/to/predictions.csv --output report.json
```

The benchmark script only evaluates supplied labelled predictions. It does not create data or infer ground truth.


## Execute a real FLEURS model comparison

Install the evaluation extra and model engines:

```bash
pip install -e ".[app,low-resource,evaluation,dev]"
python evaluation/prepare_fleurs.py --languages fa_ir en_us am_et ha_ng --per-split 200
python evaluation/run_models.py data/fleurs/manifest.csv --whisper-size small
python evaluation/compare_models.py reports/predictions.csv --output reports/comparison.json
```

The dataset preparation script pins a Hugging Face revision by default and stores audio locally, not in Git. It uses validation for model selection and test for final estimates. The FastText reference-transcript score is text-only; the FastText-on-Whisper-transcript score measures a cascade. These are deliberately reported as different tasks.

GitHub Actions also provides a manual benchmark workflow with configurable FLEURS language configs, sample cap and Whisper size. The workflow uploads manifests, predictions, hardware metadata and comparison results as an artifact.
