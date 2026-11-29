.PHONY: install up down lint fmt typecheck test test-integration check health

install:            ## Install deps + pre-commit hooks
	uv sync
	uv run pre-commit install

up:                 ## Start Qdrant + Neo4j
	docker compose up -d --wait

down:               ## Stop infrastructure (data volumes are kept)
	docker compose down

lint:
	uv run ruff check .
	uv run ruff format --check .

fmt:
	uv run ruff check --fix .
	uv run ruff format .

typecheck:
	uv run mypy src tests

test:               ## Unit tests only (no services needed)
	uv run pytest -m "not integration"

test-integration:   ## Needs `make up`
	uv run pytest -m integration

check: lint typecheck test   ## Everything CI runs

health:             ## Ping every backing service
	uv run hippo health
