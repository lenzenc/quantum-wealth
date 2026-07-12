.PHONY: install db-up db-down migrate migrate-new run

install:
	uv sync

db-up:
	docker compose up db -d

db-down:
	docker compose down

migrate:
	uv run alembic upgrade head

migrate-new:
	@read -p "Migration description: " desc; \
	uv run alembic revision --autogenerate -m "$$desc"

run:
	uv run uvicorn app.main:app --reload
