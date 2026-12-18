# SoroushTechCraft-Language-Detector

<p align="center">
  <strong>Speech-first multilingual language identification, powered by Python.</strong><br>
  Identify spoken language from a microphone or audio file, or detect the language of written text.
</p>

<p align="center">
  <a href="#english">English</a> · <a href="#فارسی">فارسی</a> · <a href="#русский">Русский</a>
</p>

<p align="center">
  <a href="https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector/actions/workflows/ci.yml"><img src="https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector/actions/workflows/ci.yml/badge.svg" alt="Python CI"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-00a85a" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/License-MIT-00a85a" alt="MIT License">
</p>

---

<a id="english"></a>
## English

### 1. Project overview

**SoroushTechCraft-Language-Detector** is an open-source Python application for multilingual language identification. Speech detection is the primary workflow; text detection is a separate complementary feature.

| Mode | Engine | Model coverage |
|---|---|---|
| Speech (primary) | Whisper through faster-whisper | Whisper's supported language set; accuracy varies by language and recording conditions |
| Text (additional) | FastText language identification | 176 language labels |

**Important coverage limitation:** 176 labels do not represent every language in the world. The speech and text engines have different coverage. Neither engine guarantees correct identification of every language, dialect, writing system, short sample, or mixed-language recording. The speech model predicts a dominant language for the supplied audio. An optional VoxLingua107 sliding-window mode now estimates language labels directly from overlapping audio windows; it is window-level closed-set identification, not word-level tagging or natural conversational code-switch recognition.

### 2. Features

- Speech language identification from an uploaded audio file.
- Speech recording through a browser microphone.
- Detected language name and language code.
- Whisper language probability and speech transcription.
- Optional VoxLingua107 speech-language identification and raw-audio sliding-window language-change estimates.
- Transcript-segment language estimates, clearly distinguished from acoustic predictions.
- FastAPI REST endpoints and a PySide6 desktop client.
- Reproducible FLEURS dataset preparation, paired statistical comparison, and controlled mixed-language acoustic evaluation.
- Text language identification with multiple candidate labels.
- Local inference after model downloads.
- Cached model loading to avoid reloading models on every interaction.
- Dark SoroushTechCraft interface with emerald-green accents.
- Automated lint and test workflow on Python 3.10, 3.11, and 3.12.

### 3. Requirements

- Python 3.10, 3.11, or 3.12.
- Internet connection for the first download of AI models.
- At least 4 GB RAM is a practical starting point for smaller speech models; larger models need substantially more memory and compute.
- A CUDA-compatible NVIDIA setup is optional. CPU mode is supported.
- A modern browser with microphone permission for recording.

### 4. Step-by-step installation

#### Windows 10 / 11

