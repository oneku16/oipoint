.PHONY: help install build up down logs migrate makemigrations flush seed test lint format shell worker run

PY := uv run

help:
	@echo "OiPoint backend make targets:"
	@echo "  install          uv sync (host machine)"
	@echo "  build            docker compose build api+worker"
	@echo "  up               docker compose up (db, redis, api, worker)"
	@echo "  down             docker compose down"
	@echo "  logs             docker compose logs -f"
	@echo "  migrate          alembic upgrade head"
	@echo "  makemigrations m=msg   alembic autogenerate revision"
	@echo "  flush            wipe DB volume + recreate schema (DESTRUCTIVE)"
	@echo "  seed             load CA demo data"
	@echo "  test             run pytest"
	@echo "  lint             ruff check"
	@echo "  format           ruff format"
	@echo "  shell            open a python shell with app context"
	@echo "  worker           run celery worker on host (needs redis available)"
	@echo "  run              run uvicorn on host"

install:
	uv sync

build:
	docker compose build

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f

migrate:
	docker compose run --rm api $(PY) alembic upgrade head

makemigrations:
	@if [ -z "$(m)" ]; then echo "usage: make makemigrations m=\"your message\""; exit 1; fi
	docker compose run --rm api $(PY) alembic revision --autogenerate -m "$(m)"

flush:
	docker compose down -v
	docker compose up -d db redis
	@echo "Waiting for DB..."; sleep 5
	docker compose run --rm api $(PY) alembic upgrade head
	docker compose run --rm api $(PY) python seed.py

seed:
	docker compose run --rm api $(PY) python seed.py

test:
	$(PY) pytest

lint:
	$(PY) ruff check app

format:
	$(PY) ruff format app

shell:
	$(PY) python

worker:
	$(PY) celery -A app.workers.celery_app:celery_app worker --loglevel=info

run:
	$(PY) uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
