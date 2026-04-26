"""Guide schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class GuideArticleOut(BaseModel):
    id: UUID
    country: str
    city: str | None
    category: str
    title: str
    content: str
    last_updated: datetime
    author_id: UUID | None
