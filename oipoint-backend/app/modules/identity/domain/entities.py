"""Identity domain entities. Plain dataclasses, framework-agnostic."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class Role(StrEnum):
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"
    GUIDE = "guide"


@dataclass(slots=True)
class User:
    id: UUID
    email: str
    name: str
    role: Role
    password_hash: str
    reputation_score: int
    avatar_url: str | None
    created_at: datetime


@dataclass(slots=True)
class RefreshToken:
    id: UUID
    user_id: UUID
    token_hash: str
    expires_at: datetime
    revoked_at: datetime | None
