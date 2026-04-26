"""Moderation domain entities."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class ReportTarget(StrEnum):
    THREAD = "thread"
    ANSWER = "answer"
    REVIEW = "review"
    BUSINESS = "business"


class ReportStatus(StrEnum):
    OPEN = "open"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


@dataclass(slots=True)
class Report:
    id: UUID
    target_type: ReportTarget
    target_id: UUID
    reporter_id: UUID
    reason: str
    status: ReportStatus
    created_at: datetime
    resolved_at: datetime | None
    resolver_id: UUID | None
