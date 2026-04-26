"""Moderation use cases."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core.errors import APIError
from app.modules.moderation.domain.entities import Report, ReportStatus, ReportTarget
from app.modules.moderation.infra.repository import ModerationRepository


def file_report(
    *,
    repo: ModerationRepository,
    reporter_id: UUID,
    target_type: ReportTarget,
    target_id: UUID,
    reason: str,
) -> Report:
    reason = reason.strip()
    if len(reason) < 5:
        raise APIError("reason_too_short", "Reason must be at least 5 characters", 400)
    return repo.add_report(
        Report(
            id=uuid4(),
            target_type=target_type,
            target_id=target_id,
            reporter_id=reporter_id,
            reason=reason,
            status=ReportStatus.OPEN,
            created_at=datetime.now(UTC),
            resolved_at=None,
            resolver_id=None,
        )
    )


def resolve_report(
    *,
    repo: ModerationRepository,
    report_id: UUID,
    resolver_id: UUID,
    status: ReportStatus,
) -> Report:
    if status == ReportStatus.OPEN:
        raise APIError("invalid_status", "Resolution must be 'resolved' or 'dismissed'", 400)
    report = repo.resolve(report_id, resolver_id=resolver_id, status=status)
    if not report:
        raise APIError("report_not_found", "Report not found", 404)
    return report
