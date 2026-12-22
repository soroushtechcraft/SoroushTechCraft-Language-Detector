# تشخیص زبان SoroushTechCraft

[English](README.md) · [فارسی](README.fa.md) · [Русский](README.ru.md)

ابزار Python برای تشخیص چندزبانه؛ تشخیص گفتار از فایل صوتی یا میکروفون مسیر اصلی است و تشخیص زبان متن قابلیت مکمل محسوب می‌شود.

## موتورهای تشخیص
- گفتار: Whisper از طریق faster-whisper؛ دقت به زبان و کیفیت ضبط وابسته است.
- گفتار اختیاری: VoxLingua107 برای شناسایی پنجره‌ای در مجموعه بسته ۱۰۷ زبانی.
- متن: FastText با ۱۷۶ برچسب زبانی.

تعداد برچسب‌ها به معنی پوشش همه زبان‌ها و گویش‌ها نیست. تشخیص زبان غالب صوت، برچسب‌گذاری کلمه‌به‌کلمه یا تشخیص قطعی تغییر زبان در مکالمه نیست.

## قابلیت‌ها
تشخیص از فایل و میکروفون؛ نمایش نام و کد زبان، احتمال مدل و رونوشت؛ تشخیص زبان متن؛ API مبتنی بر FastAPI و رابط دسکتاپ PySide6؛ ارزیابی با FLEURS و مقایسه آماری؛ اجرای محلی پس از دانلود مدل‌ها.

## نصب سریع
نیازمند Python 3.10 تا 3.12:

```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[app]"
streamlit run app.py
```

در نخستین اجرا مدل‌ها دریافت می‌شوند؛ پس از دانلود، استنتاج می‌تواند محلی باشد.

## آزمون و توسعه
```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

## حریم خصوصی
صوت و متن ممکن است اطلاعات شخصی داشته باشند. در استقرار راه‌دور، داده به میزبان ارسال می‌شود. داده را بی‌دلیل نگهداری نکنید و مجوز مدل‌ها و دیتاست‌های ثالث را جداگانه بررسی کنید.

## مجوز
کد تحت MIT با اطلاعیه مستقل برند منتشر می‌شود؛ [LICENSE](LICENSE) و سیاست امنیتی [SECURITY.md](SECURITY.md) را ببینید.