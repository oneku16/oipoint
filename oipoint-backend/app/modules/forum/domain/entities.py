"""Forum domain entities."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class VoteTarget(StrEnum):
    THREAD = "thread"
    ANSWER = "answer"


@dataclass(slots=True)
class Tag:
    id: int | None
    slug: str
    label: str


@dataclass(slots=True)
class Thread:
    id: UUID
    title: str
    body: str
    country: str | None
    city: str | None
    author_id: UUID
    created_at: datetime
    tags: list[Tag] = field(default_factory=list)
    upvotes: int = 0
    answer_count: int = 0
    has_accepted_answer: bool = False


@dataclass(slots=True)
class Answer:
    id: UUID
    thread_id: UUID
    author_id: UUID
    body: str
    is_accepted: bool
    created_at: datetime
    upvotes: int = 0
