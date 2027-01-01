# Requirement traceability

The original brief is in `docs/source/CUSTOMER_CONNECT_v0.1.docx` and the first-release brief in `docs/source/FOUNDER_BRIEF_2026-12-23.md`. The adopted MVP scope is in `PRODUCT_SPEC.md`. Actual execution results and release gates are in `PROJECT_STATUS.md`.

| Requirement | Implementation | Verification |
|---|---|---|
| Register, sign in, sign out, maintain business profile and logo | `api/routes/auth.py`, `vendors.py`, `app/vendor` | `test_workflows.py` session, contact and logo checks, browser registration, profile edit, logo upload and removal, and re-login |
| Brand Board, search, price sort, storefront, video link | `repositories/products.py`, `api/routes/vendors.py`, `app/brand-board`, `app/stores`, `app/page.tsx` | API search and storefront regressions; browser discovers seller and searches marketplace; vendor-supplied video provider requires its own playback check |
| Product details, prices, photo, availability, catalogue CRUD | `schemas/product.py`, `services/media.py`, `app/products`, `app/vendor/dashboard` | API upload, ownership and stock conflict tests; browser publish/upload/edit/view/retire |
| Guest ordering, vendor handoff and image link | `api/routes/orders.py`, `services/whatsapp.py`, `OrderButton.tsx` | Unit and API tests decode link and compare photo URL, phone, total and reference. Browser inspects WhatsApp destination. |
| Order inbox, status, retry safety and isolation | `models/order.py`, `routes/orders.py`, `api/deps.py` | API tests with two sellers and repeated/conflicting keys; browser updates status |
| Secure order tracking with timestamps | `services/tracking.py`, `services/lifecycle.py`, `models/order_event.py`, `app/track` | `test_tracking.py` access, transitions, privacy and replacement links. Browser follows an order to delivery. Rehearsal races cancel against confirm on PostgreSQL. |
| Service enquiries | `kind` on products and orders, `OrderButton.tsx`, `OrdersPanel.tsx` | `test_tracking.py` service steps. Browser enquires with a preferred date and cancels. |
| Private customer and vendor feedback | `routes/feedback.py`, `FeedbackForm.tsx`, `scripts/feedback.py` | `test_tracking.py` sharing, duplicates and spam field. Browser sends all three forms. Rehearsal lists feedback as operator. |
| Filters by type, category and price | `repositories/products.py`, `app/page.tsx` | API filter tests and browser category and price checks |
| Password change and assisted recovery | `routes/auth.py`, `PasswordForm.tsx`, `scripts/vendor_password.py` | API tests, browser change and re-login, rehearsal reset |
| Shop's own web address | `lib/shop.ts`, `proxy.ts`, `app/layout.tsx`, `services/slug.py`, `scripts/trial_server.py` | `test_slug.py`, `test_runtime.py`. Browser searches, orders, tracks and cancels on a shop subdomain and checks redirects and old links. |
| Accessibility | Labels, focus, native radios, status messages | axe-core WCAG 2.2 A/AA checks on every captured screen. No manual screen-reader test. |
| Responsive workflows, feedback and navigation | `app/globals.css`, `Catalogue.tsx`, loading, error and not-found routes | Browser tests desktop and phone layouts, invalid price, success, logged-out redirect and empty search |
| Sessions, validation, abuse limits and moderation | `core`, `schemas`, `scripts/vendor_visibility.py` | `test_runtime.py`, `test_workflows.py`, `tests/test_vendor_visibility.py` |
| Migration, consistency, backup and recovery | `scripts/migrate.py`, `schema_v1.py`, `schema_v2.py`, `import_sqlite.py`, `release.py`, Compose volumes | `tests/test_migrations.py`, `scripts/rehearse.py`, operator drill before live cutover |
| Self-hosting, health and rollback | `compose.production.yml`, `infra`, `scripts/release.py` | Docker image build, Compose rehearsal, readiness, rollback and restore checks |
| Continuity and KT | `AGENTS.md`, folder SPECs, `docs`, `infra/docker/README.md` | Repository contract tests, folder-spec check, baseline and release history |

Backend paths are relative to `apps/backend/app`, UI paths to `apps/frontend`, and backend test names to `apps/backend/tests`. Mandatory customer accounts, in-platform payments, courier quotes, domains owned by individual vendors, geocoded distance and conversation storage remain future scope documented in the MVP handover.
