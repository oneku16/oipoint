"""Guide domain entities."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class GuideCategory(StrEnum):
    VISA = "visa"
    TRANSPORT = "transport"
    FOOD = "food"
    SAFETY = "safety"
    ROUTES = "routes"


@dataclass(slots=True)
class GuideArticle:
    id: UUID
    country: str
    city: str | None
    category: GuideCategory
    title: str
    content: str
    last_updated: datetime
    author_id: UUID | None
