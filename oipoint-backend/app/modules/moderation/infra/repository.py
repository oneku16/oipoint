"""Moderation repository."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.moderation.domain.entities import Report, ReportStatus, ReportTarget
from app.modules.moderation.infra.models import ReportModel


def _to_entity(m: ReportModel) -> Report:
    return Report(
        id=m.id,
        target_type=ReportTarget(m.target_type),
        target_id=m.target_id,
        reporter_id=m.reporter_id,
        reason=m.reason,
        status=ReportStatus(m.status),
        created_at=m.created_at,
        resolved_at=m.resolved_at,
        resolver_id=m.resolver_id,
    )


class ModerationRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def add_report(self, report: Report) -> Report:
        m = ReportModel(
            id=report.id,
            target_type=report.target_type.value,
            target_id=report.target_id,
            reporter_id=report.reporter_id,
            reason=report.reason,
            status=report.status.value,
        )
        self.s.add(m)
        self.s.flush()
        return _to_entity(m)

    def list_reports(
        self, *, status: ReportStatus | None = None, limit: int = 100
    ) -> list[Report]:
        stmt = select(ReportModel)
        if status:
            stmt = stmt.where(ReportModel.status == status.value)
        stmt = stmt.order_by(ReportModel.created_at.desc()).limit(limit)
        return [_to_entity(m) for m in self.s.scalars(stmt).all()]

    def get_report(self, report_id: UUID) -> Report | None:
        m = self.s.get(ReportModel, report_id)
        return _to_entity(m) if m else None

    def resolve(
        self, report_id: UUID, *, resolver_id: UUID, status: ReportStatus
    ) -> Report | None:
        m = self.s.get(ReportModel, report_id)
        if not m:
            return None
        m.status = status.value
        m.resolved_at = datetime.now(UTC)
        m.resolver_id = resolver_id
        self.s.flush()
        return _to_entity(m)
