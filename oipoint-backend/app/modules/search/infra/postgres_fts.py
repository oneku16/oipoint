"""Postgres full-text search implementation of SearchProvider.

Uses pre-computed `tsvector` columns on threads, guide_articles, and businesses,
ranked with `ts_rank_cd`. Falls back to ILIKE if a column has no tsvector yet.
"""

from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.catalog.infra.models import BusinessModel
from app.modules.forum.infra.models import ThreadModel
from app.modules.guide.infra.models import GuideArticleModel
from app.modules.search.domain.entities import SearchHit, SearchScope


def _snippet(text: str, max_len: int = 220) -> str:
    text = (text or "").strip()
    return text if len(text) <= max_len else text[: max_len - 1].rstrip() + "…"


class PostgresFTSProvider:
    name = "postgres_fts"

    def __init__(self, session: Session) -> None:
        self.s = session

    def search(self, *, query: str, scope: SearchScope, limit: int) -> list[SearchHit]:
        query = (query or "").strip()
        if not query:
            return []
        ts_query = func.plainto_tsquery("english", query)
        ilike = f"%{query}%"
        hits: list[SearchHit] = []

        if scope in (SearchScope.ALL, SearchScope.THREADS):
            rank_expr = func.ts_rank_cd(ThreadModel.search_vector, ts_query)
            stmt = (
                select(ThreadModel, rank_expr.label("rank"))
                .where(
                    (ThreadModel.search_vector.op("@@")(ts_query))
                    | ThreadModel.title.ilike(ilike)
                    | ThreadModel.body.ilike(ilike)
                )
                .order_by(rank_expr.desc(), ThreadModel.created_at.desc())
                .limit(limit)
            )
            for m, rank in self.s.execute(stmt).all():
                hits.append(
                    SearchHit(
                        kind="thread",
                        id=m.id,
                        title=m.title,
                        snippet=_snippet(m.body),
                        score=float(rank or 0.0),
                        country=m.country,
                        city=m.city,
                    )
                )

        if scope in (SearchScope.ALL, SearchScope.GUIDE):
            rank_expr = func.ts_rank_cd(GuideArticleModel.search_vector, ts_query)
            stmt = (
                select(GuideArticleModel, rank_expr.label("rank"))
                .where(
                    (GuideArticleModel.search_vector.op("@@")(ts_query))
                    | GuideArticleModel.title.ilike(ilike)
                    | GuideArticleModel.content.ilike(ilike)
                )
                .order_by(rank_expr.desc(), GuideArticleModel.last_updated.desc())
                .limit(limit)
            )
            for m, rank in self.s.execute(stmt).all():
                hits.append(
                    SearchHit(
                        kind="guide",
                        id=m.id,
                        title=m.title,
                        snippet=_snippet(m.content),
                        score=float(rank or 0.0),
                        country=m.country,
                        city=m.city,
                    )
                )

        if scope in (SearchScope.ALL, SearchScope.CATALOG):
            rank_expr = func.ts_rank_cd(BusinessModel.search_vector, ts_query)
            stmt = (
                select(BusinessModel, rank_expr.label("rank"))
                .where(
                    (BusinessModel.search_vector.op("@@")(ts_query))
                    | BusinessModel.name.ilike(ilike)
                    | BusinessModel.description.ilike(ilike)
                )
                .order_by(
                    BusinessModel.verified.desc(),
                    rank_expr.desc(),
                    BusinessModel.created_at.desc(),
                )
                .limit(limit)
            )
            for m, rank in self.s.execute(stmt).all():
                hits.append(
                    SearchHit(
                        kind="business",
                        id=m.id,
                        title=m.name,
                        snippet=_snippet(m.description),
                        score=float(rank or 0.0),
                        country=m.country,
                        city=m.city,
                        catalog_kind=m.catalog_kind,
                    )
                )

        # Stable global ordering when scope=all: highest score first.
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:limit]
