# Backend Rules

Use FastAPI, PostgreSQL, Redis, Celery.

Backend principles:
- DDD structure.
- Clear use cases.
- Pydantic schemas for API input/output.
- SQLAlchemy.
- Alembic migrations.
- Background jobs for AI tagging, indexing, reputation updates.
- No business logic in routes

Required modules:
- identity
- forum
- guide
- catalog
- reputation
- search
- moderation

Every endpoint must have:
- validation
- error handling
- tests
