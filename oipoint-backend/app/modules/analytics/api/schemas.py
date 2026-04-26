from __future__ import annotations

from pydantic import BaseModel


class OverviewOut(BaseModel):
    total_users: int
    total_places: int
    total_services: int
    total_threads: int
    total_answers: int


class ActivityOut(BaseModel):
    active_users_7d: int
    new_users_7d: int
    new_listings_7d: int


class LocationRowOut(BaseModel):
    country: str
    city: str | None
    listings: int
    views: int


class ServiceRowOut(BaseModel):
    id: str
    name: str
    country: str
    city: str | None
    type: str
    views: int
    contacts: int


class ForumTrendingTagOut(BaseModel):
    tag: str
    threads: int


class ForumThreadRowOut(BaseModel):
    id: str
    title: str
    country: str | None
    city: str | None
    answers_7d: int


class GuideRowOut(BaseModel):
    user_id: str
    name: str
    reputation_score: int
    answers: int
    accepted_answers: int

