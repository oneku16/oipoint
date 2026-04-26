# oipoint-backend

OiPoint API — FastAPI + PostgreSQL + Redis + Celery, organized as a DDD modular monolith with Alembic migrations. Web-first travel-intelligence platform for Central Asia.

## Stack

- Python 3.13 (managed by **uv**)
- FastAPI + Pydantic v2
- SQLAlchemy 2 (sync) + psycopg
- PostgreSQL 16 (full-text search via `tsvector` + GIN)
- Redis 7 (Celery broker + cache)
- Celery (auto-tagging, reputation recalc, search reindex)
- Argon2 password hashing, JWT access (15m) + rotated refresh (7d)
- Alembic migrations
- pytest + httpx for tests

## Bounded contexts (under `app/modules/`)

| Module | Owns |
|---|---|
| `identity` | users, roles, refresh tokens, register/login/refresh/me |
| `forum` | threads, answers, tags, votes, accept-answer |
| `guide` | curated country/city handbook articles |
| `catalog` | businesses, reviews, verified flag |
| `reputation` | scoring rules, badges, profile read model |
| `search` | `SearchProvider` protocol + Postgres FTS implementation |
| `moderation` | reports + admin verify/delete actions |

Each module follows the pattern `domain/ → application/ → infra/ → api/`. ORM models live in `infra/`; the domain layer never imports SQLAlchemy.

## Quick start (Docker)

For the full MVP (frontend + backend + Postgres + Redis + worker), prefer the
root compose file:

```bash
cd ..
docker compose up --build
docker compose --profile seed run --rm seed
```

Backend only:

```bash
make build
make up
make seed       # loads ~5 users, 15 threads, 8 guides, 10 businesses
```

API: http://localhost:8000 — OpenAPI: http://localhost:8000/api/v1/openapi.json — Health: http://localhost:8000/health

The API container runs `alembic upgrade head` before starting. `.env` is
optional for local Docker runs; compose provides safe dev defaults.

Demo logins (all created by seed):

| email | password | role |
|---|---|---|
| `admin@oipoint.dev` | `admin12345` | admin |
| `nurlan@oipoint.dev` | `demo12345` | user |
| `dilnoza@oipoint.dev` | `demo12345` | user |
| `sarah@oipoint.dev` | `demo12345` | user |
| `max@oipoint.dev` | `demo12345` | user |

## Local (no Docker)

You need Postgres 16 and Redis 7 running. Then:

```bash
uv sync
export DATABASE_URL=postgresql+psycopg://oipoint:oipoint@localhost:5432/oipoint
export REDIS_URL=redis://localhost:6379/0
uv run alembic upgrade head
uv run python seed.py
make run        # starts uvicorn on :8000
make worker     # starts Celery worker
```

## Make targets

```
make build              # docker compose build
make up                 # docker compose up -d
make down               # docker compose down
make logs               # docker compose logs -f
make migrate            # alembic upgrade head (in api container)
make makemigrations m="msg"   # autogenerate a new revision
make flush              # WIPE DB volume, recreate schema, re-seed
make seed               # idempotent CA demo data
make test               # pytest
make lint / make format # ruff
```

## Authentication

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H 'content-type: application/json' \
  -d '{"email":"me@example.com","name":"Me","password":"longenough"}'

# Login
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H 'content-type: application/json' \
  -d '{"email":"me@example.com","password":"longenough"}' \
  | jq -r '.data.tokens.access_token')

# Authed call
curl http://localhost:8000/api/v1/auth/me -H "Authorization: Bearer $TOKEN"
```

The refresh endpoint returns a new (access, refresh) pair and revokes the previous refresh token. **Reuse of a revoked refresh token revokes the entire user's refresh-token family** (defence-in-depth).

### Security note (frontend token storage)

The reference frontend stores access + refresh tokens in `localStorage` for MVP speed. This is **not recommended for production** due to XSS risk. Production deployments should prefer an HttpOnly refresh cookie (SameSite + Secure) and short-lived access tokens.

## API surface

All routes are under `/api/v1`. Successful responses use `{ "data": ..., "error": null }`; errors use `{ "data": null, "error": { "code", "message" } }`.

| Method | Path | Auth |
|---|---|---|
| POST | `/auth/register` | public |
| POST | `/auth/login` | public |
| POST | `/auth/refresh` | public (refresh token) |
| POST | `/auth/logout` | user |
| GET | `/auth/me` | user |
| GET | `/threads?country&city&tag&q&limit&offset` | public |
| POST | `/threads` | user |
| GET | `/threads/{id}` | public (returns thread + answers) |
| POST | `/threads/{id}/answers` | user |
| POST | `/threads/{id}/vote` | user |
| POST | `/answers/{id}/vote` | user |
| POST | `/answers/{id}/accept` | thread owner |
| GET | `/guide?country&category` | public |
| GET | `/guide/countries` | public |
| GET | `/guide/{id}` | public |
| GET | `/catalog?country&city&type&verified&q` | public |
| POST | `/catalog` | user |
| GET | `/catalog/{id}` | public (returns business + reviews) |
| POST | `/catalog/{id}/reviews` | user (one per business) |
| GET | `/users/{id}` | public (profile, badges, contributions) |
| GET | `/badges` | public (catalogue) |
| GET | `/search?q&scope&limit` | public |
| POST | `/reports` | user |
| GET | `/admin/reports?status` | admin |
| POST | `/admin/reports/{id}/resolve` | admin |
| POST | `/admin/businesses/{id}/verify` | admin |
| POST | `/admin/businesses/{id}/unverify` | admin |
| DELETE | `/admin/threads/{id}` | admin |
| DELETE | `/admin/answers/{id}` | admin |

## Search

The default provider is **Postgres FTS** (`tsvector` columns, GIN indexes). The API returns `{ provider, query, scope, hits[] }` so the frontend can label results clearly. The `SearchProvider` protocol in `app/modules/search/domain/provider.py` is the single seam for swapping in an embeddings/LLM backend later — no API or UI change required.

## Background tasks (Celery)

| Task | Trigger | Purpose |
|---|---|---|
| `auto_tag_thread` | new thread | extract keyword tags (placeholder for future LLM tagger) |
| `recalc_reputation` | upvote, accept-answer, review, business-verify | recompute user score + award badges |
| `reindex_search` | thread/business create | refresh `search_vector` |
| `reindex_all` | manual | full reindex |

Set `CELERY_EAGER=true` to execute tasks synchronously (used in tests and the seed script).

## Not in MVP

The following are intentionally out of scope for this milestone (each will be added in a later phase per `docs/roadmap.md`):

- **Image uploads** — businesses and users use external image URLs; an S3-backed upload service comes with phase 2.
- **Email verification / password reset emails** — register stores the user immediately. Add an email worker once SMTP is provisioned.
- **OAuth providers** — only email + password is supported.
- **Real LLM-backed AI search** — the `SearchProvider` interface is in place; the current implementation is Postgres FTS. Swap in an embeddings provider without touching API/UI.
- **Live map, chat, booking/escrow, ads** — phase 3+.
- **Mobile app** — web-only.

## Project layout

```
app/
├── core/                # config, db, redis, security, deps, errors, responses
├── main.py              # FastAPI app factory
├── modules/
│   ├── identity/        domain | application | infra | api
│   ├── forum/           ...
│   ├── guide/           ...
│   ├── catalog/         ...
│   ├── reputation/      ...
│   ├── search/          ...
│   └── moderation/      ...
├── workers/             # celery app + tasks + enqueue facade
└── tests/               # pytest suites
alembic/                 # migrations (generated against the live model metadata)
seed.py                  # idempotent demo data
```
