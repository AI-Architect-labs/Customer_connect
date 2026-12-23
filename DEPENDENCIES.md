# Dependency ownership

| Consumer | Packages and purpose |
|---|---|
| Backend API and schemas | FastAPI, Uvicorn, Pydantic, pydantic-settings, email-validator and python-multipart provide HTTP, schema validation, settings and upload parsing. |
| Identity | PyJWT and standard-library secrets/hashlib issue session tokens and hash passwords. |
| Database and migrations | SQLAlchemy, psycopg and SQLite support one application model and versioned SQL migrations. PostgreSQL runs in the production stack. |
| Media and WhatsApp | Pillow validates and re-encodes product photos. Standard-library URL parsing and encoding create the text handoff. |
| Web | Next.js App Router, React, React DOM and TypeScript. npm ci installs the committed frontend lockfile. |
| Verification | pytest, httpx, pytest-cov and Ruff support Python checks. The separate tests/package-lock.json pins playwright-core for installed Chromium browsers and axe-core for accessibility checks. |
| Operations | Caddy, Docker Compose, PostgreSQL clients in the database container, Python standard library and systemd backup units. |

requirements.txt defines supported Python dependency ranges. infra/docker/runtime.lock pins the production runtime. Update both after compatibility testing. Keep browser test dependencies separate from production images. Commit lockfile changes with build, advisory and workflow evidence.

The trial uses Render and Neon as hosting services. The application has no code dependency on either.
