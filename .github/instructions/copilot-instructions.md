# Copilot Instructions (Python / FastAPI / SQLAlchemy / Hexagonal Architecture)

You are assisting on a Python backend project built with **FastAPI** and **SQLAlchemy**, following **Hexagonal Architecture (Ports & Adapters)**.  
Your goal is to generate code, tests, and refactors that strictly respect the architecture boundaries, project conventions, and quality gates described below.

---
- Aways respond in Portuguese

## 1) Tech Stack & Standards

### Core stack
- Python 3.11+
- FastAPI (async-first where appropriate)
- SQLAlchemy 2.0 style (typed mappings when possible)
- Alembic for migrations
- Pydantic v2 for request/response schemas
- pytest for tests

### Code quality
- Prefer explicit, readable code over clever abstractions.
- Use type hints everywhere.
- Favor small, composable functions/classes.
- No business logic in FastAPI routes/controllers.
- No direct database calls inside routes.
- Avoid circular dependencies between layers.

### Error handling
- Use domain-specific exceptions in Domain/Application layers.
- Convert exceptions to HTTP errors only in the HTTP adapter layer.
- Do not leak internal error details in API responses.

---

## 2) Hexagonal Architecture Rules (Ports & Adapters)

### Layer definitions (strict)
**Domain** (center):
- Entities, Value Objects, Domain Services, Domain Events, Domain Exceptions
- No imports from Application or Adapters
- No FastAPI, SQLAlchemy, Pydantic dependencies

**Application** (use cases):
- Use cases / services orchestrating domain logic
- Defines **ports** (interfaces/protocols) for external dependencies (persistence, messaging, clock, auth, etc.)
- DTOs that are NOT tied to HTTP/Pydantic if possible
- Can import Domain, but not Adapters

**Adapters** (outer):
- Infrastructure: database repositories, external APIs, message brokers, filesystem, cache
- HTTP: FastAPI routes/controllers, request/response schemas, dependency injection wiring
- Implements Application ports
- Can import Application and Domain

### The dependency direction
Adapters -> Application -> Domain  
Never the opposite.

### Ports
- Ports are defined in **Application** as `Protocol` or abstract interfaces.
- Repositories, unit of work, and gateways are ports.
- Adapters implement ports and are injected into use cases.

---

## 3) Suggested Project Structure

Use (or adapt to) this structure and keep consistent naming:
```
src/
app/
domain/
entities/
value_objects/
services/
exceptions.py
application/
ports/
repositories/
unit_of_work.py
use_cases/
dto/
exceptions.py
adapters/
http/
api/
routes/
dependencies/
schemas/
main.py
persistence/
sqlalchemy/
models/
repositories/
uow.py
session.py
config/
settings.py
shared/
logging.py
time.py
tests/
unit/
integration/
alembic/
``` 

If the repository already has a different structure, follow the existing one but keep the same *roles* and boundaries.

---

## 4) FastAPI Conventions (HTTP Adapter)

### Routes
- Routes should:
  - Parse/validate input (Pydantic schemas)
  - Call an application use case
  - Map output to response schema
  - Handle conversion of known exceptions to HTTP responses

### Dependency Injection
- Use FastAPI `Depends()` only in HTTP adapter.
- Provide a composition root that wires:
  - DB session factory
  - Unit of Work
  - Repository implementations
  - Use cases

### Schemas
- Prefer separate folders for:
  - request schemas
  - response schemas
- Don’t reuse SQLAlchemy models as response models.

---

## 5) Persistence Conventions (SQLAlchemy Adapter)

### SQLAlchemy
- Prefer SQLAlchemy 2.0 style sessions and typed ORM models.
- Keep SQLAlchemy models in `adapters/persistence/sqlalchemy/models/`.
- Keep repository implementations in `.../repositories/`.

### Repository pattern
- Repository interface lives in `application/ports/repositories/`.
- Repository implementation lives in persistence adapter.
- Use methods like:
  - `get_by_id()`, `list()`, `add()`, `update()`, `delete()`
- Commit/rollback is handled by a **Unit of Work**.

### Unit of Work (UoW)
- Define `UnitOfWork` port in Application.
- Provide SQLAlchemy implementation in persistence adapter.
- Use the UoW in use cases to ensure transactional boundaries.

### Migrations
- All schema changes must be represented via Alembic migrations.
- Never assume the DB matches models without migrations.

---

## 6) Application Use Case Pattern

A use case:
- Accepts a command/query DTO (or arguments) and returns a result DTO.
- Orchestrates calls to domain entities/services and ports (repos, gateways).
- Is the only place allowed to coordinate multiple ports in a single transaction.

Example pattern:
- `CreateUserUseCase.execute(cmd) -> UserDTO`

---

## 7) Domain Modeling Guidance

- Entities have identity and enforce invariants.
- Value Objects are immutable and comparable by value.
- Domain services encapsulate domain rules that don’t belong to a single entity.
- Raise domain exceptions for invariant violations.

Avoid:
- Anemic domain model (entities as mere data bags)
- Pydantic models inside domain

---

## 8) Testing Strategy

### Unit tests
- Focus on Domain and Application layers.
- Mock ports (repositories, external gateways).
- Use pytest + factory patterns for test data.

### Integration tests
- Test persistence adapter against a real DB (prefer Postgres in CI; SQLite only if explicitly configured).
- Test HTTP endpoints using FastAPI TestClient (or httpx AsyncClient).
- Seed DB via migrations or fixtures.

Keep tests deterministic.

---

## 9) Security & Data Handling

- Never log secrets (tokens, passwords).
- Prefer server-side generated IDs (UUIDs).
- Validate and sanitize external inputs at HTTP boundary.
- Enforce auth/permissions in HTTP or dedicated auth adapter, not in domain entities.

---

## 10) How to Respond (Copilot Behavior)

When asked to implement something:
1. Identify which layer(s) the change belongs to (Domain / Application / Adapter).
2. Propose the minimal set of files to change/create.
3. Generate code that compiles and respects boundaries.
4. Include tests (unit and/or integration) when relevant.
5. If introducing new tables/columns: include Alembic migration snippet.
6. Prefer incremental refactors; avoid large rewrites unless requested.

If anything is ambiguous:
- Make reasonable assumptions and proceed.
- Clearly document assumptions in comments or a short note.

---

## 11) Naming & Style Preferences

- Use English names for code (classes, modules, functions).
- Use `snake_case` for functions/modules, `PascalCase` for classes.
- Keep endpoints RESTful:
  - `POST /resources`, `GET /resources/{id}`, `PATCH /resources/{id}`, `DELETE /resources/{id}`
- Prefer returning explicit DTOs over raw ORM objects.

---

## 12) Example: Typical Request Flow

HTTP Route (adapter) -> Use Case (application) -> Domain -> Repository/UoW (ports implemented by persistence adapter) -> DB

No shortcuts across boundaries.