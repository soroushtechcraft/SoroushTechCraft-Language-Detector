# Desktop application

The first desktop client is a native PySide6 window for local text and audio detection.

## Install and run

```bash
pip install -e ".[desktop]"
python desktop/main.py
```

The first run may download Whisper and FastText model files. Processing is local to the computer after download.

To enable the additional VoxLingua107 engine, install `pip install -e ".[low-resource,desktop]"`. The desktop window provides separate actions for Whisper transcription, transcript-segment language estimates, VoxLingua107 utterance identification, and raw-audio sliding-window acoustic language-change analysis. Acoustic boundaries are window-level estimates, not word timestamps.

The current desktop client processes one selected file per action. Packaging into signed installers, progress/cancellation and platform-specific GUI testing remain future milestones.

For Windows distribution, build and test on Windows with a pinned dependency lock and PyInstaller. Do not distribute unsigned binaries as trusted releases.
