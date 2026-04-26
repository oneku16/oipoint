"""Background tasks. Each one opens its own DB session — no app-level state."""

from __future__ import annotations

import logging
import re
from uuid import UUID

from sqlalchemy import text

from app.core.db import SessionLocal
from app.modules.forum.infra.models import ThreadModel
from app.modules.forum.infra.repository import ForumRepository
from app.modules.reputation.application.use_cases import recalc_user_reputation
from app.modules.reputation.infra.repository import ReputationRepository
from app.workers.celery_app import celery_app

log = logging.getLogger(__name__)

# Lightweight keyword extractor — placeholder for the future LLM tagger.
_STOP = {
    "the", "and", "for", "with", "from", "this", "that", "what", "when",
    "where", "which", "into", "your", "have", "about", "best", "good",
    "can", "any", "not", "are", "was", "were", "but", "you", "how",
    "they", "their", "there", "should", "would", "could", "will",
    "near", "very", "much", "some", "than",
}


def _extract_keywords(text_blob: str, max_n: int = 4) -> list[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]{3,}", text_blob.lower())
    seen: list[str] = []
    for t in tokens:
        if t in _STOP or t in seen:
            continue
        seen.append(t)
        if len(seen) >= max_n:
            break
    return seen


@celery_app.task(name="app.workers.tasks.auto_tag_thread")
def auto_tag_thread(thread_id: str) -> None:
    with SessionLocal() as session:
        m = session.get(ThreadModel, UUID(thread_id))
        if not m:
            log.warning("auto_tag_thread: thread %s not found", thread_id)
            return
        keywords = _extract_keywords(f"{m.title} {m.body}")
        if not keywords:
            return
        repo = ForumRepository(session)
        tags = repo.upsert_tags(keywords)
        repo.attach_tags(m.id, [t.id for t in tags if t.id is not None])
        session.commit()


@celery_app.task(name="app.workers.tasks.recalc_reputation")
def recalc_reputation(user_id: str) -> None:
    with SessionLocal() as session:
        repo = ReputationRepository(session)
        repo.ensure_badge_catalogue()
        recalc_user_reputation(repo=repo, user_id=UUID(user_id))
        session.commit()


@celery_app.task(name="app.workers.tasks.reindex_search")
def reindex_search(target_type: str, target_id: str) -> None:
    """Refresh the tsvector for the given target."""

    queries = {
        "thread": text(
            """
            UPDATE threads
               SET search_vector = setweight(to_tsvector('english', coalesce(title, '')), 'A')
                                || setweight(to_tsvector('english', coalesce(body, '')), 'B')
             WHERE id = :id
            """
        ),
        "guide": text(
            """
            UPDATE guide_articles
               SET search_vector = setweight(to_tsvector('english', coalesce(title, '')), 'A')
                                || setweight(to_tsvector('english', coalesce(content, '')), 'B')
             WHERE id = :id
            """
        ),
        "business": text(
            """
            UPDATE businesses
               SET search_vector = setweight(to_tsvector('english', coalesce(name, '')), 'A')
                                || setweight(to_tsvector('english', coalesce(description, '')), 'B')
             WHERE id = :id
            """
        ),
    }
    stmt = queries.get(target_type)
    if stmt is None:
        log.warning("reindex_search: unknown target_type %s", target_type)
        return
    with SessionLocal() as session:
        session.execute(stmt, {"id": UUID(target_id)})
        session.commit()


@celery_app.task(name="app.workers.tasks.reindex_all")
def reindex_all() -> None:
    """One-shot reindex used by the seeder or manual invocation."""

    with SessionLocal() as session:
        for stmt in (
            text(
                """
                UPDATE threads
                   SET search_vector = setweight(to_tsvector('english', coalesce(title, '')), 'A')
                                    || setweight(to_tsvector('english', coalesce(body, '')), 'B')
                """
            ),
            text(
                """
                UPDATE guide_articles
                   SET search_vector = setweight(to_tsvector('english', coalesce(title, '')), 'A')
                                    || setweight(to_tsvector('english', coalesce(content, '')), 'B')
                """
            ),
            text(
                """
                UPDATE businesses
                   SET search_vector =
                       setweight(to_tsvector('english', coalesce(name, '')), 'A')
                    || setweight(to_tsvector('english', coalesce(description, '')), 'B')
                """
            ),
        ):
            session.execute(stmt)
        session.commit()


__all__ = ["auto_tag_thread", "recalc_reputation", "reindex_search", "reindex_all"]
