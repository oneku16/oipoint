"""Search schemas."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class SearchHitOut(BaseModel):
    kind: str
    id: UUID
    title: str
    snippet: str
    score: float
    country: str | None
    city: str | None
    catalog_kind: str | None = None


class SearchResultOut(BaseModel):
    provider: str
    query: str
    scope: str
    hits: list[SearchHitOut]
