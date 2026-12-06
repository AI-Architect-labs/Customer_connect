# Project Status — MVP 0.1

## Working backend flow
Vendor registration/login → vendor profile → product creation → optional product image upload → public marketplace search → public vendor storefront → customer order → WhatsApp handoff → vendor order inbox → order status update.

## Working web routes
- `/` — marketplace/search.
- `/brand-board` — vendor directory.
- `/stores/{slug}` — public vendor-specific storefront.
- `/vendor/register` — vendor onboarding.
- `/vendor/login` — vendor authentication.
- `/vendor/dashboard` — product/order management.

## Ready for local development
- SQLite default.
- PostgreSQL through `DATABASE_URL` and Docker Compose.
- Local product media storage under `data/uploads`.
- Swagger/OpenAPI under `/docs`.

## Next production-hardening phase
Secure HttpOnly sessions, migrations (Alembic), managed PostgreSQL, cloud media storage, structured logging, rate limiting, audit logs, backups, CI/CD, WhatsApp Business API decision, and deployment/domain strategy.
