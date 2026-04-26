"""Guide HTTP routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Query

from app.core.deps import DBSession
from app.core.errors import APIError
from app.core.responses import envelope
from app.modules.guide.api.schemas import GuideArticleOut
from app.modules.guide.domain.entities import GuideArticle, GuideCategory
from app.modules.guide.infra.repository import GuideRepository

router = APIRouter(prefix="/guide", tags=["guide"])


def _out(a: GuideArticle) -> GuideArticleOut:
    return GuideArticleOut(
        id=a.id,
        country=a.country,
        city=a.city,
        category=a.category.value,
        title=a.title,
        content=a.content,
        last_updated=a.last_updated,
        author_id=a.author_id,
    )


@router.get("")
def list_articles(
    db: DBSession,
    country: str | None = Query(default=None),
    category: GuideCategory | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict:
    repo = GuideRepository(db)
    items = repo.list(country=country, category=category, limit=limit, offset=offset)
    return envelope([_out(a).model_dump() for a in items])


@router.get("/countries")
def list_countries(db: DBSession) -> dict:
    return envelope(GuideRepository(db).list_countries())


@router.get("/{article_id}")
def get_article(article_id: UUID, db: DBSession) -> dict:
    article = GuideRepository(db).get(article_id)
    if not article:
        raise APIError("article_not_found", "Guide article not found", 404)
    return envelope(_out(article).model_dump())
