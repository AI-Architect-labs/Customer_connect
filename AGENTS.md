# Engineering Customer Connect

Work from the repository root. Read `docs/PRODUCT_SPEC.md`, the original requirement in `docs/source`, `docs/KNOWLEDGE_TRANSFER.md` and the affected folder specifications before changing behavior. Resume unfinished work from `docs/PROJECT_STATUS.md`.

- Keep the vendor as the seller and supplier. Customers discover a business, initiate an order, and continue the conversation themselves on WhatsApp.
- Derive vendor ownership from the authenticated principal on every write. Keep private order details and vendor login information out of public responses, screenshots and logs.
- Preserve legacy records, URLs, price snapshots and storefront slugs. Exercise migration and recovery on disposable databases first.
- Keep local development on loopback. Use synthetic vendors, isolated uploads and temporary databases for tests. Inspect generated WhatsApp handoff URLs locally.
- Update the affected SPECs, API contract, traceability table, decisions and test evidence in the same change. Distinguish static checks, local runtime checks and live infrastructure verification.
- Protect environment files, backups, media and database files from version control. Seek owner approval before spending money, publishing, sending messages, changing sensitive business policy or modifying important data irreversibly.
