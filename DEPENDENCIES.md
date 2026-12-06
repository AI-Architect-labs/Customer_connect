# Dependency Ownership Map

This file answers **which folder needs which library and why**. The root `requirements.txt` is the installable Python dependency file; this document adds the frontend and operational context.

| Folder | Runtime / library | Why it exists |
|---|---|---|
| `apps/backend/app/api` | FastAPI, Pydantic | HTTP endpoints and request/response validation |
| `apps/backend/app/core` | pydantic-settings, PyJWT, Python hashlib/secrets | Environment configuration and vendor authentication |
| `apps/backend/app/db` | SQLAlchemy, psycopg | Database sessions and PostgreSQL compatibility |
| `apps/backend/app/models` | SQLAlchemy | Persistent data models |
| `apps/backend/app/services` | Python stdlib | Normalize phone digits and generate WhatsApp deep links |
| `apps/backend/tests`, `tests` | pytest, httpx, pytest-cov | Unit/API testing |
| `scripts` | Python stdlib, ruff | Developer automation and repository checks |
| `apps/frontend` | Next.js, React, TypeScript | Web experience and server-rendered vendor storefronts |

## Dependency rule

Do not add a package because it is convenient. Add it only when a folder owns a clear use case. When adding a dependency:

1. Add Python packages to root `requirements.txt` under the consuming-folder section, or Node packages to `apps/frontend/package.json`.
2. Update this file.
3. Update the relevant folder's `SPEC.md` if responsibility changes.
