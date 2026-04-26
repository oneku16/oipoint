"""Forum HTTP routes (threads + answers)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query, status

from app.core.deps import CurrentUserDep, DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.forum.api.schemas import (
    AnswerCreateIn,
    AnswerOut,
    TagOut,
    ThreadCreateIn,
    ThreadDetailOut,
    ThreadOut,
    VoteIn,
)
from app.modules.forum.application.use_cases import (
    accept_answer,
    cast_vote,
    create_thread,
    post_answer,
)
from app.modules.forum.domain.entities import Answer, Thread, VoteTarget
from app.modules.forum.infra.repository import ForumRepository
from app.workers.queue import enqueue

threads_router = APIRouter(prefix="/threads", tags=["forum"])
answers_router = APIRouter(prefix="/answers", tags=["forum"])
router = APIRouter()


def _thread_out(t: Thread) -> ThreadOut:
    return ThreadOut(
        id=t.id,
        title=t.title,
        body=t.body,
        country=t.country,
        city=t.city,
        author_id=t.author_id,
        created_at=t.created_at,
        tags=[TagOut(id=tag.id, slug=tag.slug, label=tag.label) for tag in t.tags],
        upvotes=t.upvotes,
        answer_count=t.answer_count,
        has_accepted_answer=t.has_accepted_answer,
    )


def _answer_out(a: Answer) -> AnswerOut:
    return AnswerOut(
        id=a.id,
        thread_id=a.thread_id,
        author_id=a.author_id,
        body=a.body,
        is_accepted=a.is_accepted,
        created_at=a.created_at,
        upvotes=a.upvotes,
    )


@threads_router.get("")
def list_threads(
    db: DBSession,
    country: str | None = Query(default=None),
    city: str | None = Query(default=None),
    tag: str | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> dict:
    repo = ForumRepository(db)
    threads = repo.list_threads(
        country=country, city=city, tag_slug=tag, q=q, limit=limit, offset=offset
    )
    return envelope([_thread_out(t).model_dump() for t in threads])


@threads_router.post("", status_code=status.HTTP_201_CREATED)
def create_thread_route(
    payload: ThreadCreateIn, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = ForumRepository(db)
    thread = create_thread(
        repo=repo,
        author_id=current.id,
        title=payload.title,
        body=payload.body,
        country=payload.country,
        city=payload.city,
        tags=payload.tags,
    )
    db.commit()
    enqueue("auto_tag_thread", str(thread.id))
    enqueue("reindex_search", "thread", str(thread.id))
    return envelope(_thread_out(thread).model_dump())


@threads_router.get("/{thread_id}")
def get_thread(thread_id: UUID, db: DBSession) -> dict:
    repo = ForumRepository(db)
    thread = repo.get_thread(thread_id)
    if not thread:
        raise APIError("thread_not_found", "Thread not found", 404)
    answers = repo.list_answers(thread_id)
    return envelope(
        ThreadDetailOut(
            thread=_thread_out(thread),
            answers=[_answer_out(a) for a in answers],
        ).model_dump()
    )


@threads_router.post("/{thread_id}/answers", status_code=status.HTTP_201_CREATED)
def create_answer_route(
    thread_id: UUID, payload: AnswerCreateIn, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = ForumRepository(db)
    answer = post_answer(repo=repo, thread_id=thread_id, author_id=current.id, body=payload.body)
    db.commit()
    return envelope(_answer_out(answer).model_dump())


@threads_router.post("/{thread_id}/vote")
def vote_thread(
    thread_id: UUID, payload: VoteIn, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = ForumRepository(db)
    cast_vote(
        repo=repo,
        user_id=current.id,
        target=VoteTarget.THREAD,
        target_id=thread_id,
        value=payload.value,
    )
    db.commit()
    author_id = repo.author_of(VoteTarget.THREAD, thread_id)
    if author_id:
        enqueue("recalc_reputation", str(author_id))
    return envelope({"ok": True})


@answers_router.post("/{answer_id}/vote")
def vote_answer(
    answer_id: UUID, payload: VoteIn, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = ForumRepository(db)
    cast_vote(
        repo=repo,
        user_id=current.id,
        target=VoteTarget.ANSWER,
        target_id=answer_id,
        value=payload.value,
    )
    db.commit()
    author_id = repo.author_of(VoteTarget.ANSWER, answer_id)
    if author_id:
        enqueue("recalc_reputation", str(author_id))
    return envelope({"ok": True})


@answers_router.post("/{answer_id}/accept")
def accept_answer_route(
    answer_id: UUID, db: DBSession, current: CurrentUserDep
) -> dict:
    repo = ForumRepository(db)
    accept_answer(repo=repo, current_user_id=current.id, answer_id=answer_id)
    db.commit()
    answer = repo.get_answer(answer_id)
    if answer:
        enqueue("recalc_reputation", str(answer.author_id))
    return envelope({"ok": True})


router.include_router(threads_router)
router.include_router(answers_router)
