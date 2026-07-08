.PHONY: run test lint

run:
	docker-compose up --build

test:
	uv run pytest

lint:
	uv run ruff check .
