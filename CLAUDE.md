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
│   ├── base.py          # TimestampMixin + enum_check() helper
│   ├── enums.py         # str enums; stored by value, not ordinal
│   ├── address.py       # Address SQLModel table model (embedded in Firm)
│   ├── firm.py          # Firm SQLModel table model; FK + selectin rel to Address
│   ├── practice.py      # Practice SQLModel table model; FK → firm
│   └── advisor.py       # Advisor SQLModel table model; FK → firm, FK → practice
├── services/
│   ├── firm.py          # FirmService: create/read/update + count query
│   ├── practice.py      # PracticeService: create/read/update; validates firm FK
│   └── advisor.py       # AdvisorService: create/read/update; validates firm + practice FKs
└── handlers/
    ├── __init__.py      # aggregates all domain routers into api_router
    ├── firm.py          # /firms endpoints + /firms/{id}/practices, /firms/{id}/advisors
    ├── practice.py      # /practices endpoints + /practices/{id}/advisors
    ├── advisor.py       # /advisors endpoints
    └── schemas/
        ├── address.py   # AddressCreate / AddressRead DTOs
        ├── firm.py      # FirmCreate / FirmUpdate / FirmRead DTOs
        ├── practice.py  # PracticeCreate / PracticeUpdate / PracticeRead DTOs
        ├── advisor.py   # AdvisorCreate / AdvisorUpdate / AdvisorRead DTOs
        └── pagination.py  # PaginationParams dependency + Page[T] envelope
