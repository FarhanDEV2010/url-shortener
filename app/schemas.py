from datetime import datetime
from typing import Optional

from pydantic import BaseModel, HttpUrl, field_validator


class URLCreate(BaseModel):
    target_url: HttpUrl
    custom_key: Optional[str] = None

    @field_validator("custom_key")
    @classmethod
    def validate_custom_key(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not (3 <= len(v) <= 32) or not v.replace("-", "").replace("_", "").isalnum():
            raise ValueError(
                "custom key must be 3-32 chars, letters/digits/dash/underscore only"
            )
        return v


class URLInfo(BaseModel):
    key: str
    target_url: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class StatsResponse(BaseModel):
    key: str
    target_url: str
    total_clicks: int
    unique_visitors: int
    last_click_at: Optional[datetime] = None
