# تشخیص زبان SoroushTechCraft

[English](README.md) · [فارسی](README.fa.md) · [Русский](README.ru.md)

ابزار Python برای تشخیص چندزبانه؛ تشخیص گفتار از فایل یا میکروفون مسیر اصلی و تشخیص زبان متن قابلیت مکمل است.

## موتورهای تشخیص
- گفتار: Whisper از طریق faster-whisper؛ دقت وابسته به زبان و کیفیت ضبط است.
- گفتار اختیاری: VoxLingua107 برای طبقه‌بندی پنجره‌ای در مجموعه بسته ۱۰۷ زبانی.
- متن: FastText با ۱۷۶ برچسب زبانی.

این پوشش به معنی پشتیبانی از همه زبان‌ها و گویش‌ها نیست. تشخیص زبان غالب صوت، برچسب‌گذاری کلمه‌به‌کلمه یا تشخیص قطعی تغییر زبان در مکالمه محسوب نمی‌شود.

## قابلیت‌ها
تشخیص از فایل و میکروفون؛ نمایش نام و کد زبان، احتمال مدل و رونوشت؛ تشخیص زبان متن؛ API مبتنی بر FastAPI و رابط دسکتاپ PySide6؛ ارزیابی با FLEURS؛ اجرای محلی پس از دریافت مدل‌ها.

## نصب سریع
نیازمند Python 3.10 تا 3.12:
```bash
git clone https://github.com/soroushtechcraft/SoroushTechCraft-Language-Detector.git
cd SoroushTechCraft-Language-Detector
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[app]"
streamlit run app.py
```
در نخستین اجرا مدل‌ها دریافت می‌شوند؛ پس از دانلود، استنتاج می‌تواند محلی باشد.

## آزمون
```bash
pip install -e ".[dev]"
ruff check app.py src tests
pytest
```

صوت و متن ممکن است اطلاعات شخصی داشته باشند. در استقرار راه‌دور، داده به میزبان ارسال می‌شود. داده را بی‌دلیل نگهداری نکنید و مجوز مدل‌ها و دیتاست‌های ثالث را بررسی کنید. مجوز کد MIT است؛ [LICENSE](LICENSE) و [SECURITY.md](SECURITY.md).