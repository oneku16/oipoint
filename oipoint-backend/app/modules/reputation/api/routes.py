"""Public profile/badges routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.deps import DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.catalog.infra.models import ReviewModel
from app.modules.forum.infra.models import AnswerModel, ThreadModel
from app.modules.identity.infra.models import UserModel
from app.modules.reputation.api.schemas import (
    BadgeOut,
    ProfileContributionStats,
    ProfileOut,
)
from app.modules.reputation.application.scoring import BADGE_CATALOGUE
from app.modules.reputation.infra.repository import ReputationRepository

router = APIRouter(tags=["reputation"])


@router.get("/users/{user_id}")
def get_profile(user_id: UUID, db: DBSession) -> dict:
    user = db.get(UserModel, user_id)
    if not user:
        raise APIError("user_not_found", "User not found", 404)

    repo = ReputationRepository(db)
    badge_codes = set(repo.list_user_badges(user_id))
    badges = [
        BadgeOut(code=code, label=label, description=desc, threshold=threshold)
        for code, label, desc, threshold in BADGE_CATALOGUE
        if code in badge_codes
    ]

    threads_n = int(
        db.scalar(
            select(func.count()).select_from(ThreadModel).where(ThreadModel.author_id == user_id)
        )
        or 0
    )
    answers_n = int(
        db.scalar(
            select(func.count()).select_from(AnswerModel).where(AnswerModel.author_id == user_id)
        )
        or 0
    )
    reviews_n = int(
        db.scalar(
            select(func.count()).select_from(ReviewModel).where(ReviewModel.user_id == user_id)
        )
        or 0
    )
    accepted_n = int(
        db.scalar(
            select(func.count())
            .select_from(AnswerModel)
            .where(AnswerModel.author_id == user_id, AnswerModel.is_accepted.is_(True))
        )
        or 0
    )

    return envelope(
        ProfileOut(
            id=user.id,
            name=user.name,
            role=user.role,
            reputation_score=user.reputation_score,
            created_at=user.created_at,
            badges=badges,
            stats=ProfileContributionStats(
                threads=threads_n,
                answers=answers_n,
                reviews=reviews_n,
                accepted_answers=accepted_n,
            ),
        ).model_dump()
    )


@router.get("/badges")
def list_badges() -> dict:
    return envelope(
        [
            BadgeOut(
                code=code, label=label, description=desc, threshold=threshold
            ).model_dump()
            for code, label, desc, threshold in BADGE_CATALOGUE
        ]
    )
