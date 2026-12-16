# Multilingual dataset register

## Primary speech benchmark: Google FLEURS

- Dataset: [google/fleurs](https://huggingface.co/datasets/google/fleurs)
- Pinned revision: `70bb2e84b976b7e960aa89f1c648e09c59f894dd`
- Coverage: 102 languages.
- Content: parallel speech recordings based on 2,009 sentences per language.
- Licence: CC-BY-4.0; preserve attribution and dataset citation.
- Splits: use `validation` for model selection and `test` once for final reporting. The dataset card states train speakers differ from dev/test speakers.
- Preparation: `python evaluation/prepare_fleurs.py --languages fa_ir en_us am_et ha_ng --per-split 200`.
- Never put downloaded audio in Git. Keep the manifest, exact dataset revision, package versions and generated report.

FLEURS is a balanced multilingual benchmark, not a complete proxy for spontaneous conversation, regional accents or all low-resource varieties.

## Complementary speech data: Mozilla Common Voice

Mozilla Data Collective currently lists hundreds of language datasets. Scripted Speech 27.0 includes 295 languages and Spontaneous Speech 5.0 includes 80 languages. The language dataset terms are CC0-1.0 according to Mozilla documentation. Download is through Mozilla Data Collective; account access may be required. Do not scrape or redistribute data contrary to its terms.

Use Common Voice as an external robustness set after documenting each language release, split, locale and source. Scripted and spontaneous speech must be reported separately. Datasets are obtained through the official [Mozilla Data Collective portal](https://commonvoice.mozilla.org/datasets); the repository does not bypass its access controls.

For a downloaded language archive, create a speaker-disjoint manifest:

```bash
python evaluation/import_common_voice.py path/to/validated.tsv \\
  --clips-dir path/to/clips --language ab --release "cv-27.0-ab" \\
  --output data/common_voice/ab-manifest.csv
```

The importer hashes contributor IDs before writing the manifest and deterministically assigns speakers to train/validation/test. Do not attempt to identify contributors. Record the exact release and licence displayed by Mozilla Data Collective.

## Text language identification

Mozilla Common Voice Text Language Identification dataset (CC0-1.0) contains 19 million sentences from more than 300 languages. It is suitable for a separate text-only FastText evaluation, not for claiming speech-model accuracy.

## VoxLingua107

The VoxLingua107 model is evaluated as supplied. Its source corpus has known automatic-label noise and population/recording biases. Do not merge it into the held-out FLEURS test set or describe its training material as independent test data.

## Reproducibility requirements

Before publishing a result, pin dataset revisions and package/model revisions, retain the licence and attribution metadata, deduplicate audio by hash, check speaker overlap, and report language-level support. A model's best language choice must be selected on validation data, never on test results.
