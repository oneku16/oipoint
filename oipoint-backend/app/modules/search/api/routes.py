"""Search HTTP route. Returns ranked hits across all configured kinds."""

from __future__ import annotations

from fastapi import APIRouter, Query

from app.core.deps import DBSession
from app.core.responses import envelope
from app.modules.search.api.schemas import SearchHitOut, SearchResultOut
from app.modules.search.domain.entities import SearchScope
from app.modules.search.infra.postgres_fts import PostgresFTSProvider

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(
    db: DBSession,
    q: str = Query(min_length=1),
    scope: SearchScope = Query(default=SearchScope.ALL),
    limit: int = Query(default=20, ge=1, le=50),
) -> dict:
    provider = PostgresFTSProvider(db)
    hits = provider.search(query=q, scope=scope, limit=limit)
    return envelope(
        SearchResultOut(
            provider=provider.name,
            query=q,
            scope=scope.value,
            hits=[
                SearchHitOut(
                    kind=h.kind,
                    id=h.id,
                    title=h.title,
                    snippet=h.snippet,
                    score=h.score,
                    country=h.country,
                    city=h.city,
                    catalog_kind=h.catalog_kind,
                )
                for h in hits
            ],
        ).model_dump()
    )
