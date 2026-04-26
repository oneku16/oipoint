"""Forum repositories — combine thread+answer+vote+tag access in one cohesive class.

Splitting them is overkill for MVP. Each method maps to a use case query.
"""

from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from uuid import UUID

from sqlalchemy import and_, delete, func, select, update
from sqlalchemy.orm import Session, selectinload

from app.modules.forum.domain.entities import Answer, Tag, Thread, VoteTarget
from app.modules.forum.infra.models import (
    AnswerModel,
    TagModel,
    ThreadModel,
    ThreadTagModel,
    VoteModel,
)


def _to_tag(m: TagModel) -> Tag:
    return Tag(id=m.id, slug=m.slug, label=m.label)


def _to_thread(m: ThreadModel, *, upvotes: int = 0, answer_count: int = 0,
               has_accepted: bool = False) -> Thread:
    return Thread(
        id=m.id,
        title=m.title,
        body=m.body,
        country=m.country,
        city=m.city,
        author_id=m.author_id,
        created_at=m.created_at,
        tags=[_to_tag(t) for t in m.tags],
        upvotes=upvotes,
        answer_count=answer_count,
        has_accepted_answer=has_accepted,
    )


def _to_answer(m: AnswerModel, *, upvotes: int = 0) -> Answer:
    return Answer(
        id=m.id,
        thread_id=m.thread_id,
        author_id=m.author_id,
        body=m.body,
        is_accepted=m.is_accepted,
        created_at=m.created_at,
        upvotes=upvotes,
    )


