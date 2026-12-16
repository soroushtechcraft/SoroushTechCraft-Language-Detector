from __future__ import annotations

import os
import tempfile
from pathlib import Path

import streamlit as st

from language_detector.audio import detect_audio_language
from language_detector.common import language_name
from language_detector.segments import detect_audio_segments
from language_detector.text import detect_text_languages
from language_detector.voxlingua import detect_audio_language_voxlingua

st.set_page_config(
    page_title="SoroushTechCraft Language Detector",
    page_icon="🌐",
    layout="wide",
)

st.markdown(
    """
    <style>
    .stApp {
        background:
          radial-gradient(ellipse at 10% 0%, rgba(0, 255, 102, .10), transparent 38%),
          linear-gradient(145deg, #070b09 0%, #101914 55%, #070b09 100%);
    }
    [data-testid="stHeader"] { background: rgba(0,0,0,0); }
    .hero {
        padding: 1.5rem 1.7rem;
        border: 1px solid rgba(0,255,102,.28);
        border-radius: 18px;
        background: linear-gradient(120deg, rgba(0,255,102,.10), rgba(15,25,20,.75));
        margin-bottom: 1.3rem;
    }
    .hero h1 { color: #eafff1; margin: 0; letter-spacing: .02em; }
    .hero p { color: #a9c5b3; margin-bottom: 0; }
    .result {
        padding: 1.2rem;
        border: 1px solid rgba(0,255,102,.3);
        border-radius: 14px;
        background: rgba(0,255,102,.055);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <p>SOROUSH TECH CRAFT · MULTILINGUAL AI</p>
      <h1>🌐 LANGUAGE DETECTOR</h1>
      <p>Speech-first language identification, with an additional text detection engine.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("Settings")
    available_models = ["tiny", "base", "small", "medium", "large-v3"]
    configured_model = os.getenv("WHISPER_MODEL_SIZE", "small")
    model_size = st.selectbox(
        "Speech model",
        available_models,
        index=(
            available_models.index(configured_model)
            if configured_model in available_models
            else available_models.index("small")
        ),
        help="Larger models generally need more memory and processing time.",
    )
    st.caption("Models run locally after their first download.")
    st.divider()
    st.caption("SoroushTechCraft · Python open-source project")

speech_tab, text_tab, about_tab = st.tabs(
    ["🎙️ Speech detection · Primary", "⌨️ Text detection", "ℹ️ About"]
)

with speech_tab:
    st.subheader("Detect language from speech")
    st.write("Record speech with your browser microphone or upload an audio file.")

    audio_source = st.radio(
        "Audio source",
        ["Record with microphone", "Upload audio file"],
        horizontal=True,
    )
    audio_file = None
    if audio_source == "Record with microphone":
        audio_file = st.audio_input("Record a speech sample")
    else:
        audio_file = st.file_uploader(
            "Choose an audio file",
            type=["wav", "mp3", "m4a", "ogg", "flac", "aac", "mp4", "webm"],
        )

    speech_engine = st.selectbox(
        "Speech language engine",
        ["Whisper (transcription)", "VoxLingua107 (107-language classifier)"],
        help="VoxLingua107 is an optional additional speech model; install the low-resource extra.",
    )
    show_segments = False
    if speech_engine.startswith("Whisper"):
        show_segments = st.checkbox(
            "Analyze possible language changes between transcript segments",
            value=True,
            help=(
                "Uses FastText on each Whisper transcript segment; "
                "short segments may be undetermined."
            ),
        )
    if audio_file is not None:
        st.audio(audio_file)
        if st.button("Detect spoken language", type="primary", use_container_width=True):
            audio_name = getattr(audio_file, "name", None) or "recording.wav"
            suffix = Path(audio_name).suffix or ".wav"
            temp_path: str | None = None
            try:
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
                    temp.write(audio_file.getvalue())
                    temp_path = temp.name

                with st.spinner("Analyzing speech. The first run may download the model..."):
                    if speech_engine.startswith("VoxLingua107"):
                        result = detect_audio_language_voxlingua(temp_path)
                        language = result.language
                        score = result.score
                        transcription = None
                        score_note = (
                            "VoxLingua107 is a closed-set classifier and always chooses "
                            "among its known labels; its score is not calibrated accuracy."
                        )
                    else:
                        result = detect_audio_language(temp_path, model_size=model_size)
                        language = result.language
                        score = result.probability
                        transcription = result.transcription
                        score_note = (
                            "The Whisper language probability is not a calibrated "
                            "guarantee of correctness."
                        )

                st.markdown('<div class="result">', unsafe_allow_html=True)
                st.success("Speech language detected")
                col1, col2 = st.columns(2)
                col1.metric("Language", language_name(language))
                col2.metric("Language code", language.upper())
                st.metric("Model score", f"{score:.1%}")
                st.markdown("</div>", unsafe_allow_html=True)

                if transcription is not None:
                    st.subheader("Recognized speech")
                    st.write(transcription or "No speech transcription was returned.")
                st.caption(score_note)
                if show_segments:
                    with st.spinner(
                        "Checking transcript segments for possible language changes..."
                    ):
                        language_segments = detect_audio_segments(
                            temp_path, model_size=model_size
                        )
                    st.subheader("Language by transcript segment")
                    if language_segments:
                        st.dataframe(
                            [
                                {
                                    "Start (s)": round(item.start, 2),
                                    "End (s)": round(item.end, 2),
                                    "Language": language_name(item.language)
                                    if item.language != "und"
                                    else "Undetermined",
                                    "Code": item.language,
                                    "Model score": round(item.score, 3),
                                    "Transcript": item.text,
                                }
                                for item in language_segments
                            ],
                            use_container_width=True,
                            hide_index=True,
                        )
                    st.caption(
                        "Segment labels are estimated from Whisper transcripts with FastText. "
                        "They are not acoustic word-level language labels."
                    )
            except Exception as exc:  # noqa: BLE001 - display actionable backend errors
                st.error(f"Audio detection failed: {exc}")
                st.info(
                    "Check the audio file, available memory, and internet connection "
                    "for the first model download."
                )
            finally:
                if temp_path and os.path.exists(temp_path):
                    os.unlink(temp_path)
    else:
        st.info("Record or upload audio to begin. Clear speech samples usually work best.")

with text_tab:
    st.subheader("Detect language from written text")
    st.write("Enter a sentence or paragraph. Longer samples generally improve reliability.")
    text_value = st.text_area(
        "Text to analyze",
        height=180,
        placeholder="Type or paste text in a supported language...",
    )
    top_k = st.slider("Number of candidate languages", 1, 10, 5)
    if st.button("Detect text language", type="primary", use_container_width=True):
        if len(text_value.strip()) < 3:
            st.warning("Enter at least a few characters.")
        else:
            try:
                with st.spinner("Loading language identification model..."):
                    predictions = detect_text_languages(text_value, top_k=top_k)
                best = predictions[0]
                st.success(f"Most likely language: {language_name(best.language)}")
                st.metric("Language code", best.language.upper())
                st.subheader("Candidate languages")
                for item in predictions:
                    st.write(
                        f"**{language_name(item.language)}** · "
                        f"`{item.language}` · {item.probability:.1%}"
                    )
                    st.progress(min(max(item.probability, 0.0), 1.0))
                st.caption(
                    "FastText scores are model scores, not calibrated probabilities "
                    "or guarantees of correctness."
                )
            except Exception as exc:  # noqa: BLE001 - display actionable backend errors
                st.error(f"Text detection failed: {exc}")

with about_tab:
    st.subheader("About this project")
    st.markdown(
        """
        **Speech is the primary feature.** The audio engine uses faster-whisper
        (Whisper) to identify the dominant spoken language and produce a transcription.

        The independent text engine uses the FastText language-identification
        model with 176 language labels.

        **Coverage limitation:** no single model guarantees recognition of every
        language in the world. Accuracy varies across languages, dialects,
        recording quality, short samples, and mixed-language speech.
        """
    )
    st.markdown(
        "[GitHub repository](https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector)"
    )

st.divider()
st.caption("Built with Python · faster-whisper · FastText · Streamlit")
