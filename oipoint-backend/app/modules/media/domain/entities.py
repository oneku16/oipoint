from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True)
class Media:
    id: UUID
    owner_user_id: UUID
    entity_type: str
    entity_id: UUID | None
    media_type: str  # image | video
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

