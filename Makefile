.PHONY: build up down logs seed migrate test-backend test-frontend test reset

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

seed:
	docker compose --profile seed run --rm seed

migrate:
	docker compose run --rm api alembic upgrade head

test-backend:
	cd oipoint-backend && uv run pytest

test-frontend:
	cd oipoint-frontend && npm run typecheck && npm test

test: test-backend test-frontend

reset:
	docker compose down -v
	docker compose up -d db redis
