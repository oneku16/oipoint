"""Reputation domain entities."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(slots=True, frozen=True)
class Badge:
    id: int | None
    code: str
    label: str
    description: str
    threshold: int


@dataclass(slots=True)
class UserBadge:
    user_id: UUID
    badge_code: str
    awarded_at: datetime
