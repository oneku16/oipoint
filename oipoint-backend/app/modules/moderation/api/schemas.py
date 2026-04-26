"""Moderation schemas."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


class ReportCreateIn(BaseModel):
    target_type: Literal["thread", "answer", "review", "business"]
    target_id: UUID
    reason: str = Field(min_length=5, max_length=2000)


class ReportOut(BaseModel):
    id: UUID
    target_type: str
    target_id: UUID
    reporter_id: UUID
    reason: str
    status: str
    created_at: datetime
    resolved_at: datetime | None
    resolver_id: UUID | None


class ResolveReportIn(BaseModel):
    status: Literal["resolved", "dismissed"]
