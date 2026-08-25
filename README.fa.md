# 🔗 کوتاه‌کننده لینک — API

[English](README.md) | فارسی

[![CI](https://github.com/FarhanDEV2010/url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/FarhanDEV2010/url-shortener/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688)
![License](https://img.shields.io/badge/license-MIT-green)

سرویس کوتاه‌کننده لینک آماده تولید (Production-ready) به‌همراه تحلیل کلیک‌ها، ساخته‌شده با **FastAPI**، **SQLAlchemy 2.0** و **pytest**.

## ✨ امکانات

- ساخت لینک کوتاه (کلید خودکار یا دلخواه)
- ریدایرکت همراه با ثبت کامل آمار کلیک
- تحلیل‌ها: تعداد کل کلیک، بازدیدکننده یکتا، زمان آخرین کلیک
- شناسایی بازدیدکننده با هش SHA-256 ایمن (هیچ IP خامی ذخیره نمی‌شود)
- محدودسازی نرخ درخواست (Rate Limiting) با پنجره لغزان و قابل تنظیم از طریق متغیرهای محیطی
- فعال/غیرفعال‌سازی لینک‌های کوتاه
- مستندات تعاملی خودکار (Swagger UI و ReDoc)
- تست کامل — تست‌های واحد و یکپارچه با pytest
- داکرایز شده برای استقرار با یک دستور
- پیکربندی ۱۲فاکتوری از طریق متغیرهای محیطی

## 🚀 شروع سریع

### اجرای محلی

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

برای مستندات تعاملی API به آدرس http://localhost:8000/docs بروید.

### داکر

```bash
docker compose up --build
```

## 📖 نگاهی به API

| متد | مسیر | توضیح |
| --- | ---- | ----- |
| POST | `/api/urls` | ساخت لینک کوتاه جدید |
| GET | `/api/urls` | لیست لینک‌های کوتاه فعال |
| GET | `/api/urls/{key}` | جزئیات یک لینک کوتاه |
| DELETE | `/api/urls/{key}` | غیرفعال‌سازی لینک کوتاه |
| GET | `/{key}` | ریدایرکت به آدرس اصلی |
| GET | `/api/stats/{key}` | تحلیل کلیک‌های یک کلید |
| GET | `/health` | بررسی سلامت سرویس |

### نمونه

```bash
curl -X POST http://localhost:8000/api/urls \
  -H "Content-Type: application/json" \
  -d '{"target_url": "https://github.com", "custom_key": "gh"}'

curl http://localhost:8000/api/stats/gh
# {"key": "gh", "total_clicks": 42, "unique_visitors": 17, ...}
```

## 🧪 اجرای تست‌ها

```bash
pytest -v
```

## ⚙️ پیکربندی

همه تنظیمات با متغیرهای محیطی (پیشوند `APP_`) قابل تغییرند:

| متغیر | مقدار پیش‌فرض |
| ----- | -------------- |
| `APP_DATABASE_URL` | `sqlite:///./urls.db` |
| `APP_BASE_URL` | `http://localhost:8000` |
| `APP_KEY_LENGTH` | `6` |
| `APP_SALT` | `change-me-in-production` |

با هر دیتابیسی که SQLAlchemy پشتیبانی می‌کند کار می‌کند — برای مهاجرت به PostgreSQL فقط کافیست `APP_DATABASE_URL` را تغییر دهید؛ بدون هیچ تغییری در کد.

## 🏗️ ساختار پروژه

```
url-shortener/
├── app/
│   ├── main.py          # اپلیکیشن FastAPI
│   ├── config.py        # تنظیمات Pydantic (۱۲فاکتور)
│   ├── database.py      # موتور و نشست SQLAlchemy
│   ├── models.py        # مدل‌های ORM (URL، Click)
│   ├── schemas.py       # اسکیماهای ورودی/خروجی Pydantic
│   ├── crud.py          # لایه منطق کسب‌وکار
│   └── routers/         # هندلرهای مسیرهای API
├── tests/               # مجموعه تست‌های یکپارچه
├── .github/workflows/   # CI خودکار (تست + داکر)
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 🔒 نکات طراحی

- **حریم خصوصی**: هویت بازدیدکنندگان به‌صورت هش SHA-256 با salt ذخیره می‌شود؛ IP خام هرگز ذخیره نمی‌شود.
- **امنیت**: کلیدهای تصادفی امن رمزنگارانه (ماژول `secrets`)، اعتبارسنجی دقیق ورودی‌ها با Pydantic.
- **مقیاس‌پذیری**: طراحی Stateless؛ جایگزینی SQLite با PostgreSQL بدون تغییر کد انجام می‌شود.

## 📄 لایسنس

این پروژه تحت لایسنس [MIT](LICENSE) منتشر شده است.
