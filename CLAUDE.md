# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Quantum Wealth is an AI-native platform that allows Financial Advisors to serve their clients.

## Tooling

This project uses [uv](https://docs.astral.sh/uv/) for Python environment and dependency management. Python 3.14 is required (pinned in `.python-version`).

```bash
uv sync                              # install/resolve the environment
uv add <pkg>                         # add a runtime dependency
uv add --dev <pkg>                   # add a dev dependency
uv run uvicorn app.main:app --reload # start the dev server (requires .env)
uv run alembic upgrade head          # apply migrations
uv run alembic revision --autogenerate -m "<description>"  # generate a migration
```

## Running locally

Copy `.env.example` to `.env` and point `DATABASE_URL` at a running Postgres instance, then:

```bash
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
# API docs: http://localhost:8000/docs
```

## Architecture

**Stack:** FastAPI · SQLModel · asyncpg · Alembic · Pydantic v2 · pydantic-settings · PostgreSQL 16

**Request flow:** `handlers/` → `services/` → SQLModel domain models via `AsyncSession`

```
app/
├── main.py              # FastAPI app; mounts handlers under /api/v1
├── core/
│   ├── config.py        # Settings from env (DATABASE_URL, API_PREFIX)
│   └── database.py      # async engine, get_session() FastAPI dependency
├── models/
│   ├── base.py          # TimestampMixin (created_at / updated_at via onupdate)
│   ├── enums.py         # str enums; stored by value, not ordinal
│   └── firm.py          # Firm SQLModel table model
├── services/
│   └── firm.py          # FirmService: CRUD + count query
└── handlers/
    ├── __init__.py      # aggregates all domain routers into api_router
    ├── firm.py          # /firms endpoints
    └── schemas/
        ├── firm.py      # FirmCreate / FirmUpdate / FirmRead DTOs
        └── pagination.py  # PaginationParams dependency + Page[T] envelope
```

### Coding standards

#### Adding a new domain

1. **Model** — `app/models/<domain>.py`: subclass `TimestampMixin` with `table=True`. Add `__table_args__` with `_enum_check()` for every enum column. Import the model in `app/models/__init__.py` so `SQLModel.metadata` is populated before Alembic runs.
2. **Enums** — add to `app/models/enums.py` as `str, Enum` subclasses. Values are English strings (not ordinals). The DB column must be `VARCHAR` + a `CheckConstraint` via `_enum_check(col, enum_cls)` — never use native Postgres `ENUM` types.
3. **Schemas** — `app/handlers/schemas/<domain>.py`: define `<Domain>Base` (shared writable fields), `<Domain>Create(Base)`, `<Domain>Update` (all fields `Optional`, no defaults), and `<Domain>Read` (adds `id`, `status` if applicable, `created_at`, `updated_at`). Use plain Pydantic `BaseModel`, not SQLModel, for DTOs.
4. **Service** — `app/services/<domain>.py`: `<Domain>Service(session: AsyncSession)`. All methods are `async`. List method runs two queries — `select(func.count())` for the total, then `select(...).offset().limit()` for the page. Update uses `model_dump(exclude_unset=True)` so only supplied fields are written. Raise `HTTPException(404)` for missing records. Never commit or refresh outside the service.
5. **Handler** — `app/handlers/<domain>.py`: `APIRouter(prefix="/<domains>", tags=["<domains>"])`. Inject the session via `Depends(get_session)` and construct the service in a private `_service()` dependency. Endpoints delegate entirely to the service — no query logic in handlers. Standard status codes: `POST` → 201, `DELETE` → 204, others → 200.
6. **Register** — include the new router in `app/handlers/__init__.py`.
7. **Migration** — run `make migrate-new` to autogenerate; review the generated file to confirm the table, columns, and check constraints are correct before applying.

#### Other invariants

- **`updated_at`** is set exclusively by SQLAlchemy `onupdate=func.now()`. Never assign it in application code.
- **Pagination** — all list endpoints accept `?limit` (1–100, default 20) and `?offset` (default 0) via `PaginationParams` and return a `Page[T]` envelope: `{ items, total, limit, offset }`.
- **Async everywhere** — all DB calls use `await`. Never use synchronous SQLAlchemy sessions or engine operations.
