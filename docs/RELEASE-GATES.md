# Scientific and release gates

A GitHub Actions green check is not equivalent to a scientific validation or a cross-device acceptance test.

## Dataset gate

- [ ] Pin exact FLEURS revision and record per-config revision/manifest.
- [ ] Run validation and test splits for each selected language.
- [ ] Preserve CC-BY-4.0 attribution.
- [ ] Add Common Voice language/release manifest only after downloading through Mozilla Data Collective and recording each release's licence.
- [ ] Verify speaker/source separation and duplicate hashes.

## Benchmark gate

- [ ] Run all three engines on the same held-out FLEURS audio files.
- [ ] Report Whisper and VoxLingua107 audio-only results separately.
- [ ] Report FastText on reference transcripts as text-only upper-bound; do not present it as an audio model.
- [ ] Report FastText on Whisper-generated transcripts as a cascaded pipeline.
- [ ] Report per-language support, accuracy, macro-F1, recall, confusion matrix, 95% bootstrap interval, latency and errors.
- [ ] Select per-language engine using validation only, then evaluate the frozen selection on test once.
- [ ] Run a second spontaneous-speech evaluation (Common Voice) where access and licence metadata permit.

## Acoustic code-switch gate

- [x] Add a controlled concatenated-utterance acoustic stress-test generator and time-aligned evaluator.
- [ ] Evaluate window-level acoustic predictions on natural, human-annotated within-sentence code-switch recordings.
- [ ] Report segment-level precision/recall/F1 and boundary tolerance.
- [ ] Include code-switching within a sentence, short language spans, silence, overlap, accents and unsupported languages.
- [ ] Do not call sliding-window classification word-level detection.

## Desktop gate

- [ ] Build Windows installer, macOS DMG and Linux AppImage on native runners.
- [ ] Launch the built package on each OS and test text/audio workflows.
- [ ] Test CPU-only baseline and document optional GPU requirements.
- [ ] Record OS version, CPU, RAM, GPU, package hash and model versions.
- [ ] Sign/notarize binaries before recommending public installation.

## Release gate

A stable GitHub release must not be tagged until dataset, benchmark, acoustic, API, desktop installation and security gates are reviewed. The current workflow can create release assets on a version tag, but no tag is created by this change.
