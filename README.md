# OiPoint MVP

OiPoint is a Next.js + FastAPI MVP for Central Asia travel questions, guides,
business listings, search, reputation, and moderation. The repo is split into:

- `oipoint-frontend`: Next.js App Router UI.
- `oipoint-backend`: FastAPI DDD modular monolith.

## Run Everything With Docker Compose

From the repo root:

```bash
cp .env.example .env   # optional, edit only if ports/secrets need changing
docker compose up --build
docker compose --profile seed run --rm seed
```

Open:

- Web: http://localhost:3000
- API health: http://localhost:8000/health
- OpenAPI: http://localhost:8000/api/v1/openapi.json

The API runs `alembic upgrade head` on startup. Seed data is idempotent, so it is
safe to run the seed command more than once.
PostgreSQL and Redis are kept inside the Compose network by default to avoid
conflicts with local services on ports `5432` and `6379`.

## Demo Accounts

Created by `docker compose --profile seed run --rm seed`:

| email | password | role |
| --- | --- | --- |
| `admin@oipoint.dev` | `admin12345` | admin |
| `nurlan@oipoint.dev` | `demo12345` | user |
| `dilnoza@oipoint.dev` | `demo12345` | user |
| `sarah@oipoint.dev` | `demo12345` | user |
| `max@oipoint.dev` | `demo12345` | user |

## Critical MVP Flows

- Home page lists forum threads from `GET /api/v1/threads`.
- Authenticated users create threads at `/ask`.
- Authenticated users answer and vote on thread detail pages.
- `/search` queries backend PostgreSQL full-text search.
- `/guide` and `/guide/[country]` read guide articles from the backend.
- `/catalog` and `/catalog/[id]` read businesses and reviews from the backend.
- Admins use `/admin` to resolve reports, verify businesses, and remove content.

## Useful Commands

```bash
make up              # docker compose up -d
make seed            # load demo data
make logs            # follow logs
make down            # stop containers
make test            # backend pytest + frontend typecheck/vitest
```

Backend-only and frontend-only setup details live in each subproject README.
