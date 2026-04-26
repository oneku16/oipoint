# OiPoint frontend

Next.js (App Router) + TypeScript + Tailwind + shadcn/ui. Talks to
`oipoint-backend` over REST at `/api/v1`.

## Stack

- **Next.js 15** (App Router, React Server Components, standalone output for Docker)
- **TypeScript** strict
- **Tailwind CSS** with shadcn/ui primitives
- **TanStack Query** for client mutations
- **Sonner** for toasts
- **Vitest** + Testing Library for tests

## Quick start (Docker)

For the full MVP, use the root compose file from the repo root:

```bash
docker compose up --build
docker compose --profile seed run --rm seed
```

The web app is at <http://localhost:3000>. In root compose, browser requests use
`NEXT_PUBLIC_API_URL=http://localhost:8000`, while server components use
`INTERNAL_API_URL=http://api:8000` over Docker service DNS.

Frontend-only Docker is still available when a backend is already running:

```bash
cp .env.example .env
make build
make up
```

## Local dev (no Docker)

```bash
cp .env.example .env   # set NEXT_PUBLIC_API_URL / INTERNAL_API_URL to backend
make install
make dev
```

## Make targets

| target | what it does |
| --- | --- |
| `make install` | `npm install` |
| `make dev` | `next dev` |
| `make build` | `docker compose build` |
| `make up` | `docker compose up -d` |
| `make down` | `docker compose down` |
| `make logs` | tail compose logs |
| `make lint` | `next lint` |
| `make typecheck` | `tsc --noEmit` |
| `make test` | `vitest run` |
| `make clean` | drop `.next` and `node_modules` |

## Project layout

```
oipoint-frontend/
├── app/
│   ├── layout.tsx              # 3-col shell, providers, topbar
│   ├── page.tsx                # Home — latest threads, country filter
│   ├── (auth)/login            # Login
│   ├── (auth)/register         # Register
│   ├── ask/                    # Ask question (auth-gated)
│   ├── threads/[id]/           # Thread + answers + voting + accept
│   ├── guide/                  # All countries / category filter
│   ├── guide/[country]/        # Country guide grouped by category
│   ├── catalog/                # Businesses with filters
│   ├── catalog/[id]/           # Business + reviews + post review
│   ├── profile/[id]/           # Reputation + badges + stats
│   ├── search/                 # Smart search (FTS)
│   └── admin/                  # Reports queue, verify, delete
├── components/
│   ├── ui/                     # shadcn primitives
│   ├── layout/                 # TopBar, sidebars
│   ├── auth-provider.tsx       # token + user state, login/logout
│   ├── providers.tsx           # QueryClient + auth + Toaster
│   ├── thread-card.tsx
│   ├── business-card.tsx
│   ├── guide-card.tsx
│   ├── country-filter.tsx
│   ├── trust-badge.tsx
│   └── empty-state.tsx
├── lib/
│   ├── api.ts                  # bearer + refresh-on-401, ApiError
│   ├── server-api.ts           # SSR fetcher honoring INTERNAL_API_URL
│   ├── types.ts                # DTOs mirroring backend Pydantic
│   ├── constants.ts            # Countries, categories, business types
│   └── utils.ts                # cn(), date formatters
├── test/                       # Vitest smoke tests
├── Dockerfile, docker-compose.yml, Makefile, .env.example
```

## Auth flow

1. `POST /auth/register` or `POST /auth/login` → returns `{ user, tokens }`.
2. Tokens kept in `localStorage` under `oipoint.access_token` /
   `oipoint.refresh_token` (**MVP tradeoff**; see note below).
3. `lib/api.ts` attaches `Authorization: Bearer <access>` for `auth: true`
   calls. On 401 it transparently calls `/auth/refresh`, swaps tokens,
   retries.
4. `useAuth()` exposes `user`, `login()`, `register()`, `logout()`.

### Security note (MVP tradeoff)

For speed, the MVP stores **both access and refresh tokens** in `localStorage`.
This is **not recommended for production** because any XSS bug can read those
tokens.

If you deploy publicly, prefer:

- refresh token in an **HttpOnly + Secure + SameSite** cookie
- short-lived access tokens returned in JSON
- `/auth/refresh` reading the refresh cookie and returning only a new access token

## Trust signals on screen

- Verified businesses get a green shield badge.
- Accepted answers get a `Accepted` pill and a tinted card border.
- Country and last-updated timestamps are always visible.

## Not in MVP

- Image uploads (entities accept image URLs).
- Mobile app.
- Booking/escrow, payments, ads.
- Real LLM search (the API is shaped for it; default is PostgreSQL FTS).
- Email verification, password reset emails, OAuth.

## Tests

`make test` runs Vitest smoke tests for the API utilities and the
`ThreadCard` component. Full E2E is intentionally out of scope for the
hackathon.
