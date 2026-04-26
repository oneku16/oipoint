"""Reputation/profile schemas."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class BadgeOut(BaseModel):
    code: str
    label: str
    description: str
    threshold: int


class ProfileContributionStats(BaseModel):
    threads: int
    answers: int
    reviews: int
    accepted_answers: int


class ProfileOut(BaseModel):
    id: UUID
    name: str
    role: str
    reputation_score: int
    created_at: datetime
    badges: list[BadgeOut]
    stats: ProfileContributionStats
