# Product readiness and continuation checkpoint

## 7 December 2026 · local release verification

The recovered MVP is baseline commit `096b9d4`. The selected workspace was empty. Its source came from the local AI-digital-products/customer-connect directory, which had no Git history. The original credentials, database and uploaded customer media stayed in place.

| Workstream | Evidence and state |
|---|---|
| Product and KT recovery | Reviewed the original Word requirement, MVP specs, KT and application. Preserved independent vendor fulfilment, guest orders, Brand Board and stable store slugs. |
| API, storage and security | Implemented revocable sessions, owner checks, input and body limits, image re-encoding, idempotent guest orders, bounded lists, schema readiness and structured request logs. |
| Web and workflows | Delivered responsive discovery, per-store search, standalone product detail, catalogue/profile management, image upload and customer receipt with WhatsApp review. |
| Automated validation | 17 Python tests passed. Ruff, compileall, folder-spec checks and the patched Next.js 16.5.0 production build passed. npm audit reported zero known production vulnerabilities and pip-audit reported no known vulnerabilities in the production Python lockfile. The test client emitted one upstream httpx deprecation warning. |
| Browser | Chrome and Edge each passed a full synthetic seller/guest lifecycle, including invalid price, registration, profile and catalogue edits, image display, order, logout, sign-in, retirement and an empty search. Five [desktop/mobile screenshots](verification/SPEC.md) document the UI. Checked the final navigation at 360 px. Local API search returned 24/24 successes per run at concurrency four with one product. Final p95 was 64 ms in the Chrome run and 106 ms in the Edge run. These samples describe the local fixture. |
| Deployment | Production stack, migration, SQLite import, CI, backup and rollback scripts are present. A rehearsal exposed a backup restart problem, which was fixed. Collect final end-to-end release/restore/rollback results before signing off. |
| Remaining work in this checkpoint | Collect final PostgreSQL recovery and image rollback evidence, then close the release checkpoint. Code, tests, screenshots and KT are ready for local handover. |

## Launch prerequisites

The owner must authorize a public release and supply the chosen Linux host, domain, DNS access and production secrets. Configure an off-host encrypted backup destination and monitor, rehearse recovery on that host and confirm a public product photo from a separate device. The handoff has been validated locally without sending a real message. Paid messaging, customer conversations and delivery receipts are outside the current click-to-chat integration.

## Historical MVP 0.1

The baseline provided registration/login, vendor-profile and product endpoints, single-image upload, marketplace search, Brand Board, storefront, guest order creation and a vendor inbox. Production hardening, verified deployment and browser workflow coverage were previously listed as future work. Use Git to compare the baseline with the release. Refer to the [traceability matrix](TRACEABILITY.md), [decisions](DECISIONS.md) and [operations guide](OPERATIONS.md).
