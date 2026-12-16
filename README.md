# SoroushTechCraft-Language-Detector

<p align="center">
  <strong>Speech-first multilingual language identification, powered by Python.</strong><br>
  Detect spoken language from a microphone or audio file, or identify the language of written text.
</p>

<p align="center">
  <a href="#english">English</a> · <a href="#فارسی">فارسی</a> · <a href="#русский">Русский</a>
</p>

---

<a id="english"></a>
## English

### Overview

**SoroushTechCraft-Language-Detector** is an open-source, Python-based language identification application. Its primary workflow identifies the language of speech from recorded audio. A separate text detector is also available.

### Detection engines

| Mode | Engine | Coverage |
|---|---|---|
| Speech (primary) | [Whisper](https://github.com/SYSTRAN/faster-whisper) via faster-whisper | Whisper's supported language set; performance varies by language and recording quality |
| Text (additional) | [FastText LID](https://fasttext.cc/docs/en/language-identification.html) | 176 language labels |

> **Coverage note:** “176 labels” does not mean every language in the world is supported, nor does it guarantee equal accuracy. Language varieties, dialects, short samples, code-switching, and low-resource languages can reduce reliability. The speech engine's coverage is different from the text engine's coverage.

### Features

- Detect spoken language from an uploaded audio file.
- Record speech through the browser microphone.
- Display the detected language, language code, model confidence, and transcription.
- Detect the language of typed text.
- Show multiple text-language candidates.
- Lazy model loading and cached inference in the web interface.
- CPU-friendly Whisper configuration by default.

### Quick start

Requirements: Python 3.10 or newer. FFmpeg may be required by the audio backend for some formats.

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt

streamlit run app.py
```

Open the local URL printed by Streamlit. The first run downloads the selected Whisper model and the FastText language-identification model. Model downloads require an internet connection.

### Configuration

| Environment variable | Default | Description |
|---|---|---|
| `WHISPER_MODEL_SIZE` | `small` | faster-whisper model size, e.g. `tiny`, `base`, `small`, `medium`, `large-v3` |
| `WHISPER_DEVICE` | `auto` | `auto`, `cpu`, or `cuda` |
| `WHISPER_COMPUTE_TYPE` | `int8` | faster-whisper compute type; choose a compatible value for your hardware |
| `FASTTEXT_MODEL_PATH` | `models/lid.176.ftz` | Local path for the FastText model |

Example (PowerShell):

```powershell
$env:WHISPER_MODEL_SIZE = "base"
streamlit run app.py
```

### Privacy

Audio is processed by the local Python application after the required models have been downloaded. This project does not intentionally upload recordings to a project-owned server. If you deploy the app on a remote host, audio is sent to that host for processing. Review the privacy policies of any hosting provider you use.

### Project structure

```text
.
├── app.py
├── src/
│   └── language_detector/
│       ├── __init__.py
│       ├── audio.py
│       ├── common.py
│       └── text.py
├── tests/
│   └── test_common.py
├── .github/workflows/ci.yml
├── requirements.txt
└── README.md
```

### Roadmap

- [x] Speech language identification from audio files
- [x] Browser microphone recording
- [x] Text language identification
- [x] Confidence and transcription display
- [ ] Batch audio processing
- [ ] Language identification for mixed-language speech
- [ ] Optional API and desktop interfaces
- [ ] Evaluation benchmark across languages and recording conditions

### License

This project is released under the MIT License. Third-party models and libraries retain their own licenses and terms. Check the model card and license before commercial redistribution.

---

<a id="فارسی"></a>
## فارسی

### معرفی

**SoroushTechCraft-Language-Detector** یک ابزار متن‌باز و مبتنی بر پایتون برای تشخیص زبان است. اولویت اصلی آن تشخیص زبان گفتار از طریق فایل صوتی یا میکروفون است. علاوه بر آن، امکان تشخیص زبان متن تایپ‌شده نیز فراهم شده است.

### موتورهای تشخیص

- **صوت:** کتابخانه faster-whisper و مدل Whisper برای شناسایی زبان گفتار و ارائه متن پیاده‌سازی‌شده.
- **متن:** مدل FastText با ۱۷۶ برچسب زبانی برای شناسایی زبان نوشته.

تعداد برچسب‌ها به معنی پشتیبانی قطعی از تمام زبان‌های دنیا نیست. دقت مدل به زبان، گویش، طول نمونه، کیفیت ضبط و میزان داده آموزشی وابسته است.

### امکانات

- تشخیص زبان از فایل صوتی.
- ضبط مستقیم صدا از میکروفون مرورگر.
- نمایش نام زبان، کد زبان، میزان اطمینان مدل و متن تشخیص‌داده‌شده.
- تشخیص زبان متن تایپ‌شده.
- نمایش چند گزینه احتمالی برای زبان متن.
- اجرای محلی مدل‌ها پس از دانلود اولیه.

### نصب و اجرا

به Python نسخه 3.10 یا جدیدتر نیاز دارید:

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python -m venv .venv
.venv\\Scripts\\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

در اولین اجرا، مدل Whisper و مدل FastText دانلود می‌شوند؛ بنابراین اتصال اینترنت لازم است. برای برخی قالب‌های صوتی ممکن است نصب FFmpeg نیز ضروری باشد.

### حریم خصوصی

پردازش صوت در برنامه پایتون انجام می‌شود و پروژه به‌صورت پیش‌فرض سرویس اختصاصی برای بارگذاری فایل‌ها ندارد. در صورت میزبانی برنامه روی سرور راه دور، فایل صوتی برای پردازش به همان سرور ارسال خواهد شد.

---

<a id="русский"></a>
## Русский

### О проекте

**SoroushTechCraft-Language-Detector** — это приложение с открытым исходным кодом на Python для определения языка. Основной режим предназначен для распознавания языка речи из аудиофайлов и записи с микрофона. Дополнительно поддерживается определение языка письменного текста.

### Движки

- **Аудио:** faster-whisper на основе Whisper.
- **Текст:** FastText Language Identification с 176 языковыми метками.

Это не означает поддержку абсолютно всех языков мира или одинаковую точность для каждого языка. Качество зависит от языка, диалекта, длины образца и условий записи.

### Запуск

Требуется Python 3.10 или новее:

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python -m venv .venv
pip install -r requirements.txt
streamlit run app.py
```

При первом запуске загружаются модели Whisper и FastText. Для этого требуется подключение к интернету.

---

## Acknowledgements

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [FastText language identification](https://fasttext.cc/docs/en/language-identification.html)
- [Streamlit](https://streamlit.io/)
