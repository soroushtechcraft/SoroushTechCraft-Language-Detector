# SoroushTechCraft-Language-Detector — Roadmap

> **Project owner:** SoroushTechCraft  
> **Current release line:** 0.2.x development  
> **Primary objective:** speech-first multilingual language identification with a complementary text detector.

This roadmap distinguishes implemented features from planned work. A checked item means code or project infrastructure exists in the repository; it does not imply that every language has been independently benchmarked.

---

## 1. Current repository layout

```text
SoroushTechCraft-Language-Detector/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .streamlit/
│   └── config.toml
├── models/                         # Downloaded at runtime; ignored by Git
├── src/
│   └── language_detector/
│       ├── __init__.py
│       ├── audio.py                # Speech language identification
│       ├── common.py               # Shared language utilities
│       └── text.py                 # Text language identification
├── tests/
│   ├── test_audio.py
│   ├── test_common.py
│   └── test_text.py
├── app.py                          # Streamlit user interface
├── pyproject.toml                  # Package metadata and development tools
├── requirements.txt                # Runtime dependency list
├── README.md                       # English, Persian and Russian docs
├── ROADMAP.md                      # This roadmap
└── LICENSE                         # MIT; SoroushTechCraft copyright notice
```

## 2. Implemented foundation

- [x] Create the Python repository and package layout.
- [x] Add an installable Python package configuration in `pyproject.toml`.
- [x] Implement speech language detection with faster-whisper / Whisper.
- [x] Support local audio-file input.
- [x] Support browser microphone recording through Streamlit.
- [x] Return detected language code, model language probability, and transcription.
- [x] Implement text language detection with FastText `lid.176.ftz`.
- [x] Return multiple candidate language labels for text.
- [x] Download the FastText model automatically when it is missing.
- [x] Cache loaded inference models.
- [x] Add a branded dark/emerald Streamlit theme.
- [x] Add initial unit tests for common utilities, text validation, and audio validation.
- [x] Add GitHub Actions CI for Python 3.10, 3.11, and 3.12.
- [x] Document Windows, macOS, and Linux setup.
- [x] Publish English, Persian, and Russian README documentation.
- [x] Add MIT license with SoroushTechCraft copyright attribution and a brand/trademark clarification.

## 3. Milestone A — Stabilize the first usable release

**Goal:** make the current application dependable for ordinary local use.

- [ ] Run the full CI workflow successfully on all supported Python versions.
- [ ] Run manual end-to-end checks with representative audio samples in multiple languages.
- [ ] Add integration tests for the actual Whisper and FastText models in an opt-in workflow.
- [ ] Add model download retry, checksum verification where authoritative checksums are available, and clearer offline error handling.
- [ ] Add audio duration and upload-size limits with clear UI feedback.
- [ ] Add an explicit empty-speech / no-speech result state.
- [ ] Add structured application logging and actionable error messages.
- [ ] Publish a tagged `v0.2.0` release after CI and manual checks pass.

**Relevant files:** `app.py`, `src/language_detector/audio.py`, `src/language_detector/text.py`, `tests/`, `.github/workflows/ci.yml`.

## 4. Milestone B — Better speech-language detection

**Goal:** improve reliability and provide more control over audio inference.

- [ ] Add selectable model size and device configuration with validation.
- [ ] Add audio preprocessing options for sample rate, channel count, and noisy recordings.
- [ ] Add optional voice activity detection controls.
- [ ] Add minimum-duration and speech-quality checks.
- [ ] Evaluate short utterances, long recordings, silence, background noise, and accents.
- [ ] Add a documented language support matrix based on the actual Whisper model.
- [ ] Add an optional second-pass strategy for uncertain predictions.
- [ ] Report uncertainty honestly instead of presenting model scores as guaranteed accuracy.

**Relevant files:** `src/language_detector/audio.py`, `app.py`, `tests/test_audio.py`, `docs/`.

## 5. Milestone C — Multilingual and code-switched audio

**Goal:** move beyond one dominant language label for a whole recording.

- [ ] Evaluate speech segments independently.
- [ ] Investigate language changes between segments.
- [ ] Add segment-level timestamps and language candidates.
- [ ] Test code-switching (for example, Persian-English mixed speech).
- [ ] Clearly mark uncertain or short segments.
- [ ] Compare candidate methods against a labelled evaluation dataset before selecting a default.

