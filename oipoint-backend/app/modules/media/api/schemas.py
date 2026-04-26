from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


EntityType = Literal[
    "user_avatar",
    "guide_profile",
    "catalog_item",
    "forum_thread",
    "forum_answer",
    "review",
]


class MediaOut(BaseModel):
    id: UUID
    owner_user_id: UUID
    entity_type: EntityType
    entity_id: UUID | None
    media_type: Literal["image", "video"]
    public_id: str
    secure_url: str
    thumbnail_url: str | None
    original_filename: str | None
    format: str
    width: int | None
    height: int | None
    duration: float | None
    bytes: int
    alt_text: str | None
    caption: str | None
    sort_order: int
    created_at: datetime
    updated_at: datetime


class MediaListOut(BaseModel):
    items: list[MediaOut]


class MediaUploadResponseOut(BaseModel):
    id: UUID
    media_type: Literal["image", "video"]
    secure_url: str
    thumbnail_url: str | None
    public_id: str
    entity_type: EntityType
    entity_id: UUID | None

