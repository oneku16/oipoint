SHELL := /bin/bash

.PHONY: install dev build start lint typecheck test up down logs clean

install:
	npm install

dev:
	npm run dev

build:
	docker compose build

start:
	npm run start

up:
	docker compose up -d

down:
	docker compose down

logs:
	docker compose logs -f --tail=200

lint:
	npm run lint

typecheck:
	npm run typecheck

test:
	npm test

clean:
	rm -rf .next node_modules
