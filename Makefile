install:
	uv sync

check:
	uv run ruff check .

fix:
	uv run ruff check --fix .

test:
	uv run pytest -v

start:
	uv run uvicorn --reload app.main:app