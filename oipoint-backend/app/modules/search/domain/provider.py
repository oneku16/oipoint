"""Provider protocol for the search abstraction.

The default Postgres FTS implementation lives in `infra/`. A future
embeddings/LLM provider can be dropped in without touching the API layer.
"""

from __future__ import annotations

from typing import Protocol

from app.modules.search.domain.entities import SearchHit, SearchScope


class SearchProvider(Protocol):
    name: str

    def search(self, *, query: str, scope: SearchScope, limit: int) -> list[SearchHit]: ...
