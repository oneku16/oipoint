# API Design

Style:
- REST (MVP)
- JSON only

Base:
`/api/v1`

Core endpoints:

Auth:
- POST /auth/register
- POST /auth/login

Forum:
- GET /threads
- POST /threads
- GET /threads/{id}
- POST /answers

Guide:
- GET /guide
- GET /guide/{country}

Catalog:
- GET /catalog
- GET /catalog/{id}
- POST /reviews

Profile:
- GET /users/{id}

Admin:
- POST /admin/verify
- DELETE /admin/thread

Rules:
- Use Pydantic schemas
- Validate everything
- Return consistent errors

Example response:
{
  "data": {},
  "error": null
}