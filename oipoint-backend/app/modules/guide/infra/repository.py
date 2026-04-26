"""Guide repository."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.guide.domain.entities import GuideArticle, GuideCategory
from app.modules.guide.infra.models import GuideArticleModel


def _to_entity(m: GuideArticleModel) -> GuideArticle:
    return GuideArticle(
        id=m.id,
        country=m.country,
        city=m.city,
        category=GuideCategory(m.category),
        title=m.title,
        content=m.content,
        last_updated=m.last_updated,
        author_id=m.author_id,
    )


class GuideRepository:
    def __init__(self, session: Session) -> None:
        self.s = session

    def add(self, article: GuideArticle) -> GuideArticle:
        m = GuideArticleModel(
            id=article.id,
            country=article.country,
            city=article.city,
            category=article.category.value,
            title=article.title,
            content=article.content,
            author_id=article.author_id,
        )
        self.s.add(m)
        self.s.flush()
        return _to_entity(m)

    def list(
        self,
        *,
        country: str | None = None,
        category: GuideCategory | None = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[GuideArticle]:
        stmt = select(GuideArticleModel)
        if country:
            stmt = stmt.where(GuideArticleModel.country == country)
        if category:
            stmt = stmt.where(GuideArticleModel.category == category.value)
        stmt = stmt.order_by(GuideArticleModel.last_updated.desc()).limit(limit).offset(offset)
        return [_to_entity(m) for m in self.s.scalars(stmt).all()]

    def get(self, article_id: UUID) -> GuideArticle | None:
        m = self.s.get(GuideArticleModel, article_id)
        return _to_entity(m) if m else None

    def list_countries(self) -> list[str]:
        rows = self.s.execute(
            select(GuideArticleModel.country).distinct().order_by(GuideArticleModel.country)
        ).all()
        return [r[0] for r in rows]
