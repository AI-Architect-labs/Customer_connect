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
- Storefront slug now; custom domains later.
- WhatsApp deep link now; official Business API/bot later.
- Guest order initiation now; customer identity/accounts later.
