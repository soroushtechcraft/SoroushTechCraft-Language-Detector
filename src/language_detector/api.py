from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from pydantic import BaseModel, Field

from .acoustic_segments import detect_acoustic_language_segments
from .audio import detect_audio_language
from .common import language_name
from .registry import get_model_coverage
from .segments import detect_audio_segments
from .text import detect_text_languages
from .voxlingua import detect_audio_language_voxlingua

MAX_UPLOAD_BYTES = int(os.getenv("LANGUAGE_DETECTOR_MAX_UPLOAD_BYTES", 25 * 1024 * 1024))
ALLOWED_AUDIO_SUFFIXES = {".wav", ".mp3", ".m4a", ".ogg", ".flac", ".aac", ".mp4", ".webm"}

app = FastAPI(
    title="SoroushTechCraft Language Detector API",
    version="0.3.0",
    description="Speech-first multilingual language identification and text detection.",
)


class TextRequest(BaseModel):
    text: str = Field(min_length=3, max_length=100_000)
    top_k: int = Field(default=5, ge=1, le=10)


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "language-detector"}


@app.get("/coverage")
def coverage() -> dict:
    return get_model_coverage()


@app.post("/detect/text")
def detect_text(request: TextRequest) -> dict:
    try:
        predictions = detect_text_languages(request.text, top_k=request.top_k)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "best": {
            "language": predictions[0].language,
            "language_name": language_name(predictions[0].language),
            "score": predictions[0].probability,
        },
        "candidates": [item.__dict__ for item in predictions],
        "score_semantics": "FastText model score; not calibrated accuracy.",
    }


async def _store_upload(file: UploadFile) -> tuple[str, str]:
    suffix = Path(file.filename or "audio.wav").suffix.lower()
    if suffix not in ALLOWED_AUDIO_SUFFIXES:
        raise HTTPException(status_code=415, detail="Unsupported audio file extension.")
    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if not content:
        raise HTTPException(status_code=422, detail="Uploaded audio is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Audio upload exceeds the configured size limit.",
        )
    handle = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)
    try:
        handle.write(content)
        return handle.name, suffix
    finally:
        handle.close()


@app.post("/detect/audio")
async def detect_audio(
    file: Annotated[UploadFile, File()],
    model_size: Annotated[str, Form()] = "small",
    segment_analysis: Annotated[bool, Form()] = True,
    engine: Annotated[str, Form()] = "whisper",
    acoustic_analysis: Annotated[bool, Form()] = False,
) -> dict:
    temp_path, _suffix = await _store_upload(file)
    try:
        if engine == "voxlingua107":
            result = detect_audio_language_voxlingua(temp_path)
            return {
                "language": result.language,
                "language_name": language_name(result.language),
                "model_score": result.score,
                "model": result.model,
                "score_semantics": (
                    "VoxLingua107 closed-set model score; not calibrated accuracy "
                    "or an unknown-language rejection score."
                ),
            }
        if engine != "whisper":
            raise HTTPException(status_code=422, detail="engine must be whisper or voxlingua107.")
        result = detect_audio_language(temp_path, model_size=model_size)
        payload = {
            "language": result.language,
            "language_name": language_name(result.language),
            "model_score": result.probability,
            "transcription": result.transcription,
            "model": "Whisper",
            "score_semantics": "Whisper language probability; not calibrated accuracy.",
        }
        if acoustic_analysis:
            acoustic = detect_acoustic_language_segments(temp_path)
            payload["acoustic_segments"] = [item.__dict__ for item in acoustic]
            payload["acoustic_method"] = (
                "VoxLingua107 classifies overlapping raw-audio windows; "
                "closed-set labels, not word-level boundaries."
            )
        if segment_analysis:
            segments = detect_audio_segments(temp_path, model_size=model_size)
            payload["segments"] = [item.__dict__ for item in segments]
            payload["segment_method"] = (
                "FastText estimates language from each Whisper transcript segment; "
                "this is not acoustic word-level language identification."
            )
        return payload
    except (ValueError, FileNotFoundError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        try:
            os.unlink(temp_path)
        except FileNotFoundError:
            pass
