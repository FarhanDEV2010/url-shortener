# 🔗 URL Shortener API

English | [فارسی](README.fa.md)

[![CI](https://github.com/FarhanDEV2010/url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/FarhanDEV2010/url-shortener/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110%2B-009688)
![License](https://img.shields.io/badge/license-MIT-green)

A production-ready URL shortening service with click analytics, built with **FastAPI**, **SQLAlchemy 2.0** and **pytest**.

## ✨ Features

- Create short URLs (auto-generated or custom keys)
- Redirect with full click tracking
- Analytics: total clicks, unique visitors, last click timestamp
- Visitor fingerprinting via privacy-safe SHA-256 hashing (no raw IPs stored)
- In-memory sliding-window rate limiting (configurable via env)
- Activate/deactivate short links
- Auto-generated interactive API docs (Swagger UI & ReDoc)
- Fully tested — unit & integration tests with pytest
- Dockerized for one-command deployment
- 12-factor configuration via environment variables

## 🚀 Quick Start

### Local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://localhost:8000/docs for the interactive API documentation.

### Docker

```bash
docker compose up --build
```

## 📖 API Overview

| Method | Endpoint            | Description                    |
| ------ | ------------------- | ------------------------------ |
| POST   | `/api/urls`         | Create a short URL             |
| GET    | `/api/urls`         | List active short URLs         |
| GET    | `/api/urls/{key}`   | Get details of a short URL     |
| DELETE | `/api/urls/{key}`   | Deactivate a short URL         |
| GET    | `/{key}`            | Redirect to the target URL     |
| GET    | `/api/stats/{key}`  | Click analytics for a key      |
| GET    | `/health`           | Health check                   |

### Example

```bash
curl -X POST http://localhost:8000/api/urls \
  -H "Content-Type: application/json" \
  -d '{"target_url": "https://github.com", "custom_key": "gh"}'

curl http://localhost:8000/api/stats/gh
# {"key": "gh", "total_clicks": 42, "unique_visitors": 17, ...}
```

Follow a short link and watch the redirect in action:

```bash
curl -i http://localhost:8000/gh | head -n 3
# HTTP/1.1 307 Temporary Redirect
# location: https://github.com
```

## 🧭 Roadmap

- [x] Click analytics (total, unique visitors)
- [x] Rate limiting with sliding window
- [ ] Redis-backed rate limiter for horizontal scaling
- [ ] Expiration dates for short links

## 🧪 Running Tests

```bash
pytest -v
```

## ⚙️ Configuration

All settings can be overridden with environment variables (prefix `APP_`):

| Variable            | Default                  |
| ------------------- | ------------------------ |
| `APP_DATABASE_URL`  | `sqlite:///./urls.db`    |
| `APP_BASE_URL`      | `http://localhost:8000`  |
| `APP_KEY_LENGTH`    | `6`                      |
| `APP_SALT`          | `change-me-in-production`|

Works with any SQLAlchemy-supported database — switch to PostgreSQL by changing `APP_DATABASE_URL`.

## 🏗️ Project Structure

```
url-shortener/
├── app/
│   ├── main.py          # FastAPI application factory
│   ├── config.py        # Pydantic settings (12-factor)
│   ├── database.py      # SQLAlchemy engine & session
│   ├── models.py        # ORM models (URL, Click)
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # Business logic layer
│   └── routers/         # API route handlers
├── tests/               # Integration test suite
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## 🔒 Design Notes

- **Privacy**: visitor identities are stored as salted SHA-256 hashes; raw IPs are never persisted.
- **Security**: cryptographically secure random keys (`secrets` module), strict input validation via Pydantic.
- **Scalability**: stateless API design; swapping SQLite for PostgreSQL requires zero code changes.

## :page_facing_up: License

This project is licensed under the [MIT](LICENSE) license.