**Research note:** Whisper's recording-level language estimate does not by itself provide reliable word-by-word language identification. This milestone requires additional segmentation, evaluation, and possibly a separate language-identification model.

**Relevant files:** new `src/language_detector/segments.py`, `audio.py`, `tests/`, and evaluation documentation.

## 6. Milestone D — Broader language coverage

**Goal:** expand coverage responsibly, especially for low-resource languages.

- [ ] Document the exact language labels available in the FastText text model.
- [ ] Document Whisper speech-language support separately.
- [ ] Identify gaps between speech and text coverage.
- [ ] Evaluate low-resource languages and language varieties with suitable datasets.
- [ ] Research additional speech-language identification models for uncovered languages.
- [ ] Add model selection or fallback routing only where benchmark results justify it.
- [ ] Publish per-language precision, recall, and confusion analysis where reliable labels and sufficient samples exist.

**Important:** the project must not claim “all languages in the world” without a defensible language inventory, model coverage evidence, and measured evaluation results.

**Relevant files:** new `src/language_detector/registry.py`, `evaluation/`, `docs/language-support.md`.

## 7. Milestone E — Text detector improvements

- [ ] Add minimum useful text-length guidance per script and language.
- [ ] Evaluate text detection on short strings, names, transliteration, and mixed-script input.
- [ ] Add script identification as a separate signal, not as a substitute for language identification.
- [ ] Add normalization tests for Unicode and right-to-left scripts.
- [ ] Document FastText confidence-score limitations.
- [ ] Evaluate alternative text-language identification models before changing the default.

**Relevant files:** `src/language_detector/text.py`, `src/language_detector/common.py`, `tests/test_text.py`.

## 8. Milestone F — Developer interfaces

- [ ] Add a stable Python API independent of Streamlit.
- [ ] Add a REST API (candidate: FastAPI).
- [ ] Add request validation and upload limits.
- [ ] Add API documentation and example clients.
- [ ] Add batch processing for multiple audio and text samples.
- [ ] Add JSON and CSV export for detection results.

**Potential new files:** `src/language_detector/api.py`, `src/language_detector/batch.py`, `api/`, `examples/`.

## 9. Milestone G — Desktop and deployment

- [ ] Package a desktop application for Windows.
- [ ] Evaluate macOS and Linux packaging.
- [ ] Add reproducible deployment instructions.
- [ ] Add container support with model-volume management.
- [ ] Add resource and concurrency limits for hosted deployments.
- [ ] Add a privacy and data-retention guide for server operators.

**Potential new files:** `Dockerfile`, `compose.yaml`, `deployment/`, `desktop/`.

## 10. Milestone H — Research, evaluation, and release quality

- [ ] Create a reproducible benchmark protocol.
- [ ] Use datasets with documented provenance and licenses.
- [ ] Separate development, validation, and held-out test sets.
- [ ] Report macro-F1, per-language recall, confusion matrix, and confidence calibration where applicable.
- [ ] Measure inference latency and memory use on documented hardware.
- [ ] Publish benchmark scripts and machine-readable results.
- [ ] Add release notes and model/version compatibility records.
- [ ] Add contribution guidelines and issue templates.

**Potential new files:** `evaluation/`, `benchmarks/`, `docs/evaluation.md`, `.github/ISSUE_TEMPLATE/`, `CONTRIBUTING.md`.

## 11. Definition of done

A milestone is complete only when:

1. Its implementation is committed to the repository.
2. Automated tests cover the changed behavior.
3. CI passes on the supported Python versions.
4. Documentation and setup instructions are updated.
5. Model and dataset licensing has been checked.
6. Claims about language coverage and accuracy are supported by evidence.
7. The release notes identify known limitations.

---

## 12. Installation quick reference

### Windows PowerShell

```powershell
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[app]"
streamlit run app.py
```

### macOS / Linux

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[app]"
streamlit run app.py
```

### Development checks

```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

---

**Project:** SoroushTechCraft-Language-Detector  
**Maintainer / copyright holder:** SoroushTechCraft  
**License:** MIT for source code; brand identifiers remain protected as described in `LICENSE`.
