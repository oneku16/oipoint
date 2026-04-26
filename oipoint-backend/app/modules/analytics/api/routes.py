from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.deps import DBSession, StrictAdminDep
from app.core.responses import envelope
from app.modules.analytics.api.schemas import (
    ActivityOut,
    ForumThreadRowOut,
    ForumTrendingTagOut,
    GuideRowOut,
    LocationRowOut,
    OverviewOut,
    ServiceRowOut,
)
from app.modules.catalog.infra.models import BusinessModel
from app.modules.forum.infra.models import AnswerModel, TagModel, ThreadModel, ThreadTagModel
from app.modules.guides.infra.models import GuideProfileModel
from app.modules.identity.infra.models import UserModel

router = APIRouter(prefix="/admin/analytics", tags=["admin"])


def _since(days: int) -> datetime:
    return datetime.now(UTC) - timedelta(days=days)


@router.get("/overview")
def overview(db: DBSession, admin: StrictAdminDep) -> dict:
    total_users = int(db.scalar(select(func.count()).select_from(UserModel)) or 0)
    total_places = int(
        db.scalar(select(func.count()).select_from(BusinessModel).where(BusinessModel.catalog_kind == "place")) or 0
    )
    total_services = int(
        db.scalar(select(func.count()).select_from(BusinessModel).where(BusinessModel.catalog_kind == "service")) or 0
    )
    total_threads = int(db.scalar(select(func.count()).select_from(ThreadModel)) or 0)
    total_answers = int(db.scalar(select(func.count()).select_from(AnswerModel)) or 0)
    return envelope(
        OverviewOut(
            total_users=total_users,
            total_places=total_places,
            total_services=total_services,
            total_threads=total_threads,
            total_answers=total_answers,
        ).model_dump()
    )


@router.get("/activity")
def activity(db: DBSession, admin: StrictAdminDep) -> dict:
    since = _since(7)
    new_users_7d = int(db.scalar(select(func.count()).select_from(UserModel).where(UserModel.created_at >= since)) or 0)
    new_listings_7d = int(
        db.scalar(select(func.count()).select_from(BusinessModel).where(BusinessModel.created_at >= since)) or 0
    )

    active_user_ids = set(
        db.scalars(select(ThreadModel.author_id).where(ThreadModel.created_at >= since)).all()
    )
    active_user_ids.update(
        db.scalars(select(AnswerModel.author_id).where(AnswerModel.created_at >= since)).all()
    )
    active_user_ids.update(
        db.scalars(select(BusinessModel.created_by).where(BusinessModel.created_at >= since, BusinessModel.created_by.is_not(None))).all()  # type: ignore[arg-type]
    )
    active_users_7d = len({uid for uid in active_user_ids if uid is not None})

    return envelope(
        ActivityOut(
            active_users_7d=active_users_7d,
            new_users_7d=new_users_7d,
            new_listings_7d=new_listings_7d,
        ).model_dump()
    )


@router.get("/locations")
def locations(db: DBSession, admin: StrictAdminDep) -> dict:
    rows = db.execute(
        select(
            BusinessModel.country,
            BusinessModel.city,
            func.count(BusinessModel.id),
            func.coalesce(func.sum(BusinessModel.views_count), 0),
        )
        .group_by(BusinessModel.country, BusinessModel.city)
        .order_by(func.count(BusinessModel.id).desc())
        .limit(50)
    ).all()

    out = [
        LocationRowOut(country=c, city=city, listings=int(n), views=int(v)).model_dump()
        for (c, city, n, v) in rows
    ]
    return envelope(out)


@router.get("/services")
def services(db: DBSession, admin: StrictAdminDep) -> dict:
    rows = db.execute(
        select(
            BusinessModel.id,
            BusinessModel.name,
            BusinessModel.country,
            BusinessModel.city,
            BusinessModel.type,
            BusinessModel.views_count,
            BusinessModel.contact_clicks_count,
        )
        .where(BusinessModel.catalog_kind == "service")
        .order_by(BusinessModel.views_count.desc(), BusinessModel.contact_clicks_count.desc())
        .limit(50)
    ).all()

    out = [
        ServiceRowOut(
            id=str(bid),
            name=name,
            country=country,
            city=city,
            type=type_,
            views=int(views or 0),
            contacts=int(contacts or 0),
        ).model_dump()
        for (bid, name, country, city, type_, views, contacts) in rows
    ]
    return envelope(out)


@router.get("/forum")
def forum(db: DBSession, admin: StrictAdminDep) -> dict:
    since = _since(7)
    tag_rows = db.execute(
        select(TagModel.label, func.count(ThreadTagModel.thread_id))
        .select_from(ThreadTagModel)
        .join(TagModel, TagModel.id == ThreadTagModel.tag_id)
        .join(ThreadModel, ThreadModel.id == ThreadTagModel.thread_id)
        .where(ThreadModel.created_at >= since)
        .group_by(TagModel.label)
        .order_by(func.count(ThreadTagModel.thread_id).desc())
        .limit(20)
    ).all()

    trending = [ForumTrendingTagOut(tag=label, threads=int(n)).model_dump() for (label, n) in tag_rows]

    answer_rows = db.execute(
        select(ThreadModel.id, ThreadModel.title, ThreadModel.country, ThreadModel.city, func.count(AnswerModel.id))
        .select_from(ThreadModel)
        .join(AnswerModel, AnswerModel.thread_id == ThreadModel.id)
        .where(AnswerModel.created_at >= since)
        .group_by(ThreadModel.id, ThreadModel.title, ThreadModel.country, ThreadModel.city)
        .order_by(func.count(AnswerModel.id).desc())
        .limit(20)
    ).all()

    most_answered = [
        ForumThreadRowOut(
            id=str(tid),
            title=title,
            country=country,
            city=city,
            answers_7d=int(n),
        ).model_dump()
        for (tid, title, country, city, n) in answer_rows
    ]

    return envelope({"trending_topics_7d": trending, "most_answered_threads_7d": most_answered})


@router.get("/guides")
def guides(db: DBSession, admin: StrictAdminDep) -> dict:
    guides = db.execute(
        select(UserModel.id, UserModel.name, UserModel.reputation_score)
        .join(GuideProfileModel, GuideProfileModel.user_id == UserModel.id)
        .order_by(UserModel.reputation_score.desc())
        .limit(50)
    ).all()

    guide_ids = [gid for (gid, _, _) in guides]
    if not guide_ids:
        return envelope([])

    answers_by_user = dict(
        db.execute(
            select(AnswerModel.author_id, func.count(AnswerModel.id))
            .where(AnswerModel.author_id.in_(guide_ids))
            .group_by(AnswerModel.author_id)
        ).all()
    )
    accepted_by_user = dict(
        db.execute(
            select(AnswerModel.author_id, func.count(AnswerModel.id))
            .where(AnswerModel.author_id.in_(guide_ids), AnswerModel.is_accepted.is_(True))
            .group_by(AnswerModel.author_id)
        ).all()
    )

    out = [
        GuideRowOut(
            user_id=str(uid),
            name=name,
            reputation_score=int(rep),
            answers=int(answers_by_user.get(uid, 0)),
            accepted_answers=int(accepted_by_user.get(uid, 0)),
        ).model_dump()
        for (uid, name, rep) in guides
    ]
    return envelope(out)

