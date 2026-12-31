# Knowledge Transfer Guide

## Start here when joining the project
1. Read root `README.md`.
2. Read `docs/PRODUCT_SPEC.md` to understand the user problem.
3. Read `docs/ARCHITECTURE.md` to understand system boundaries.
4. Read the `SPEC.md` inside the folder you will modify.
5. Read `DEPENDENCIES.md` before adding a library.
6. Use `/docs` on the backend for live API contracts.

## Folder-spec rule
Every meaningful folder has a `SPEC.md` with:
- Purpose.
- Responsibilities.
- Important files.
- Dependencies.
- Data/security considerations.
- Future extension points.

If the implementation no longer matches a spec, update both in the same change.

## Decision log
- Shared multi-tenant DB with `vendor_id`, not one physical DB per vendor.
- Storefront slug, plus a subdomain per shop when `SHOP_DOMAIN` is set; vendor-owned domains later.
- WhatsApp deep link now; official Business API/bot later.
- Guest order initiation now; customer identity/accounts later.

## Continue engineering work

Start with the [release checkpoint](PROJECT_STATUS.md). The [requirements matrix](TRACEABILITY.md) maps workflows to implementation and tests. The [decision record](DECISIONS.md) explains session, hosting, moderation and WhatsApp choices. The prior product requirement and engineering brief are preserved under `docs/source`. Review Git changes against the recovered baseline before touching user work.

Run the Python suite and the folder-spec check from the root. Build the frontend before running the separate browser suite in `tests`. The browser fixture owns its temporary services, database and uploads. The [operations guide](OPERATIONS.md) describes the distinct PostgreSQL import, rollback and restore rehearsal. See [security](SECURITY.md) for operator access and [WhatsApp](WHATSAPP.md) for sender and image behavior.

## First-release additions

- Order rules are in `apps/backend/app/services/lifecycle.py`. Change statuses there, then update the button names in `OrdersPanel.tsx`.
- Tracking access is in `services/tracking.py`. Read the tracking section of [security](SECURITY.md) before changing it.
- Schema revisions are frozen in `scripts/schema_v1.py` and `schema_v2.py`. Add `schema_v3.py` for the next change.
- `conftest.py` forces a test configuration, so tests never read `.env` or a real database.
- The GitHub repository previously held AgriConnect, a separate Next.js and Firebase application. Its history remains in Git.
- Shop addresses: `apps/frontend/proxy.ts` decides which site a request is for and passes the shop in a header. Pages read it with `currentShop()`. To try it locally, set `SHOP_DOMAIN=shops.localhost:3000` for both services.
