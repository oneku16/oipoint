"""Forum Pydantic schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class TagOut(BaseModel):
    id: int | None
    slug: str
    label: str


class ThreadCreateIn(BaseModel):
    title: str = Field(min_length=8, max_length=200)
    body: str = Field(min_length=10, max_length=8000)
    country: Literal["kz", "kg", "uz", "tj", "tm"] | None = Field(default=None)
    city: str | None = Field(default=None, max_length=80)
    tags: list[str] = Field(default_factory=list, max_length=6)


class ThreadOut(BaseModel):
    id: UUID
    title: str
    body: str
    country: str | None
    city: str | None
    author_id: UUID
    created_at: datetime
    tags: list[TagOut]
    upvotes: int
    answer_count: int
    has_accepted_answer: bool


class AnswerCreateIn(BaseModel):
    body: str = Field(min_length=5, max_length=8000)


class AnswerOut(BaseModel):
    id: UUID
    thread_id: UUID
    author_id: UUID
    body: str
    is_accepted: bool
    created_at: datetime
    upvotes: int


class VoteIn(BaseModel):
    value: Literal[-1, 0, 1]


class ThreadDetailOut(BaseModel):
    thread: ThreadOut
    answers: list[AnswerOut]
