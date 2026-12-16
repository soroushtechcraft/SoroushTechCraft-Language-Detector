from __future__ import annotations

import sys

from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from language_detector.audio import detect_audio_language
from language_detector.acoustic_segments import detect_acoustic_language_segments
from language_detector.common import language_name
from language_detector.segments import detect_audio_segments
from language_detector.text import detect_text_languages
from language_detector.voxlingua import detect_audio_language_voxlingua


class DetectorWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SoroushTechCraft Language Detector")
        self.resize(820, 640)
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
        text_button = QPushButton("Detect text language")
        whisper_button = QPushButton("Whisper: detect + transcribe audio")
        segment_button = QPushButton("Analyze possible language changes")
        voxlingua_button = QPushButton("VoxLingua107: 107-class speech detection")
        acoustic_button = QPushButton("Acoustic language-change detection (sliding windows)")
        text_button.clicked.connect(self.analyze_text)
        whisper_button.clicked.connect(self.analyze_audio)
        segment_button.clicked.connect(self.analyze_segments)
        voxlingua_button.clicked.connect(self.analyze_voxlingua)
        acoustic_button.clicked.connect(self.analyze_acoustic_segments)
        layout = QVBoxLayout()
        layout.addWidget(QLabel("SOROUSH TECH CRAFT · LANGUAGE DETECTOR"))
        layout.addWidget(self.input)
        layout.addWidget(text_button)
        layout.addWidget(whisper_button)
        layout.addWidget(segment_button)
        layout.addWidget(voxlingua_button)
        layout.addWidget(acoustic_button)
        layout.addWidget(self.output)
        root = QWidget()
        root.setLayout(layout)
        self.setCentralWidget(root)

    def _select_audio(self) -> str:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Select audio",
            "",
            "Audio (*.wav *.mp3 *.m4a *.ogg *.flac *.aac *.mp4 *.webm)",
        )
        return path

    def analyze_text(self) -> None:
        try:
            predictions = detect_text_languages(self.input.toPlainText())
            self.output.setPlainText(
                "\n".join(
                    f"{language_name(p.language)} ({p.language}): {p.probability:.3f}"
                    for p in predictions
                )
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Text detection failed", str(exc))

    def analyze_audio(self) -> None:
        path = self._select_audio()
        if not path:
            return
        try:
            result = detect_audio_language(path)
            self.output.setPlainText(
                f"Language: {language_name(result.language)} ({result.language})\n"
                f"Model score: {result.probability:.3f}\n\n{result.transcription}"
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Whisper detection failed", str(exc))

    def analyze_segments(self) -> None:
        path = self._select_audio()
        if not path:
            return
        try:
            results = detect_audio_segments(path)
            self.output.setPlainText(
                "\n".join(
                    f"[{item.start:.2f}s–{item.end:.2f}s] "
                    f"{item.language}: {item.text} (score={item.score:.3f})"
                    for item in results
                )
                + "\n\nSegment labels are transcript-based FastText estimates, "
                "not acoustic word-level predictions."
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Segment analysis failed", str(exc))

    def analyze_acoustic_segments(self) -> None:
        path = self._select_audio()
        if not path:
            return
        try:
            results = detect_acoustic_language_segments(path)
            self.output.setPlainText(
                "\\n".join(
                    f"[{item.start:.2f}s–{item.end:.2f}s] "
                    f"{item.language} (score={item.score:.3f})"
                    for item in results
                )
                + "\\n\\nLabels come directly from overlapping audio windows, "
                "not from a transcript. VoxLingua107 is a closed-set classifier."
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "Acoustic analysis failed", str(exc))

    def analyze_voxlingua(self) -> None:
        path = self._select_audio()
        if not path:
            return
        try:
            result = detect_audio_language_voxlingua(path)
            self.output.setPlainText(
                f"Language: {language_name(result.language)} ({result.language})\n"
                f"Model: {result.model}\n"
                f"Model score: {result.score:.3f}\n\n"
                "VoxLingua107 is a closed-set classifier; it does not reject "
                "languages outside its label inventory."
            )
        except Exception as exc:  # noqa: BLE001
            QMessageBox.critical(self, "VoxLingua107 detection failed", str(exc))


def main() -> None:
    if "--package-smoke-test" in sys.argv:
        print("Desktop package imports completed successfully.")
        return
    app = QApplication(sys.argv)
    window = DetectorWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
