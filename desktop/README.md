# Desktop application

The first desktop client is a native PySide6 window for local text and audio detection.

## Install and run

```bash
pip install -e ".[desktop]"
python desktop/main.py
```

The first run may download Whisper and FastText model files. Processing is local to the computer after download.

To use the additional VoxLingua107 speech engine in the Streamlit or API interfaces, install `pip install -e ".[low-resource]"`. The current desktop window still uses Whisper for audio detection.

The current desktop client provides single-file audio and text detection; segment-level mixed-language analysis and packaging into signed installers are future desktop milestones.

For Windows distribution, build and test on Windows with a pinned dependency lock and PyInstaller. Do not distribute unsigned binaries as trusted releases.