```

### Coding standards

#### Adding a new domain

1. **Model** — `app/models/<domain>.py`: subclass `TimestampMixin` with `table=True`. Add `__table_args__` with `enum_check(table, col, enum_cls)` for every enum column. Import the model in `app/models/__init__.py` so `SQLModel.metadata` is populated before Alembic runs.
2. **Enums** — add to `app/models/enums.py` as `str, Enum` subclasses. Values are English strings (not ordinals). The DB column must be `VARCHAR` + a `CheckConstraint` via `enum_check(table, col, enum_cls)` from `app/models/base.py` — never use native Postgres `ENUM` types.
3. **Schemas** — `app/handlers/schemas/<domain>.py`: define `<Domain>Base` (shared writable fields + `Field` constraints), `<Domain>Create(Base)`, `<Domain>Update(Base)` (same shape as Create — full representation for PUT), and `<Domain>Read` (adds `id`, `status` if applicable, `created_at`, `updated_at`). Use plain Pydantic `BaseModel`, not SQLModel, for DTOs.
4. **Service** — `app/services/<domain>.py`: `<Domain>Service(session: AsyncSession)`. All methods are `async` and work exclusively with domain models and primitives — **no imports from `handlers/` and no imports from `fastapi`**. The service layer is protocol-agnostic. Default signatures: `create(model) -> Model`, `get(id, status) -> Model`, `list(limit, offset, status) -> tuple[list[Model], int]`, `update(id, changes: dict[str, Any]) -> Model`. Add `delete(id) -> None` only when a delete endpoint is explicitly requested for that domain. List runs two queries — `select(func.count())` for the total, then `select(...).offset().limit()` for the page, both filtered by `status`. Raise domain exceptions from `app/core/exceptions.py` (e.g. `NotFoundError`) for missing records — **never** `HTTPException`. Internal helper `_get_or_raise(id)` fetches **without** a status filter and is used only by write paths (`create` re-fetch, `update`, and `delete` when present). Never commit or refresh outside the service.
5. **Handler** — `app/handlers/<domain>.py`: `APIRouter(prefix="/<domains>", tags=["<domains>"])`. Inject the session via `Depends(get_session)` and construct the service in a private `_service()` dependency. **Handlers own all DTO ↔ domain-model conversion**: build the domain model from `<Domain>Create` before calling `service.create`; call `data.model_dump()` (full dump, no `exclude_unset`) and pass the dict to `service.update`; wrap every domain model returned by the service in `<Domain>Read.model_validate(...)` before returning. No query logic in handlers, and **no try/except for domain errors** — the global exception handler in `app/main.py` translates them to HTTP status codes. **Default endpoint set is `POST` (create), `GET` (list), `GET /{id}` (get), and `PUT /{id}` (update) — DELETE is intentionally excluded.** Add a `DELETE /{id}` endpoint (→ 204, calls `service.delete`) only when explicitly requested for that domain. **Default to PUT for updates (full replacement)** — only add PATCH/partial-update when explicitly requested. For relationship traversal collection routes, see **Resource routing: nested vs. top-level** below.
6. **Register** — include the new router in `app/handlers/__init__.py`.
7. **Migration** — run `make migrate-new` to autogenerate; review the generated file to confirm the table, columns, and check constraints are correct before applying.

#### Resource routing: nested vs. top-level

Decide routing by the child's lifecycle and identity, not by the mere existence of a relationship.

A resource gets a **top-level route** (`/practices/{id}`) when ALL of these hold:
- It has a globally unique identity — the id alone is sufficient to locate it without knowing the parent.
- It can outlive or be reassigned away from its parent (a practice could move to a different firm).
- Consumers legitimately need to query it without parent context ("get practice 123", "list all practices across firms").

→ Scaffold it with its own router module + full CRUD, per the "Adding a new domain" steps above.

A resource is **nested** under its parent (`/firms/{id}/documents/{docId}`) when ANY of these hold:
- It is existence-dependent: deleting the parent makes the child meaningless (line items on an order, versions of a document).
- Its identity is only unique within the parent scope.
- It is never accessed except through the parent.

→ Its routes live in the parent's router module; handlers scope every query by the parent id.

**Rules that follow:**
- Relationship traversal is allowed as a **collection** route even for top-level resources: `GET /firms/{id}/practices` may exist as a filtered listing, but the canonical item route stays `GET /practices/{id}`. Never create `GET /firms/{id}/practices/{practiceId}` for an independent resource — one canonical URL per resource.
- Never nest more than one level deep. If you're tempted to write `/firms/{id}/practices/{id}/advisors/{id}`, the inner resource is independent — promote it to top-level.
- A nested resource's routes live in the parent's router module and its handlers must scope every query by the parent id (no fetching by child id alone).
- Traversal collection routes reuse the child service's existing `list(..., <parent>_id=...)` filter and behave as filtered listings — an unknown parent id returns an empty page, not a 404. They carry the same `?status` + pagination contract as the top-level list.
- When uncertain whether an entity is independent, default to top-level with a filtered collection route, and state the assumption.

#### Status filtering

For domains with a status column, statuses divide into **API-selectable** and **internal-only**:

- Define `<Domain>StatusFilter(str, Enum)` in `app/handlers/schemas/<domain>.py` containing only the statuses a client may request (e.g. `Active`, `Inactive`). Internal-only statuses such as `Archived` are **never** included — clients cannot request or receive them.
- All GET endpoints (by-id and list) accept `?status` typed as `<Domain>StatusFilter`, **defaulting to `Active`**. The handler converts it to the domain enum (`<Domain>Status(status_filter.value)`) before passing to the service.
- The service `get` and `list` methods filter by the supplied status. A by-id lookup that doesn't match the requested status raises `NotFoundError` (→ 404).
- **Write operations** (`update`, `delete`) and the internal `_get_or_raise` helper operate **by id only, without a status filter**, so internal tooling can act on any record regardless of status.

#### Validation

- **Format/type validation** (email format, length limits, non-negative AUM) — Pydantic `Field` constraints and `EmailStr` on the schema DTOs in `handlers/schemas/`. All writable schemas set `str_strip_whitespace=True` via `ConfigDict`.
- **Business rules** requiring DB state (e.g. cross-field or cross-record checks) — raise domain exceptions from `app/core/exceptions.py` in the service layer.
- **DB check constraints** are the last-resort safety net (e.g. `ck_firm_firm_type`, `ck_firm_status`), not a substitute for schema validation.

#### Embedded value objects

Some domains own a child record that has no endpoints of its own (e.g. `Address` owned by `Firm`). Conventions:

- The child model lives in its own `app/models/<child>.py` and is imported *before* the parent in `app/models/__init__.py` (FK ordering).
- The parent uses `Relationship(sa_relationship_kwargs={"lazy": "selectin"})` so the child loads automatically on every query — avoids lazy-load errors in async sessions.
- The child's DTO (`<Child>Create`, `<Child>Read`) lives in `app/handlers/schemas/<child>.py`. `<Domain>Create` and `<Domain>Update` embed `<Child>Create`; `<Domain>Read` embeds `<Child>Read`.
- The handler builds the child domain model from `data.<child>.model_dump()` and passes it to the parent constructor (`Firm(..., address=address)`).
- The service `update()` pops the nested dict (`changes.pop("<child>")`) and `setattr`s each field onto the already-loaded child instance.
- The service `create()` re-fetches the parent after commit (via `_get_or_404`) so the selectin-loaded child is present on the returned instance.

#### Other invariants

- **Domain exceptions** live in `app/core/exceptions.py` and subclass `DomainError`. HTTP translation is centralized in `app/main.py` exception handlers (`NotFoundError → 404`, etc.), keeping all services free of `fastapi` imports.
- **`updated_at`** is set exclusively by SQLAlchemy `onupdate=func.now()`. Never assign it in application code.
- **Pagination** — all list endpoints accept `?limit` (1–100, default 20) and `?offset` (default 0) via `PaginationParams` and return a `Page[T]` envelope: `{ items, total, limit, offset }`.
- **Async everywhere** — all DB calls use `await`. Never use synchronous SQLAlchemy sessions or engine operations.
