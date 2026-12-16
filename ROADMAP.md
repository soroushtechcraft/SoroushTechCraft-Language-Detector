# SoroushTechCraft-Language-Detector — Roadmap

> **Release line:** 0.3.0 development  
> **Priority:** speech-first language identification, multilingual segment analysis, measurable coverage, developer interfaces and desktop use.

A checked implementation item means code and automated tests exist. It does **not** mean language-level accuracy has been scientifically validated.

## Implemented foundation

- [x] Whisper speech-language detection from local audio.
- [x] Browser microphone and file upload through Streamlit.
- [x] FastText text language identification with top candidates.
- [x] Cached model loading and configurable Whisper model size/device.
- [x] Python package metadata and optional dependency groups.
- [x] English, Persian and Russian README; MIT source-code licence with brand clarification.
- [x] CI on Python 3.10, 3.11 and 3.12.

## Milestone C — Mixed-language / changing-language analysis

- [x] Add timestamped transcript-segment output.
- [x] Estimate a language for each sufficiently long transcript segment using FastText.
- [x] Mark short or unclassifiable segments as `und`.
- [x] Add unit tests for segment sequencing and short-segment handling.
- [ ] Validate segment estimates against manually annotated multilingual recordings.
- [ ] Evaluate acoustic segmentation and dedicated speech-language identification models.

**Method limitation:** this first implementation transcribes with Whisper and runs FastText on each transcript segment. It is a transcript-based heuristic, not acoustic language identification, word-level tagging, or speaker diarization. Short segments may remain undetermined.

## Milestone D — Broader and low-resource language coverage

- [x] Add machine-readable model coverage metadata.
- [x] Add optional SpeechBrain VoxLingua107 ECAPA-TDNN speech model (107 documented language classes) as an independent utterance-level engine.
- [x] Document that FastText's 176 labels and Whisper's speech coverage are different inventories.
- [x] Add a reproducible procedure for selecting and evaluating low-resource language datasets.
- [ ] Add a verified per-language inventory from authoritative model artefacts.
- [ ] Select licensed, representative datasets for target low-resource languages.
- [ ] Benchmark candidate models on speaker-disjoint held-out test sets.
- [ ] Add fallback routing only where evaluation demonstrates a measurable benefit.
- [ ] Publish per-language precision, recall, macro-F1 and support.

No claim of complete world-language coverage is made. Language support must be verified per model, language variety and task.

## Milestone E — REST API

- [x] Add FastAPI application with `/health`, `/coverage`, `/detect/text` and `/detect/audio`.
- [x] Add multipart audio validation and configurable upload-size limit.
- [x] Add optional segment analysis to the audio endpoint.
- [x] Document OpenAPI/Swagger usage and safe local deployment.
- [x] Add API dependency group and CI import/schema smoke test.
- [ ] Add authentication, rate limiting, request quotas and production deployment profile before public hosting.
- [ ] Add integration tests using real model artefacts in an opt-in workflow.

## Milestone F — Desktop

- [x] Add a native PySide6 desktop client for text and audio file detection.
- [x] Add a desktop dependency group and local run instructions.
- [ ] Test GUI workflows on Windows, macOS and Linux.
- [ ] Add progress/cancellation and background inference workers.
- [ ] Build and sign reproducible Windows installers; evaluate macOS/Linux packages.

The current desktop client is source-run software, not a signed installer.

## Milestone G — Scientific evaluation

- [x] Add a CSV-based evaluation script for accuracy, macro-F1, per-language recall, support and confusion pairs.
- [x] Document dataset provenance, licensing, speaker-disjoint splits and held-out test protocol.
- [x] Add unit tests for metric calculations.
- [ ] Acquire or prepare licensed, human-verified audio and text test corpora.
- [ ] Run baseline and candidate-model experiments across languages and recording conditions.
- [ ] Report confidence intervals, latency and peak memory on documented hardware.
- [ ] Publish machine-readable results with dataset and model versions.

**No empirical accuracy percentage is published yet.** The evaluation tooling is implemented, but credible scientific results require real labelled datasets and completed experiments.

## Current repository layout

```text
.github/workflows/ci.yml
src/language_detector/
  audio.py          # Whisper dominant-language estimate
  common.py         # language names and code normalization
  text.py           # FastText text identification
  segments.py       # transcript-segment language estimates
  registry.py       # model coverage metadata
  api.py            # FastAPI REST service
desktop/
  main.py           # PySide6 desktop client
  README.md
evaluation/
  benchmark.py      # labelled CSV metrics
  README.md
docs/
  api.md
  language-support.md
tests/
  test_audio.py
  test_text.py
  test_common.py
  test_segments.py
  test_benchmark.py
app.py              # Streamlit interface
pyproject.toml
README.md
ROADMAP.md
LICENSE
```

## Installation

### Streamlit application
```bash
pip install -e ".[app]"
streamlit run app.py
```

### REST API
```bash
pip install -e ".[api]"
uvicorn language_detector.api:app --host 127.0.0.1 --port 8000
```

### Desktop
```bash
pip install -e ".[desktop]"
python desktop/main.py
```

### Development and evaluation
```bash
pip install -e ".[dev]"
ruff check app.py src tests evaluation desktop
pytest
python evaluation/benchmark.py predictions.csv --output report.json
```

## Definition of done

A milestone is complete only when implementation, automated tests, documentation, CI and licensing checks are in place. Research claims additionally require traceable datasets, held-out evaluation and reproducible reports. Packaging claims require successful platform-specific build and installation tests.
