# Search vector maintenance depends on best-effort worker tasks

## Area

Backend: `oipoint-backend/app/modules/search` and `oipoint-backend/app/workers`.

## Severity

Low to medium.

## What happens

New threads and businesses enqueue `reindex_search`, and seed runs a full reindex. If the worker is down or a task fails, `search_vector` can stay null or stale. The search endpoint has `ILIKE` fallback, so basic matching still works, but ranking quality can be wrong.

Relevant code:

- `oipoint-backend/app/workers/tasks.py`
- `oipoint-backend/app/modules/search/infra/postgres_fts.py`

## Why it matters

Search is a critical MVP flow. Best-effort async indexing is fine early on, but stale vectors will make results feel random as data grows.

## Suggested fix

Consider one of:

- Database generated `tsvector` columns or triggers.
- Synchronous vector update in the same transaction for MVP-sized data.
- A worker retry/dead-letter strategy plus an admin/manual `reindex_all` command.

Add a test that verifies newly created searchable content has a populated vector, or that search ranking behaves correctly without worker execution.
