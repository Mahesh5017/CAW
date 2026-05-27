from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, HttpUrl, validator


class LinkCreate(BaseModel):
    long_url: HttpUrl
    expires_at: Optional[datetime] = None
    tags: Optional[List[str]] = None

    @validator("tags", pre=True, always=True)
    def tags_to_string(cls, value):
        if value is None:
            return None
        if not isinstance(value, list):
            raise ValueError("tags must be a list of strings")
        if len(value) > 10:
            raise ValueError("tags can include at most 10 entries")
        if any(len(tag) > 32 for tag in value):
            raise ValueError("each tag must be at most 32 characters")
        return value

    @validator("long_url", pre=True)
    def normalize_url(cls, value: str):
        if isinstance(value, str):
            value = value.strip()
            if any(ord(ch) < 32 for ch in value):
                raise ValueError("long_url must not contain control characters")
        return value


class LinkResponse(BaseModel):
    id: int
    code: str
    short_url: HttpUrl
    long_url: HttpUrl
    created_at: datetime
    expires_at: Optional[datetime] = None
    tags: Optional[List[str]] = None

    class Config:
        from_attributes = True

    @validator("tags", pre=True)
    def parse_tags(cls, value):
        if value is None:
            return None
        if isinstance(value, str):
            return [tag for tag in value.split(",") if tag]
        return value
