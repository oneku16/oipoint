"""Reports + admin routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query, status

from app.core.deps import AdminUserDep, CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.catalog.infra.repository import CatalogRepository
from app.modules.forum.domain.entities import VoteTarget
from app.modules.forum.infra.repository import ForumRepository
from app.modules.moderation.api.schemas import ReportCreateIn, ReportOut, ResolveReportIn
from app.modules.moderation.application.use_cases import file_report, resolve_report
from app.modules.moderation.domain.entities import Report, ReportStatus, ReportTarget
from app.modules.moderation.infra.repository import ModerationRepository
from app.workers.queue import enqueue
from app.workers.tasks import reindex_all

router = APIRouter()
reports_router = APIRouter(prefix="/reports", tags=["moderation"])
admin_router = APIRouter(prefix="/admin", tags=["admin"])


def _report_out(r: Report) -> ReportOut:
    return ReportOut(
        id=r.id,
        target_type=r.target_type.value,
        target_id=r.target_id,
        reporter_id=r.reporter_id,
        reason=r.reason,
        status=r.status.value,
        created_at=r.created_at,
        resolved_at=r.resolved_at,
        resolver_id=r.resolver_id,
    )


@reports_router.post("", status_code=status.HTTP_201_CREATED)
def create_report(
    payload: ReportCreateIn, db: DBSession, current: CurrentUserDep
) -> dict:
    # Validate target existence to avoid polluting moderation queue with nonexistent content.
    target = ReportTarget(payload.target_type)
    if target == ReportTarget.THREAD:
        if not ForumRepository(db).get_thread(payload.target_id):
            raise APIError("thread_not_found", "Thread not found", 404)
    elif target == ReportTarget.ANSWER:
        if not ForumRepository(db).get_answer(payload.target_id):
            raise APIError("answer_not_found", "Answer not found", 404)
    elif target == ReportTarget.BUSINESS:
        if not CatalogRepository(db).get_business(payload.target_id):
            raise APIError("business_not_found", "Business not found", 404)
    elif target == ReportTarget.REVIEW:
        if not CatalogRepository(db).review_exists(payload.target_id):
            raise APIError("review_not_found", "Review not found", 404)

    repo = ModerationRepository(db)
    report = file_report(
        repo=repo,
        reporter_id=current.id,
        target_type=target,
        target_id=payload.target_id,
        reason=payload.reason,
    )
    db.commit()
    return envelope(_report_out(report).model_dump())


@admin_router.get("/reports")
def list_reports(
    db: DBSession,
    _admin: AdminUserDep,
    status: str | None = Query(default="open"),
) -> dict:
    parsed = ReportStatus(status) if status else None
    repo = ModerationRepository(db)
    return envelope([_report_out(r).model_dump() for r in repo.list_reports(status=parsed)])


@admin_router.post("/reports/{report_id}/resolve")
def resolve_report_route(
    report_id: UUID,
    payload: ResolveReportIn,
    db: DBSession,
    admin: AdminUserDep,
) -> dict:
    report = resolve_report(
        repo=ModerationRepository(db),
        report_id=report_id,
        resolver_id=admin.id,
        status=ReportStatus(payload.status),
    )
    db.commit()
    return envelope(_report_out(report).model_dump())


@admin_router.post("/businesses/{business_id}/verify")
def verify_business(business_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = CatalogRepository(db)
    if not repo.set_verified(business_id, True):
        raise APIError("business_not_found", "Business not found", 404)
    db.commit()
    business = repo.get_business(business_id)
    if business and business.created_by:
        enqueue("recalc_reputation", str(business.created_by))
    return envelope({"ok": True, "verified": True})


@admin_router.post("/businesses/{business_id}/unverify")
def unverify_business(business_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = CatalogRepository(db)
    if not repo.set_verified(business_id, False):
        raise APIError("business_not_found", "Business not found", 404)
    db.commit()
    return envelope({"ok": True, "verified": False})


@admin_router.delete("/threads/{thread_id}")
def delete_thread(thread_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = ForumRepository(db)
    answer_ids = repo.answer_ids_for_thread(thread_id)
    repo.remove_votes_for_target(VoteTarget.THREAD, thread_id)
    for aid in answer_ids:
        repo.remove_votes_for_target(VoteTarget.ANSWER, aid)
    if not repo.delete_thread(thread_id):
        raise APIError("thread_not_found", "Thread not found", 404)
    db.commit()
    return envelope({"ok": True})


@admin_router.delete("/answers/{answer_id}")
def delete_answer(answer_id: UUID, db: DBSession, admin: AdminUserDep) -> dict:
    repo = ForumRepository(db)
    repo.remove_votes_for_target(VoteTarget.ANSWER, answer_id)
    if not repo.delete_answer(answer_id):
        raise APIError("answer_not_found", "Answer not found", 404)
    db.commit()
    return envelope({"ok": True})


@admin_router.post("/search/reindex")
def admin_reindex_search(db: DBSession, admin: AdminUserDep) -> dict:
    # Synchronous reindex for MVP operations/debugging. Runs in-process.
    reindex_all()
    return envelope({"ok": True})


router.include_router(reports_router)
router.include_router(admin_router)
