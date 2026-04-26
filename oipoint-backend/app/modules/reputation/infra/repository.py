"""Reputation repository — reads signals from forum/catalog tables and writes badges."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.catalog.infra.models import BusinessModel, ReviewModel
from app.modules.forum.infra.models import AnswerModel, ThreadModel, VoteModel
from app.modules.identity.infra.models import UserModel
from app.modules.reputation.application.scoring import BADGE_CATALOGUE, ReputationSignals
from app.modules.reputation.infra.models import BadgeModel, UserBadgeModel


class ReputationRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def signals_for(self, user_id: UUID) -> ReputationSignals:
        # answer upvotes received
        answer_ids = list(
            self.s.scalars(
                select(AnswerModel.id).where(AnswerModel.author_id == user_id)
            ).all()
        )
        answer_upvotes = (
            int(
                self.s.scalar(
                    select(func.coalesce(func.sum(VoteModel.value), 0)).where(
                        VoteModel.target_type == "answer",
                        VoteModel.target_id.in_(answer_ids),
                    )
                )
                or 0
            )
            if answer_ids
            else 0
        )

        thread_ids = list(
            self.s.scalars(
                select(ThreadModel.id).where(ThreadModel.author_id == user_id)
            ).all()
        )
        thread_upvotes = (
            int(
                self.s.scalar(
                    select(func.coalesce(func.sum(VoteModel.value), 0)).where(
                        VoteModel.target_type == "thread",
                        VoteModel.target_id.in_(thread_ids),
                    )
                )
                or 0
            )
            if thread_ids
            else 0
        )

        accepted_answers = int(
            self.s.scalar(
                select(func.count())
                .select_from(AnswerModel)
                .where(AnswerModel.author_id == user_id, AnswerModel.is_accepted.is_(True))
            )
            or 0
        )

        reviews_posted = int(
            self.s.scalar(
                select(func.count()).select_from(ReviewModel).where(
                    ReviewModel.user_id == user_id
                )
            )
            or 0
        )

        verified_businesses_owned = int(
            self.s.scalar(
                select(func.count()).select_from(BusinessModel).where(
                    BusinessModel.created_by == user_id, BusinessModel.verified.is_(True)
                )
            )
            or 0
        )

        return ReputationSignals(
            answer_upvotes=max(0, answer_upvotes),
            thread_upvotes=max(0, thread_upvotes),
            accepted_answers=accepted_answers,
            reviews_posted=reviews_posted,
            verified_businesses_owned=verified_businesses_owned,
        )

    def set_score(self, user_id: UUID, score: int) -> None:
        m = self.s.get(UserModel, user_id)
        if m:
            m.reputation_score = score

    def award_badge(self, user_id: UUID, code: str) -> bool:
        existing = self.s.get(UserBadgeModel, (user_id, code))
        if existing:
            return False
        self.s.add(UserBadgeModel(user_id=user_id, badge_code=code, awarded_at=datetime.now(UTC)))
        return True

    def list_user_badges(self, user_id: UUID) -> list[str]:
        return list(
            self.s.scalars(
                select(UserBadgeModel.badge_code).where(UserBadgeModel.user_id == user_id)
            ).all()
        )

    def ensure_badge_catalogue(self) -> None:
        existing = {b.code for b in self.s.scalars(select(BadgeModel)).all()}
        for code, label, description, threshold in BADGE_CATALOGUE:
            if code in existing:
                continue
            self.s.add(
                BadgeModel(code=code, label=label, description=description, threshold=threshold)
            )
