# DDD Rules

Use Domain Driven Design.

Domains:
- Identity
- Forum
- Guide
- Catalog
- Reputation
- Search
- Moderation
- Advertising

Each domain must have:
- Entities
- Value Objects
- Repositories
- Services
- Use Cases
- API layer separated from domain logic

Do not put business logic inside controllers/routes.
Do not let ORM models become the domain model.
Use clear boundaries between modules.
