# Implementation history

## Recovered MVP 0.1

Commit `096b9d4` records the original source snapshot. The original local folder did not have Git history. The snapshot includes the original Word requirement, documentation and folder specifications. Local environment values, databases, existing product photos and build caches were excluded.

## Release engineering · December 2026

| Area | Change from the recovered baseline |
|---|---|
| Identity | Moved browser auth to HttpOnly cookies and server-tracked revocable sessions. Kept bearer mode for API clients and compatibility with stored password hashes. Added origin controls and active-account checks. |
| Discovery | Added product detail, effective-price sorting, stock and city filters, bounded lists, searchable business directory and per-store catalogue search. |
| Seller workspace | Added profile and demonstration link editing, catalogue update and retirement, availability, reusable photo upload, paginated inbox and logout. |
| Guest ordering | Added an explicit receipt and handoff step, retry keys, transactional validation and the product image URL in shareable WhatsApp text. |
| Media and safety | Validated decoded image contents, limited byte and pixel counts, re-encoded images, restricted served paths and derived managed URLs from configuration. Added rate and body limits, fail-closed production settings and structured request diagnostics. |
| UI | Introduced a shared visual system, mobile catalogue and workspace, accessible labels, loading, error and empty states. A 360 px screenshot review prompted a navigation and logout spacing adjustment. |
| Data and operations | Added versioned SQLite/PostgreSQL migrations, non-destructive import, multi-service Docker/Caddy stack, separate database roles, controlled deployment, backup, restore, rollback and nightly backup units. Added local reversible seller suspension. |
| Verification | Added API, isolation, production settings, migration, moderation, browser and recovery checks. Fixed a backup resume failure caught by the Compose rehearsal. Patched the frontend framework after an advisory audit and rebuilt the application. |
| Handover | Updated original KT and architecture, folder specs, dependency map and product assumptions. Added decisions, traceability, operations, security, browser evidence and a release checkpoint. |

## First release 0.3.0 · December 2026

| Area | Change |
|---|---|
| Order tracking | Added private tracking links, a timestamped timeline, notes, customer cancellation, saved orders and replacement links. |
| Services | Added service listings and enquiries with their own steps, starting prices and preferred dates. |
| Feedback | Added private platform, vendor and order feedback, optional sharing with the vendor and an operator review tool. |
| Discovery | Added category links, type, category and price filters, Brand Board category search, page titles and link previews. |
| Vendor workspace | Added totals, open and finished views, one-tap next steps, customer chat, store link copying, shared feedback and password change. |
| Security | Added a Content Security Policy and HSTS, fixed the token algorithm in code, blocked common passwords, ended sessions on password change and extended rate limits. |
| Data | Added additive schema revision 2, automatic local copies before upgrades and imports from all earlier versions. |
| Live-site fixes | The home headline is sized from its own column so words never split. The product form shrinks photos to 1920 px in the browser, so large phone photos upload. |
| Trial hosting | Added a single-container trial for Render and Neon, optional photo storage in the database (schema revision 3) and a trusted visitor-address header for rate limits. |
| Shop logo | Vendors upload a logo from their device instead of pasting a web link. Existing linked logos still show. |
| Names and cards | Product and shop names no longer break at a hyphen or get squeezed. Phones show products two to a row. A missing location is left out, and vendors without a city are asked to add one. |
| Shop addresses | With `SHOP_DOMAIN` set, each shop opens at its own subdomain under its own name. Existing links are unchanged. |
| Verification | Isolated tests from private settings. Added accessibility checks and extended the browser and deployment rehearsals. |

Use `git diff 096b9d4..HEAD` for the file-level release history and `git status --short` for later uncommitted work. See [release evidence](PROJECT_STATUS.md) for tested environments and outstanding launch gates.
