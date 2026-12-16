from __future__ import annotations

import sys
import tempfile
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QMainWindow, QMessageBox,
    QPushButton, QTextEdit, QVBoxLayout, QWidget,
)

from language_detector.audio import detect_audio_language
from language_detector.common import language_name
from language_detector.text import detect_text_languages


class DetectorWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SoroushTechCraft Language Detector")
        self.resize(760, 560)
        self.setStyleSheet(
            "QWidget { background:#080d0a; color:#e7f7ec; font-size:14px; }"
            "QPushButton { background:#063d25; border:1px solid #00ff66;"
            " padding:10px; border-radius:8px; }"
            "QTextEdit { background:#111b15; border:1px solid #176b3c; }"
        )
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.input = QTextEdit()
        self.input.setPlaceholderText("Enter text to identify its language...")
        audio_button = QPushButton("Analyze audio file")
        text_button = QPushButton("Detect text language")
        audio_button.clicked.connect(self.analyze_audio)
        text_button.clicked.connect(self.analyze_text)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("SOROUSH TECH CRAFT · LANGUAGE DETECTOR"))
        layout.addWidget(self.input)
        layout.addWidget(text_button)
        layout.addWidget(audio_button)
        layout.addWidget(self.output)
        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def analyze_text(self) -> None:
        try:
            predictions = detect_text_languages(self.input.toPlainText())
            self.output.setPlainText("\n".join(
                f"{language_name(p.language)} ({p.language}): {p.probability:.3f}"
                for p in predictions
            ))
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Text detection failed", str(exc))

    def analyze_audio(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self, "Select audio", "", "Audio (*.wav *.mp3 *.m4a *.ogg *.flac *.aac *.mp4 *.webm)"
        )
        if not path:
            return
        try:
            result = detect_audio_language(path)
            self.output.setPlainText(
                f"Language: {language_name(result.language)} ({result.language})\n"
                f"Model score: {result.probability:.3f}\n\n{result.transcription}"
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Audio detection failed", str(exc))


def main() -> None:
    app = QApplication(sys.argv)
    window = DetectorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
