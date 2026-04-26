# Architecture

Style: Modular Monolith (DDD)

Why:
- Fast iteration
- Clear boundaries
- No premature microservices

Apps:
- web (Next.js)
- api (FastAPI)
- worker (Celery)

Core components:

Frontend:
- Next.js
- Tailwind
- shadcn/ui

Backend:
- Python 3.13+
- FastAPI
- PostgreSQL
- Redis
- Celery

Infra:
- Docker Compose

Bounded Contexts:
- Identity
- Forum
- Guide
- Catalog
- Reputation
- Search
- Moderation

Rules:
- Domain logic is isolated
- No business logic in controllers
- API is thin
- Workers handle async tasks

Data flow:
Client → API → Domain → Repository → DB

Async:
API → Redis → Celery → Worker → DB