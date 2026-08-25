import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import models, schemas
from .config import settings

ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


def generate_key(db: Session, length: int | None = None) -> str:
    length = length or settings.key_length
    while True:
        key = "".join(secrets.choice(ALPHABET) for _ in range(length))
        if not get_by_key(db, key):
            return key


def create_url(db: Session, data: schemas.URLCreate) -> models.URL:
    if data.custom_key:
        if db.scalar(select(models.URL).where(models.URL.key == data.custom_key)):
            raise ValueError(f"custom key '{data.custom_key}' is already taken")
        key = data.custom_key
    else:
        key = generate_key(db)
    url = models.URL(key=key, target_url=str(data.target_url))
    db.add(url)
    db.commit()
    db.refresh(url)
    return url


def get_by_key(db: Session, key: str) -> models.URL | None:
    return db.scalar(select(models.URL).where(models.URL.key == key))


def deactivate(db: Session, url: models.URL) -> models.URL:
    url.is_active = False
    db.commit()
    db.refresh(url)
    return url


def record_click(db: Session, url: models.URL, request_headers: dict) -> None:
    ip = (request_headers.get("x-forwarded-for") or "").split(",")[0].strip()
    visitor_hash = hashlib.sha256(
        f"{settings.salt}{ip}{request_headers.get('user-agent', '')}".encode()
    ).hexdigest()
    click = models.Click(
        url_id=url.id,
        visitor_hash=visitor_hash,
        user_agent=request_headers.get("user-agent"),
        referer=request_headers.get("referer"),
    )
    db.add(click)
    db.commit()


def get_stats(db: Session, url: models.URL) -> dict:
    total_clicks = db.scalar(
        select(func.count(models.Click.id)).where(models.Click.url_id == url.id)
    ) or 0
    unique_visitors = db.scalar(
        select(func.count(func.distinct(models.Click.visitor_hash))).where(
            models.Click.url_id == url.id
        )
    ) or 0
    last_click_at = db.scalar(
        select(models.Click.clicked_at)
        .where(models.Click.url_id == url.id)
        .order_by(models.Click.clicked_at.desc())
        .limit(1)
    )
    return {
        "key": url.key,
        "target_url": url.target_url,
        "total_clicks": total_clicks,
        "unique_visitors": unique_visitors,
        "last_click_at": last_click_at,
    }


def list_urls(db: Session, offset: int = 0, limit: int = 50) -> list[models.URL]:
    stmt = (
        select(models.URL)
        .where(models.URL.is_active.is_(True))
        .order_by(models.URL.created_at.desc())
        .offset(offset)
        .limit(min(limit, 100))
    )
    return list(db.scalars(stmt))


def cleanup_expired(db: Session, days: int = 365) -> int:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    result = db.execute(
        select(models.URL).where(models.URL.created_at < cutoff)
    ).scalars()
    count = 0
    for url in result:
        db.delete(url)
        count += 1
    db.commit()
    return count
