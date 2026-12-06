# Architecture

## Shape

```text
Browser / Mobile Web
        |
        v
Next.js frontend  ---- public/server fetch ----> FastAPI backend
                                                |
                                                v
                                         SQLAlchemy ORM
                                                |
                              SQLite (local) / PostgreSQL (team/prod)
                                                |
Order creation ---------------------------------+
        |
        v
WhatsApp deep link -> direct customer/vendor conversation
```

## Multi-vendor data model
A shared database is used with `vendor_id` ownership keys on vendor-owned data. This is easier to operate and scale than one physical database per vendor while still preserving logical data isolation. If hard tenant isolation becomes a regulatory/business requirement, the persistence strategy can be revisited.

## Vendor-specific website
The MVP maps a store to `/stores/{vendor_slug}`. This provides a stable tenant-specific web location now. A future edge/domain-routing layer can map `vendor-domain.com` to the same slug without rewriting product logic.

## Backend boundaries
- `api/`: HTTP only.
- `schemas/`: input/output contracts.
- `models/`: persistence shapes.
- `repositories/`: repeatable database access patterns.
- `services/`: business logic that is not HTTP or database plumbing.
- `core/`: settings and security primitives.

## Frontend boundaries
- `app/`: routes and UI composition.
- `lib/`: API client and shared TypeScript contracts.

## Media storage
Local development stores uploaded product images in `data/uploads` and serves them at `/media`. This keeps the MVP runnable without cloud credentials. Production should use managed object storage and CDN delivery.

## Security baseline
Passwords are hashed; access is via bearer JWT; write operations are vendor-scoped. Production must replace the default JWT secret, terminate TLS, use managed PostgreSQL, add rate limiting, add audit logs, and use secure secret management.
