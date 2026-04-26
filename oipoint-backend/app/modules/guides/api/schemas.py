from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class GuideProfileUpsertIn(BaseModel):
    display_name: str = Field(min_length=2, max_length=200)
    country_base: str = Field(min_length=2, max_length=2)
    cities: str = Field(default="", max_length=400)
    languages: str = Field(default="", max_length=200)
    regions: str = Field(default="", max_length=400)
    years_of_experience: int | None = Field(default=None, ge=0, le=80)
    experience_items: str = Field(default="", max_length=2000)
    certificates: str = Field(default="", max_length=2000)
    bio: str = Field(min_length=20, max_length=4000)
    contact_links: str = Field(default="", max_length=2000)
    contact_whatsapp: str = Field(default="", max_length=64)
    contact_phone: str = Field(default="", max_length=64)


class GuideProfileOut(BaseModel):
    user_id: UUID
    display_name: str
    country_base: str
    cities: str
    languages: str
    regions: str
    years_of_experience: int | None
    experience_items: str
    certificates: str
    bio: str
    contact_links: str
    contact_whatsapp: str
    contact_phone: str
    verification_status: str
    verified: bool
    created_at: datetime
    updated_at: datetime


class GuideListItemOut(BaseModel):
    user_id: UUID
    name: str
    role: str
    reputation_score: int
    verified: bool
    trusted: bool
    country_base: str
    cities: str
    languages: str


class GuideDetailOut(BaseModel):
    user_id: UUID
    name: str
    role: str
    reputation_score: int
    verified: bool
    trusted: bool
    profile: GuideProfileOut

