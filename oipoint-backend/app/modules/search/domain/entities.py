"""Search domain entities."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID


class SearchScope(StrEnum):
    ALL = "all"
    THREADS = "threads"
    GUIDE = "guide"
    CATALOG = "catalog"


@dataclass(slots=True, frozen=True)
class SearchHit:
    kind: str
    id: UUID
    title: str
    snippet: str
    score: float
    country: str | None = None
    city: str | None = None
    catalog_kind: str | None = None
