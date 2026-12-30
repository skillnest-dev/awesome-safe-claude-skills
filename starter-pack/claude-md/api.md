# CLAUDE.md — backend API (Python + FastAPI)
<!-- Starter template from the SkillNest Starter Pack for Claude Code (https://skillnest.dev/starter-pack/).
     Written for FastAPI + SQLAlchemy + uv; the structure works the same for Express, NestJS or Go. -->

## Project
- <What the API serves and who calls it.>
- Python <3.12>, FastAPI, SQLAlchemy <2.x>, <Postgres>, Alembic migrations, dependencies managed with `uv`.

## Commands
- Install: `uv sync`
- Run: `uv run uvicorn app.main:app --reload`
- Tests: `uv run pytest` · one test: `uv run pytest tests/<file>.py::<test_name>`
- Lint + format: `uv run ruff check . && uv run ruff format .`
- Types: `uv run mypy app`
- New migration: `uv run alembic revision --autogenerate -m "<message>"`, then read it (autogenerate turns renames into drop+add and can miss enum/server-default changes). Apply: `uv run alembic upgrade head`.

## Where things live
- `app/routers/`: HTTP layer only (parse request, call a service, shape the response).
- `app/services/`: business logic. No FastAPI imports here.
- `app/models/`: SQLAlchemy models · `app/schemas/`: Pydantic request/response models.
- `tests/`: pytest; fixtures in `tests/conftest.py`; tests use a separate test database.

## How to work here
- Every endpoint has a Pydantic request and response model and at least one test for the happy path and one for bad input.
- Changing a model means a new Alembic migration in the same change.
- Services raise domain exceptions (`app/errors.py`); routers or exception handlers turn them into `HTTPException` with a clear `detail`. Never leak stack traces or SQL to clients.
- Run `uv run ruff check .`, `uv run mypy app` and `uv run pytest` for the changed modules before saying a task is done.

## Code style
- Type hints on every function. Prefer small pure functions in `services/`.
- Use `async def` only with async libraries (`AsyncSession`, `httpx.AsyncClient`); with a sync `Session` use plain `def`. Never call blocking code inside `async def`.
- Log with `logging.getLogger(__name__)`; no `print`.

## Never
- Never build SQL by string formatting; use SQLAlchemy queries or bound parameters.
- Never edit an applied migration; add a new one.
- Never read or print real secrets; settings come from environment variables via `app/config.py`.
