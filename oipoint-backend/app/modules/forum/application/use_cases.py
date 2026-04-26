"""Forum use cases."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

from app.core.errors import APIError
from app.modules.forum.domain.entities import Answer, Tag, Thread, VoteTarget
from app.modules.forum.infra.repository import ForumRepository

MAX_TITLE = 200
MAX_BODY = 8000
MAX_ANSWER_BODY = 8000
MAX_TAGS = 6


def _normalize_tags(raw: list[str] | None) -> list[str]:
    if not raw:
        return []
    seen = []
    for s in raw:
        slug = s.strip().lower().replace(" ", "-")
        if slug and slug not in seen:
            seen.append(slug)
    return seen[:MAX_TAGS]


def create_thread(
    *,
    repo: ForumRepository,
    author_id: UUID,
    title: str,
    body: str,
    country: str | None,
    city: str | None,
    tags: list[str] | None = None,
) -> Thread:
    title = title.strip()
    body = body.strip()
    if len(title) < 8:
        raise APIError("title_too_short", "Title must be at least 8 characters", 400)
    if len(title) > MAX_TITLE:
        raise APIError("title_too_long", f"Title must be ≤ {MAX_TITLE} characters", 400)
    if len(body) < 10:
        raise APIError("body_too_short", "Body must be at least 10 characters", 400)
    if len(body) > MAX_BODY:
        raise APIError("body_too_long", f"Body must be ≤ {MAX_BODY} characters", 400)

    thread = repo.add_thread(
        Thread(
            id=uuid4(),
            title=title,
            body=body,
            country=country,
            city=city,
            author_id=author_id,
            created_at=datetime.now(UTC),
        )
    )
    slugs = _normalize_tags(tags)
    if slugs:
        attached: list[Tag] = repo.upsert_tags(slugs)
        repo.attach_tags(thread.id, [t.id for t in attached if t.id is not None])
        thread.tags = attached
    return thread


def post_answer(
    *, repo: ForumRepository, thread_id: UUID, author_id: UUID, body: str
) -> Answer:
    body = body.strip()
    if len(body) < 5:
        raise APIError("answer_too_short", "Answer must be at least 5 characters", 400)
    if len(body) > MAX_ANSWER_BODY:
        raise APIError("answer_too_long", f"Answer must be ≤ {MAX_ANSWER_BODY} characters", 400)
    if not repo.get_thread(thread_id):
        raise APIError("thread_not_found", "Thread not found", 404)
    return repo.add_answer(
        Answer(
            id=uuid4(),
            thread_id=thread_id,
            author_id=author_id,
            body=body,
            is_accepted=False,
            created_at=datetime.now(UTC),
        )
    )


def cast_vote(
    *,
    repo: ForumRepository,
    user_id: UUID,
    target: VoteTarget,
    target_id: UUID,
    value: int,
) -> int:
    if value not in (-1, 0, 1):
        raise APIError("invalid_vote", "Vote value must be -1, 0, or 1", 400)
    author = repo.author_of(target, target_id)
    if not author:
        raise APIError("target_not_found", f"{target.value} not found", 404)
    if author == user_id:
        raise APIError("self_vote", "You cannot vote on your own content", 400)
    repo.cast_vote(user_id=user_id, target=target, target_id=target_id, value=value)
    return value


def accept_answer(
    *, repo: ForumRepository, current_user_id: UUID, answer_id: UUID
) -> None:
    thread_id = repo.thread_id_of_answer(answer_id)
    if not thread_id:
        raise APIError("answer_not_found", "Answer not found", 404)
    thread = repo.get_thread(thread_id)
    if not thread:
        raise APIError("thread_not_found", "Thread not found", 404)
    if thread.author_id != current_user_id:
        raise APIError("forbidden", "Only the thread author can accept an answer", 403)
    repo.accept_answer(thread_id=thread_id, answer_id=answer_id)