class ForumRepository:
    """Single repo for the forum context."""

    def __init__(self, session: Session) -> None:
        self.s = session

    # --- threads ---

    def add_thread(self, thread: Thread) -> Thread:
        m = ThreadModel(
            id=thread.id,
            title=thread.title,
            body=thread.body,
            country=thread.country,
            city=thread.city,
            author_id=thread.author_id,
        )
        self.s.add(m)
        self.s.flush()
        return _to_thread(m)

    def get_thread(self, thread_id: UUID) -> Thread | None:
        m = self.s.get(ThreadModel, thread_id, options=[selectinload(ThreadModel.tags)])
        if not m:
            return None
        upvotes = self._count_votes(VoteTarget.THREAD, m.id)
        answer_count = self.s.scalar(
            select(func.count()).select_from(AnswerModel).where(AnswerModel.thread_id == m.id)
        ) or 0
        has_accepted = bool(
            self.s.scalar(
                select(AnswerModel.id).where(
                    AnswerModel.thread_id == m.id, AnswerModel.is_accepted.is_(True)
                )
            )
        )
        return _to_thread(m, upvotes=upvotes, answer_count=answer_count, has_accepted=has_accepted)

    def list_threads(
        self,
        *,
        country: str | None = None,
        city: str | None = None,
        tag_slug: str | None = None,
        q: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[Thread]:
        stmt = select(ThreadModel).options(selectinload(ThreadModel.tags))
        if country:
            stmt = stmt.where(ThreadModel.country == country)
        if city:
            stmt = stmt.where(ThreadModel.city == city)
        if tag_slug:
            stmt = stmt.join(ThreadModel.tags).where(TagModel.slug == tag_slug)
        if q:
            ilike = f"%{q}%"
            stmt = stmt.where((ThreadModel.title.ilike(ilike)) | (ThreadModel.body.ilike(ilike)))
        stmt = stmt.order_by(ThreadModel.created_at.desc()).limit(limit).offset(offset)
        rows = self.s.scalars(stmt).all()
        if not rows:
            return []
        # Bulk-fetch upvotes and answer counts for the page.
        thread_ids = [r.id for r in rows]
        upvotes_by_id = self._bulk_upvotes(VoteTarget.THREAD, thread_ids)
        ans_counts = dict(
            self.s.execute(
                select(AnswerModel.thread_id, func.count())
                .where(AnswerModel.thread_id.in_(thread_ids))
                .group_by(AnswerModel.thread_id)
            ).all()
        )
        accepted = set(
            self.s.scalars(
                select(AnswerModel.thread_id).where(
                    AnswerModel.thread_id.in_(thread_ids),
                    AnswerModel.is_accepted.is_(True),
                )
            ).all()
        )
        return [
            _to_thread(
                r,
                upvotes=upvotes_by_id.get(r.id, 0),
                answer_count=ans_counts.get(r.id, 0),
                has_accepted=r.id in accepted,
            )
            for r in rows
        ]

    def delete_thread(self, thread_id: UUID) -> bool:
        m = self.s.get(ThreadModel, thread_id)
        if not m:
            return False
        self.s.delete(m)
        return True

    def answer_ids_for_thread(self, thread_id: UUID) -> list[UUID]:
        return list(
            self.s.scalars(select(AnswerModel.id).where(AnswerModel.thread_id == thread_id)).all()
        )

    # --- tags ---

    def upsert_tags(self, slugs: Iterable[str]) -> list[Tag]:
        result: list[Tag] = []
        for slug in {s.strip().lower() for s in slugs if s and s.strip()}:
            existing = self.s.scalar(select(TagModel).where(TagModel.slug == slug))
            if existing:
                result.append(_to_tag(existing))
                continue
            label = slug.replace("-", " ").title()
            m = TagModel(slug=slug, label=label)
            self.s.add(m)
            self.s.flush()
            result.append(_to_tag(m))
        return result

    def attach_tags(self, thread_id: UUID, tag_ids: Iterable[int]) -> None:
        for tid in tag_ids:
            exists = self.s.scalar(
                select(ThreadTagModel).where(
                    ThreadTagModel.thread_id == thread_id, ThreadTagModel.tag_id == tid
                )
            )
            if not exists:
                self.s.add(ThreadTagModel(thread_id=thread_id, tag_id=tid))

    # --- answers ---

    def add_answer(self, answer: Answer) -> Answer:
        m = AnswerModel(
            id=answer.id,
            thread_id=answer.thread_id,
            author_id=answer.author_id,
            body=answer.body,
            is_accepted=False,
        )
        self.s.add(m)
        self.s.flush()
        return _to_answer(m)

    def list_answers(self, thread_id: UUID) -> list[Answer]:
        rows = self.s.scalars(
            select(AnswerModel)
            .where(AnswerModel.thread_id == thread_id)
            .order_by(AnswerModel.is_accepted.desc(), AnswerModel.created_at.asc())
        ).all()
        if not rows:
            return []
        ids = [r.id for r in rows]
        upvotes = self._bulk_upvotes(VoteTarget.ANSWER, ids)
        return [_to_answer(r, upvotes=upvotes.get(r.id, 0)) for r in rows]

    def get_answer(self, answer_id: UUID) -> Answer | None:
        m = self.s.get(AnswerModel, answer_id)
        return _to_answer(m, upvotes=self._count_votes(VoteTarget.ANSWER, m.id)) if m else None

    def delete_answer(self, answer_id: UUID) -> bool:
        m = self.s.get(AnswerModel, answer_id)
        if not m:
            return False
        self.s.delete(m)
        return True

    def accept_answer(self, *, thread_id: UUID, answer_id: UUID) -> None:
        # Only one accepted answer per thread.
        self.s.execute(
            update(AnswerModel)
            .where(AnswerModel.thread_id == thread_id)
            .values(is_accepted=False)
        )
        self.s.execute(
            update(AnswerModel)
            .where(AnswerModel.id == answer_id, AnswerModel.thread_id == thread_id)
            .values(is_accepted=True)
        )

    # --- votes ---

    def cast_vote(
        self, *, user_id: UUID, target: VoteTarget, target_id: UUID, value: int
    ) -> None:
        existing = self.s.scalar(
            select(VoteModel).where(
                and_(
                    VoteModel.user_id == user_id,
                    VoteModel.target_type == target.value,
                    VoteModel.target_id == target_id,
                )
            )
        )
        if value == 0:
            if existing:
                self.s.delete(existing)
            return
        if existing:
            existing.value = value
            return
        self.s.add(
            VoteModel(
                user_id=user_id, target_type=target.value, target_id=target_id, value=value
            )
        )

    def _count_votes(self, target: VoteTarget, target_id: UUID) -> int:
        total = self.s.scalar(
            select(func.coalesce(func.sum(VoteModel.value), 0)).where(
                VoteModel.target_type == target.value, VoteModel.target_id == target_id
            )
        )
        return int(total or 0)

    def _bulk_upvotes(
        self, target: VoteTarget, target_ids: list[UUID]
    ) -> dict[UUID, int]:
        if not target_ids:
            return {}
        rows = self.s.execute(
            select(VoteModel.target_id, func.coalesce(func.sum(VoteModel.value), 0))
            .where(
                VoteModel.target_type == target.value,
                VoteModel.target_id.in_(target_ids),
            )
            .group_by(VoteModel.target_id)
        ).all()
        return {r[0]: int(r[1]) for r in rows}

    # --- timestamp helper for testing ---

    def touch_thread(self, thread_id: UUID, when: datetime) -> None:
        self.s.execute(
            update(ThreadModel).where(ThreadModel.id == thread_id).values(created_at=when)
        )

    def author_of(self, target: VoteTarget, target_id: UUID) -> UUID | None:
        if target == VoteTarget.THREAD:
            return self.s.scalar(
                select(ThreadModel.author_id).where(ThreadModel.id == target_id)
            )
        return self.s.scalar(
            select(AnswerModel.author_id).where(AnswerModel.id == target_id)
        )

    def thread_id_of_answer(self, answer_id: UUID) -> UUID | None:
        return self.s.scalar(select(AnswerModel.thread_id).where(AnswerModel.id == answer_id))

    def remove_votes_for_target(self, target: VoteTarget, target_id: UUID) -> None:
        self.s.execute(
            delete(VoteModel).where(
                VoteModel.target_type == target.value, VoteModel.target_id == target_id
            )
        )