1. Install Python 3.10 or newer from [python.org](https://www.python.org/downloads/). During installation, enable **Add Python to PATH**.
2. Install Git from [git-scm.com](https://git-scm.com/downloads).
3. Open PowerShell or Windows Terminal.
4. Clone the repository:

   ```powershell
   git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
   cd SoroushTechCraft-Language-Detector
   ```

5. Create a virtual environment:

   ```powershell
   py -3.11 -m venv .venv
   ```

6. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt instead:

   ```bat
   .venv\Scripts\activate.bat
   ```

7. Upgrade pip and install the application:

   ```powershell
   python -m pip install --upgrade pip
   pip install -e ".[app]"
   ```

8. Start the interface:

   ```powershell
   streamlit run app.py
   ```

9. Open the local address printed in the terminal (normally `http://localhost:8501`).
10. Select **Speech detection** to record/upload audio, or **Text detection** to enter written text. The first use downloads the selected Whisper model and the FastText model.

#### macOS / Linux

1. Install Python 3.10+ and Git using your operating system's package manager or the official websites.
2. Clone the repository and enter its folder:

   ```bash
   git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
   cd SoroushTechCraft-Language-Detector
   ```

3. Create and activate a virtual environment:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. Install the application:

   ```bash
   python -m pip install --upgrade pip
   pip install -e ".[app]"
   ```

5. Run the application:

   ```bash
   streamlit run app.py
   ```

6. Open the local URL printed by Streamlit. Allow microphone access if you want to record speech.

#### Alternative installation using requirements.txt

If you prefer the original requirements file, activate your virtual environment and run:

```bash
pip install -r requirements.txt
streamlit run app.py
```

### 5. Using the application

**Speech detection (primary)**

1. Open the **Speech detection** tab.
2. Choose **Record with microphone** or **Upload audio file**.
3. For microphone recording, grant browser permission and record a clear sample.
4. For file upload, select a supported format: WAV, MP3, M4A, OGG, FLAC, AAC, MP4, or WebM.
5. Select **Detect spoken language**.
6. Review the predicted language, language code, model probability, and transcription.

**Text detection**

1. Open **Text detection**.
2. Paste or type a sample of text.
3. Choose how many candidate languages to display.
4. Select **Detect text language**.
5. Review the leading language candidates and their FastText scores.

### 6. Configuration

Set these environment variables before launching Streamlit:

| Variable | Default | Description |
|---|---|---|
| `WHISPER_MODEL_SIZE` | `small` | Initial speech model: `tiny`, `base`, `small`, `medium`, or `large-v3` |
| `WHISPER_DEVICE` | `auto` | Inference device: `auto`, `cpu`, or `cuda` |
| `WHISPER_COMPUTE_TYPE` | `int8` | faster-whisper compute type; must be compatible with the selected device |
| `FASTTEXT_MODEL_PATH` | `models/lid.176.ftz` | Local FastText model path |

PowerShell example:

```powershell
$env:WHISPER_MODEL_SIZE = "base"
$env:WHISPER_DEVICE = "cpu"
streamlit run app.py
```

Linux / macOS example:

```bash
export WHISPER_MODEL_SIZE=base
export WHISPER_DEVICE=cpu
streamlit run app.py
```

The sidebar model selector can also be used to change the speech model for the current session.

### 7. Troubleshooting

| Problem | Suggested action |
|---|---|
| `python` is not recognized on Windows | Reinstall Python with **Add Python to PATH**, or use `py` |
| PowerShell does not activate the environment | Use Command Prompt activation shown above |
| First model download fails | Check internet access and retry; model files are not committed to Git |
| Out-of-memory error | Select `tiny` or `base`, close other applications, or use a machine with more RAM |
| Microphone is unavailable | Use HTTPS or localhost, grant browser permission, and check the operating-system microphone settings |
| Audio format cannot be decoded | Try WAV or MP3; convert unusual codecs before uploading |
| FastText model fails to load | Delete the incomplete `models/lid.176.ftz` file and retry with internet access |

### 8. Project structure

```text
SoroushTechCraft-Language-Detector/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .streamlit/
│   └── config.toml
├── models/                         # Downloaded locally; not committed
├── src/
│   └── language_detector/
│       ├── __init__.py
│       ├── audio.py                # Speech language detection
│       ├── common.py               # Shared language utilities
│       └── text.py                 # Text language detection
├── tests/
│   ├── test_audio.py
│   ├── test_common.py
│   └── test_text.py
├── app.py                          # Streamlit application
├── pyproject.toml                  # Package metadata and tooling
├── requirements.txt                # Runtime dependencies
├── ROADMAP.md                      # Development roadmap
├── README.md                       # English / Persian / Russian docs
└── LICENSE
```

### 9. Development and tests

Install development dependencies:

```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

Install both application and development extras when needed:

```bash
pip install -e ".[app,dev]"
```

The tests mock the FastText model where appropriate and validate input handling without downloading large AI models. The GitHub Actions workflow runs linting and tests on Python 3.10, 3.11, and 3.12.

### 10. Privacy

The application performs inference in the Python process on the machine where it is running. It downloads public model files when needed. It does not intentionally send audio or text to a project-operated inference server. If deployed on a remote server, uploaded recordings and text are sent to that server; secure the host and review its privacy practices.

### 11. Roadmap

See **[ROADMAP.md](ROADMAP.md)** for completed work, planned milestones, file paths, and future research/development phases.

### 12. License and brand

This repository is distributed under the **MIT License**, with the copyright notice attributed to **SoroushTechCraft**. The license applies to the source code as described in `LICENSE`. The SoroushTechCraft name, logo, and other brand identifiers are not granted as trademarks or branding assets by the MIT License. Third-party libraries and models remain subject to their own licenses and terms.

---

<a id="فارسی"></a>
## فارسی

### ۱. معرفی پروژه

**SoroushTechCraft-Language-Detector** یک برنامه متن‌باز و مبتنی بر پایتون برای تشخیص زبان است. قابلیت اصلی و اولویت‌دار آن تشخیص زبان گفتار از فایل صوتی یا میکروفون است. تشخیص زبان متن نیز به‌عنوان قابلیت مکمل ارائه می‌شود.

| حالت | موتور | پوشش مدل |
|---|---|---|
| گفتار (قابلیت اصلی) | Whisper با کتابخانه faster-whisper | زبان‌های پشتیبانی‌شده توسط Whisper؛ دقت وابسته به زبان و کیفیت ضبط |
| متن (قابلیت مکمل) | FastText Language Identification | دارای ۱۷۶ برچسب زبانی |

**محدودیت پوشش:** ۱۷۶ برچسب به معنی پشتیبانی از تمام زبان‌های دنیا نیست. پوشش مدل گفتار و متن یکسان نیست و هیچ‌کدام تشخیص بی‌خطای تمام زبان‌ها، گویش‌ها، نمونه‌های کوتاه یا گفتار ترکیبی را تضمین نمی‌کنند. موتور صوتی در نسخه فعلی زبان غالب نمونه صوتی را تخمین می‌زند و هنوز تفکیک قابل اتکای زبان در سطح تک‌تک کلمات را انجام نمی‌دهد.

### ۲. امکانات

- تشخیص زبان گفتار از فایل صوتی.
- ضبط مستقیم صدا از میکروفون مرورگر.
- نمایش نام زبان و کد زبان.
- نمایش احتمال پیش‌بینی مدل Whisper و متن پیاده‌سازی‌شده گفتار.
- تشخیص زبان متن با نمایش چند گزینه احتمالی.
- اجرای محلی مدل‌ها پس از دانلود اولیه.
- بارگذاری و نگهداری مدل‌ها در حافظه برای جلوگیری از بارگذاری مجدد در هر تعامل.
- رابط کاربری تیره با رنگ سبز زمردی متناسب با برند SoroushTechCraft.
- اجرای خودکار تست و بررسی کد در GitHub Actions روی Python نسخه‌های ۳.۱۰، ۳.۱۱ و ۳.۱۲.

### ۳. پیش‌نیازها

- Python نسخه ۳.۱۰، ۳.۱۱ یا ۳.۱۲.
- اتصال اینترنت برای دانلود اولیه مدل‌های هوش مصنوعی.
- حداقل ۴ گیگابایت RAM نقطه شروع عملی برای مدل‌های کوچک است؛ مدل‌های بزرگ‌تر به حافظه و پردازش بیشتری نیاز دارند.
- کارت گرافیک NVIDIA سازگار با CUDA اختیاری است؛ اجرای CPU نیز پشتیبانی می‌شود.
- مرورگر به‌روز و اجازه دسترسی به میکروفون برای ضبط صدا.

### ۴. آموزش نصب مرحله‌به‌مرحله در ویندوز ۱۰ و ۱۱

**مرحله اول: نصب Python**

1. وارد [وب‌سایت رسمی Python](https://www.python.org/downloads/) شوید.
2. نسخه ۳.۱۰ یا جدیدتر را دانلود و نصب کنید.
3. هنگام نصب گزینه **Add Python to PATH** را فعال کنید.
4. برای بررسی نصب، PowerShell را باز کرده و اجرا کنید:

```powershell
python --version
```

**مرحله دوم: نصب Git**

از [وب‌سایت رسمی Git](https://git-scm.com/downloads) نسخه ویندوز را نصب کنید.

**مرحله سوم: دریافت پروژه از GitHub**

PowerShell یا Windows Terminal را باز کنید و دستورات زیر را اجرا کنید:

```powershell
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
```

**مرحله چهارم: ساخت محیط مجازی**

```powershell
py -3.11 -m venv .venv
```

محیط مجازی باعث می‌شود کتابخانه‌های این پروژه از سایر پروژه‌های پایتون جدا باشند.

**مرحله پنجم: فعال‌سازی محیط مجازی**

```powershell
.\.venv\Scripts\Activate.ps1
```

اگر PowerShell اجازه اجرای اسکریپت فعال‌سازی را نداد، CMD را باز کنید و از دستور زیر استفاده کنید:

```bat
.venv\Scripts\activate.bat
```

**مرحله ششم: نصب وابستگی‌ها**

```powershell
python -m pip install --upgrade pip
pip install -e ".[app]"
```

این دستور پروژه و وابستگی‌های رابط کاربری، تشخیص گفتار و تشخیص متن را نصب می‌کند.

**مرحله هفتم: اجرای برنامه**

```powershell
streamlit run app.py
```

**مرحله هشتم: باز کردن رابط کاربری**

آدرسی که Streamlit در ترمینال نمایش می‌دهد (معمولاً `http://localhost:8501`) را در مرورگر باز کنید.

**مرحله نهم: استفاده از تشخیص صوت**

1. وارد زبانه **Speech detection** شوید.
2. گزینه ضبط با میکروفون یا بارگذاری فایل را انتخاب کنید.
3. در صورت ضبط، مجوز میکروفون مرورگر را صادر کنید.
4. در صورت بارگذاری فایل، یکی از قالب‌های WAV، MP3، M4A، OGG، FLAC، AAC، MP4 یا WebM را انتخاب کنید.
5. روی **Detect spoken language** بزنید.
6. نام زبان، کد زبان، احتمال مدل و متن تشخیص‌داده‌شده را مشاهده کنید.

**مرحله دهم: استفاده از تشخیص متن**

1. وارد زبانه **Text detection** شوید.
2. متن موردنظر را وارد کنید.
3. تعداد گزینه‌های احتمالی را تعیین کنید.
4. روی **Detect text language** بزنید.
5. زبان‌های پیشنهادی و امتیاز مدل را مشاهده کنید.

در اولین استفاده، مدل Whisper انتخاب‌شده و مدل FastText دانلود می‌شوند؛ بنابراین اجرای اولیه ممکن است زمان‌بر باشد.

### ۵. نصب در macOS و Linux

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -e ".[app]"

streamlit run app.py
```

پس از اجرای دستور آخر، آدرس محلی نمایش‌داده‌شده را در مرورگر باز کنید.

### ۶. تنظیمات

متغیرهای محیطی زیر قابل تنظیم هستند:

| متغیر | مقدار پیش‌فرض | کاربرد |
|---|---|---|
| `WHISPER_MODEL_SIZE` | `small` | مدل گفتار: `tiny`، `base`، `small`، `medium` یا `large-v3` |
| `WHISPER_DEVICE` | `auto` | دستگاه پردازش: `auto`، `cpu` یا `cuda` |
| `WHISPER_COMPUTE_TYPE` | `int8` | نوع محاسبات مدل faster-whisper |
| `FASTTEXT_MODEL_PATH` | `models/lid.176.ftz` | مسیر ذخیره مدل FastText |

نمونه در PowerShell:

```powershell
$env:WHISPER_MODEL_SIZE = "base"
$env:WHISPER_DEVICE = "cpu"
streamlit run app.py
```

### ۷. رفع خطاهای رایج

| خطا | راهکار |
|---|---|
| شناسایی نشدن دستور python | نصب مجدد Python با گزینه Add Python to PATH یا استفاده از دستور `py` |
| فعال نشدن محیط مجازی | استفاده از دستور فعال‌سازی CMD |
| شکست دانلود مدل | بررسی اینترنت و اجرای مجدد؛ مدل‌ها داخل Git ذخیره نمی‌شوند |
| کمبود حافظه | انتخاب مدل tiny یا base و بستن برنامه‌های اضافی |
| کار نکردن میکروفون | بررسی مجوز مرورگر و تنظیمات میکروفون سیستم |
| خطای خواندن فایل صوتی | استفاده از WAV یا MP3 یا تبدیل فایل به قالب استاندارد |
| خرابی مدل FastText | حذف فایل ناقص `models/lid.176.ftz` و اجرای مجدد با اینترنت |

### ۸. ساختار فایل‌ها

```text
SoroushTechCraft-Language-Detector/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .streamlit/
│   └── config.toml
├── models/                         # مدل‌های دانلودشده؛ خارج از Git
├── src/
│   └── language_detector/
│       ├── __init__.py
│       ├── audio.py                # تشخیص زبان گفتار
│       ├── common.py               # توابع مشترک
│       └── text.py                 # تشخیص زبان متن
├── tests/
│   ├── test_audio.py
│   ├── test_common.py
│   └── test_text.py
├── app.py                          # رابط Streamlit
├── pyproject.toml                  # مشخصات بسته و ابزارهای توسعه
├── requirements.txt                # وابستگی‌های اجرا
├── ROADMAP.md                      # نقشه راه توسعه
├── README.md                       # مستندات انگلیسی، فارسی و روسی
└── LICENSE
```

### ۹. اجرای تست‌ها و توسعه

برای نصب ابزارهای توسعه:

```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

برای نصب هم‌زمان برنامه و ابزارهای توسعه:

```bash
pip install -e ".[app,dev]"
```

تست‌ها در موارد لازم مدل FastText را شبیه‌سازی می‌کنند تا برای بررسی منطق ورودی و خروجی نیاز به دانلود مدل‌های حجیم نباشد. GitHub Actions نیز بررسی کد و تست‌ها را روی سه نسخه پایتون اجرا می‌کند.

### ۱۰. حریم خصوصی

پردازش مدل‌ها در همان فرایند پایتون و روی دستگاهی انجام می‌شود که برنامه روی آن اجرا شده است. برنامه برای دریافت مدل‌های عمومی به اینترنت متصل می‌شود، اما فایل صوتی و متن را به سرور اختصاصی متعلق به پروژه ارسال نمی‌کند. اگر برنامه را روی سرور راه دور نصب کنید، فایل‌های ارسالی برای پردازش به همان سرور منتقل خواهند شد.

### ۱۱. نقشه راه

برای مشاهده مراحل تکمیل‌شده، برنامه توسعه، مسیر فایل‌ها و قابلیت‌های آینده، فایل **[ROADMAP.md](ROADMAP.md)** را مطالعه کنید.

### ۱۲. مجوز و مالکیت برند

این مخزن تحت **MIT License** منتشر می‌شود و دارنده حق نشر کد آن **SoroushTechCraft** است. مجوز MIT شامل اعطای حق استفاده از نام تجاری، لوگو و سایر شناسه‌های برند SoroushTechCraft به‌عنوان علامت تجاری یا دارایی برند نیست. کتابخانه‌ها و مدل‌های شخص ثالث نیز تابع مجوزها و شرایط مستقل خود هستند.

---

<a id="русский"></a>
## Русский

### 1. О проекте

**SoroushTechCraft-Language-Detector** — приложение с открытым исходным кодом на Python для определения языка. Основная функция — определение языка речи из аудиофайла или микрофона. Дополнительно доступно определение языка письменного текста.

| Режим | Движок | Покрытие |
|---|---|---|
| Речь (основной) | Whisper через faster-whisper | Поддерживаемые Whisper языки; точность зависит от языка и качества записи |
| Текст (дополнительный) | FastText Language Identification | 176 языковых меток |

**Ограничение:** 176 меток не означают поддержку всех языков мира. Покрытие речевой и текстовой моделей различается. Ни одна из моделей не гарантирует правильное распознавание всех языков, диалектов, коротких образцов или смешанной речи.

### 2. Возможности

- Определение языка речи из аудиофайла.
- Запись речи через микрофон браузера.
- Отображение названия и кода языка.
- Отображение вероятности модели Whisper и распознанного текста.
- Определение языка письменного текста с несколькими кандидатами.
- Локальная обработка после загрузки моделей.
- Кэширование загруженных моделей.
- Тёмный интерфейс SoroushTechCraft с изумрудными акцентами.
- Автоматические проверки кода и тесты на Python 3.10, 3.11 и 3.12.

### 3. Требования

- Python 3.10, 3.11 или 3.12.
- Подключение к интернету для первой загрузки моделей.
- Для небольших речевых моделей рекомендуется начать с 4 ГБ RAM; крупным моделям требуется больше памяти.
- CUDA и совместимая видеокарта NVIDIA необязательны; поддерживается CPU.

### 4. Установка в Windows

1. Установите Python с [официального сайта](https://www.python.org/downloads/) и включите **Add Python to PATH**.
2. Установите Git с [официального сайта](https://git-scm.com/downloads).
3. Откройте PowerShell и загрузите репозиторий:

```powershell
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
```

4. Создайте виртуальное окружение:

```powershell
py -3.11 -m venv .venv
```

5. Активируйте его:

```powershell
.\.venv\Scripts\Activate.ps1
```

6. Установите зависимости:

```powershell
python -m pip install --upgrade pip
pip install -e ".[app]"
```

7. Запустите приложение:

```powershell
streamlit run app.py
```

8. Откройте локальный адрес Streamlit, обычно `http://localhost:8501`.
9. Для записи речи разрешите браузеру доступ к микрофону.
10. При первом запуске будут загружены модели Whisper и FastText.

### 5. Установка в macOS и Linux

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[app]"
streamlit run app.py
```

### 6. Использование

**Распознавание речи**

1. Откройте вкладку **Speech detection**.
2. Выберите запись с микрофона или загрузку аудиофайла.
3. Запишите чёткий образец или выберите аудиофайл.
4. Нажмите **Detect spoken language**.
5. Просмотрите язык, код языка, оценку модели и транскрипцию.

**Распознавание текста**

1. Откройте вкладку **Text detection**.
2. Введите или вставьте текст.
3. Выберите число языковых кандидатов.
4. Нажмите **Detect text language**.
5. Просмотрите кандидатов и оценки FastText.

### 7. Настройки

| Переменная | По умолчанию | Назначение |
|---|---|---|
| `WHISPER_MODEL_SIZE` | `small` | Размер модели: `tiny`, `base`, `small`, `medium`, `large-v3` |
| `WHISPER_DEVICE` | `auto` | Устройство: `auto`, `cpu` или `cuda` |
| `WHISPER_COMPUTE_TYPE` | `int8` | Тип вычислений faster-whisper |
| `FASTTEXT_MODEL_PATH` | `models/lid.176.ftz` | Путь к модели FastText |

### 8. Структура проекта

```text
SoroushTechCraft-Language-Detector/
├── .github/workflows/ci.yml
├── .streamlit/config.toml
├── models/                         # Загруженные модели, не хранятся в Git
├── src/language_detector/
│   ├── __init__.py
│   ├── audio.py                    # Определение языка речи
│   ├── common.py                   # Общие функции
│   └── text.py                     # Определение языка текста
├── tests/
│   ├── test_audio.py
│   ├── test_common.py
│   └── test_text.py
├── app.py
├── pyproject.toml
├── requirements.txt
├── ROADMAP.md
├── README.md
└── LICENSE
```

### 9. Тестирование

Установите инструменты разработки и запустите проверки:

```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

GitHub Actions автоматически выполняет проверки на Python 3.10, 3.11 и 3.12.

### 10. Конфиденциальность

Обработка выполняется локально на компьютере или сервере, где запущено приложение. Для загрузки моделей требуется интернет. При удалённом размещении загруженные аудиофайлы и текст передаются на сервер, на котором работает приложение.

### 11. План развития

Подробные выполненные этапы, будущие задачи и пути файлов приведены в **[ROADMAP.md](ROADMAP.md)**.

### 12. Лицензия и бренд

Исходный код распространяется по лицензии **MIT**, правообладатель — **SoroushTechCraft**. Лицензия MIT не предоставляет права использовать название, логотип и другие обозначения SoroushTechCraft в качестве товарного знака или фирменных материалов. Сторонние библиотеки и модели регулируются собственными лицензиями и условиями.

---


### Additional speech engine: VoxLingua107

An optional SpeechBrain ECAPA-TDNN model adds a second speech-identification route with 107 documented language classes. Install it with `pip install -e ".[low-resource]"`. Select **VoxLingua107** in the Streamlit speech-engine selector or submit `engine=voxlingua107` to the REST audio endpoint. This model is a closed-set classifier and can still perform poorly on some low-resource languages, accents and recording conditions; its score is not a calibrated accuracy estimate. See the [official model card](https://huggingface.co/speechbrain/lang-id-voxlingua107-ecapa).


## Acknowledgements

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
- [FastText language identification](https://fasttext.cc/docs/en/language-identification.html)
- [Streamlit](https://streamlit.io/)


---

## v0.3.0 development capabilities

### English

- **Transcript-segment language estimates:** Whisper transcript segments are individually classified with FastText. Segment timestamps are retained; short segments are labelled `und`. This is a transcript-based heuristic, not acoustic word-level language recognition.
- **Model coverage notes:** `docs/language-support.md` describes the separate FastText and Whisper coverage constraints and a reproducible low-resource evaluation strategy.
- **REST API:** install with `pip install -e ".[api]"`, then run `uvicorn language_detector.api:app --host 127.0.0.1 --port 8000`. Open `/docs` for interactive API documentation.
- **Desktop client:** install with `pip install -e ".[desktop]"`, then run `python desktop/main.py`.
- **Scientific evaluation:** use `python evaluation/benchmark.py predictions.csv --output report.json` with a human-labelled CSV containing `gold` and `predicted` columns. No benchmark accuracy is claimed until real labelled data has been evaluated.

### فارسی

- **تحلیل تغییر زبان در قطعه‌های مکالمه:** متن پیاده‌سازی‌شده هر قطعه صوتی با FastText بررسی می‌شود و زمان شروع و پایان حفظ می‌شود. قطعه‌های کوتاه با برچسب `und` مشخص می‌شوند. این روش مبتنی بر متن پیاده‌سازی‌شده است و تشخیص آکوستیکی زبان در سطح کلمه محسوب نمی‌شود.
- **پوشش زبان‌ها:** فایل `docs/language-support.md` تفاوت پوشش مدل‌های Whisper و FastText و روش ارزیابی زبان‌های کم‌منبع را توضیح می‌دهد.
- **API:** با نصب `pip install -e ".[api]"` و اجرای `uvicorn language_detector.api:app --host 127.0.0.1 --port 8000` سرویس اجرا می‌شود. مستندات تعاملی در مسیر `/docs` قرار دارد.
- **نسخه دسکتاپ:** وابستگی‌ها را با `pip install -e ".[desktop]"` نصب و برنامه را با `python desktop/main.py` اجرا کنید.
- **ارزیابی علمی:** اسکریپت `evaluation/benchmark.py` معیارهای Accuracy، Macro-F1، یادآوری هر زبان و خطاهای طبقه‌بندی را از داده برچسب‌گذاری‌شده محاسبه می‌کند. تا پیش از اجرای آزمایش روی داده واقعی، هیچ درصد دقتی ادعا نمی‌شود.

### Русский

- **Анализ смены языка по сегментам:** каждый сегмент транскрипции Whisper отдельно классифицируется FastText; сохраняются временные метки. Слишком короткие сегменты получают метку `und`. Это эвристика на основе текста, а не акустическое распознавание языка на уровне слов.
- **Покрытие языков:** документ `docs/language-support.md` описывает различия между моделями Whisper и FastText и протокол оценки языков с малым объёмом ресурсов.
- **REST API:** установите `pip install -e ".[api]"` и запустите `uvicorn language_detector.api:app --host 127.0.0.1 --port 8000`. Интерактивная документация доступна по адресу `/docs`.
- **Настольное приложение:** установите `pip install -e ".[desktop]"` и выполните `python desktop/main.py`.
- **Научная оценка:** `evaluation/benchmark.py` рассчитывает Accuracy, Macro-F1, полноту по языкам и ошибки классификации на размеченных данных. До экспериментов на реальных размеченных корпусах точность не заявляется.



### Research benchmark and acoustic language changes

Install the research dependencies and optional speech model:

```bash
pip install -e ".[app,low-resource,evaluation,dev]"
python evaluation/prepare_fleurs.py --languages fa_ir en_us am_et ha_ng --per-split 200
python evaluation/run_models.py data/fleurs/manifest.csv --whisper-size small
python evaluation/compare_models.py reports/predictions.csv --output reports/comparison.json
```

The benchmark uses a pinned FLEURS revision, validation/test splits, per-language metrics, bootstrap confidence intervals and paired exact McNemar tests with Holm correction. FastText on FLEURS reference transcripts is a text-only comparison; FastText on Whisper transcripts is a cascade, not an audio-only model.

The optional acoustic language-change mode classifies overlapping raw-audio windows with VoxLingua107. The repository also contains a controlled utterance-concatenation stress test. It is not a substitute for naturally occurring within-sentence code-switch recordings annotated by humans. No empirical accuracy claim is published until the benchmark workflow has completed and its artifact has been reviewed.

See [dataset register](evaluation/DATASETS.md), [evaluation protocol](evaluation/README.md), and [release gates](docs/RELEASE-GATES.md).
