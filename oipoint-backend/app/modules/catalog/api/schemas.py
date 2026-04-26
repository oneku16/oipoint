"""Catalog Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from typing import Literal

from pydantic import BaseModel, Field


class BusinessCreateIn(BaseModel):
    catalog_kind: Literal["place", "service"]
    type: str
    name: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=20, max_length=4000)
    country: Literal["kz", "kg", "uz", "tj", "tm"]
    city: str = Field(min_length=1, max_length=80)
    address: str | None = Field(default=None, max_length=240)
    contact_phone: str | None = Field(default=None, max_length=40)
    contact_whatsapp: str | None = Field(default=None, max_length=40)
    website: str | None = Field(default=None, max_length=240)
    price_range: str | None = Field(default=None, max_length=60)
    latitude: float | None = None
    longitude: float | None = None


class BusinessOut(BaseModel):
    id: UUID
    catalog_kind: str
    type: str
    name: str
    description: str
    country: str
    city: str | None
    address: str | None
    contact_phone: str | None
    contact_whatsapp: str | None
    website: str | None
    price_range: str | None
    latitude: float | None
    longitude: float | None
    verified: bool
    verified_at: datetime | None
    created_by: UUID | None
    created_at: datetime
    rating_avg: float
    rating_count: int


class BusinessUpdateIn(BaseModel):
    type: str | None = None
    name: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, min_length=20, max_length=4000)
    country: Literal["kz", "kg", "uz", "tj", "tm"] | None = None
    city: str | None = Field(default=None, max_length=80)
    address: str | None = Field(default=None, max_length=240)
    contact_phone: str | None = Field(default=None, max_length=40)
    contact_whatsapp: str | None = Field(default=None, max_length=40)
    website: str | None = Field(default=None, max_length=240)
    price_range: str | None = Field(default=None, max_length=60)
    latitude: float | None = None
    longitude: float | None = None


class ReviewCreateIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    content: str = Field(min_length=10, max_length=4000)


class ReviewOut(BaseModel):
    id: UUID
    business_id: UUID
    user_id: UUID
    is_owner_review: bool
    rating: int
    content: str
    created_at: datetime


class BusinessDetailOut(BaseModel):
    business: BusinessOut
    reviews: list[ReviewOut]
