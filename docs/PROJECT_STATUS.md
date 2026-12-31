# Product readiness and continuation checkpoint

## 23 December 2026 · first release 0.3.0

**Assessment:** the software is ready for a private staging deployment and a small pilot rehearsal. It is not live. A public launch still needs the founder decisions and infrastructure listed below.

| Check | Actual result |
|---|---|
| Python tests | 33 passed. One upstream httpx deprecation warning. |
| Static checks | Ruff, folder specs, documentation links and TypeScript passed. |
| Production build | Next.js 16.5.0 build passed. |
| Browser | Desktop Chrome passed the full vendor and customer journey at 1280, 390 and 360 px: registration, listing, search, filters, order, tracking to delivery, replacement link, service enquiry and cancellation, three feedback forms, password change and retirement. The WhatsApp link was inspected, never opened. |
| Accessibility | axe-core found no WCAG 2.2 A/AA violations on the captured screens. It cannot detect every issue. |
| Search timing | p95 was 39 ms for 24 loopback requests with one product. This is not a load test. |
| Deployment rehearsal | Passed with Docker, Caddy and PostgreSQL 16. Covers a revision 1 to 2 upgrade, legacy import, eight simultaneous copies of one order creating one record, cancel against confirm, tracking, feedback review, password reset, log privacy, backup, restore and two-release rollback. |
| Existing data | A copy of the owner's local database upgraded to revision 2 with every existing row unchanged. The original was not modified. |
| Dependencies | npm audit found no known vulnerabilities. pip-audit found one in Pillow 13.0.0, with no fixed release. The affected feature is not used. See [security](SECURITY.md). |

Failures found and fixed in this pass: a restore could connect while PostgreSQL was still finishing first-time setup; tests read the private `.env`; tests shared a registration limit; history entries and the current step were drawn incorrectly; the new rehearsal first called a wrong registration path.

Not verified: physical phones, Safari and Firefox, screen readers, sustained load, public certificates, real WhatsApp delivery, off-host backups and an independent security test.

### Trial package

The trial container was run locally with 512 MB and 0.1 CPU, against PostgreSQL 16. It used 158 MB. Registration, a 12-megapixel photo, an order and tracking worked, and all survived a restart. Waking took 84 to 87 seconds and the photo took 19 seconds. Python tests now total 36 passed. See [the trial guide](FREE_TRIAL.md).

### Shop addresses, 31 December 2026

40 Python tests, Ruff, folder specs, the production build and the browser journey passed. In Chrome, a made-up shop was opened at its own subdomain, searched, ordered from, tracked and cancelled, with axe checks. The standalone web server also answered correctly for `customer-connect.in`, `www`, a shop, an unknown shop and the `onrender.com` host name. Sign-in worked on both main addresses and was refused on a shop address.

Not verified: real DNS, certificates and Render's wildcard routing. Docker Desktop did not start on the owner's laptop, so the trial image was built only by GitHub Actions. The domain is not connected yet.

### Before a public launch

1. Choose and approve a Linux host and a domain, then point DNS at the host.
2. Generate production secrets and store a recovery copy.
3. Set up encrypted off-host backups, uptime and disk alerts, and rehearse a restore on that host.
4. Publish a support contact, privacy notice and terms. Decide retention periods for orders and feedback.
5. Name who reviews feedback, verifies vendors and handles abuse reports.
6. Send one real WhatsApp order between consenting people and check the photo link from another phone.

An existing local installation must run `python -m scripts.migrate` once before the API starts.

## 7 December 2026 · local release verification

The recovered MVP is baseline commit `096b9d4`. The selected workspace was empty. Its source came from the local AI-digital-products/customer-connect directory, which had no Git history. The original credentials, database and uploaded customer media stayed in place.

| Workstream | Evidence and state |
|---|---|
| Product and KT recovery | Reviewed the original Word requirement, MVP specs, KT and application. Preserved independent vendor fulfilment, guest orders, Brand Board and stable store slugs. |
| API, storage and security | Implemented revocable sessions, owner checks, input and body limits, image re-encoding, idempotent guest orders, bounded lists, schema readiness and structured request logs. |
| Web and workflows | Delivered responsive discovery, per-store search, standalone product detail, catalogue/profile management, image upload and customer receipt with WhatsApp review. |
| Automated validation | 17 Python tests passed. Ruff, compileall, folder-spec checks and the patched Next.js 16.5.0 production build passed. npm audit reported zero known production vulnerabilities and pip-audit reported no known vulnerabilities in the production Python lockfile. The test client emitted one upstream httpx deprecation warning. |
| Browser | Chrome and Edge each passed a full synthetic seller/guest lifecycle, including invalid price, registration, profile and catalogue edits, image display, order, logout, sign-in, retirement and an empty search. Five [desktop/mobile screenshots](verification/SPEC.md) document the UI. Checked the final navigation at 360 px. Local API search returned 24/24 successes per run at concurrency four with one product. Final p95 was 64 ms in the Chrome run and 106 ms in the Edge run. These samples describe the local fixture. |
| Deployment | Private Docker release rehearsal passed on the local Linux engine. Built the API and standalone web images, started Caddy and PostgreSQL 16, and checked marketplace, Brand Board, storefront and readiness over HTTP. Imported a synthetic legacy SQLite snapshot, preserved all four business tables and verified the next order ID. |
| Recovery | Restored PostgreSQL and media into fresh volumes, verified the order total, vendor count and media bytes, and rejected a restore into populated storage. Deployed a second release, rolled back to the original API/web image IDs and verified order retention. The rehearsal fixed an API restart issue after backup and cleaned up its disposable resources. |
| Engineering checkpoint | Implementation, tests, screenshots, CI configuration and KT are recorded in commit `ecca471`. Local release verification is complete. The next executable task requires the owner's approved target environment and domain. |

## Verification scope

The production Next.js build and standalone TypeScript check passed. The source checkout passed the folder-spec, documentation-link and diff hygiene checks. GitHub Actions is configured to repeat the tests and rehearsal on push. Hosted CI execution remains unverified. Browser tests ran on Windows desktop Chrome and Edge with responsive viewport emulation. Physical phones, Safari, public TLS issuance, external WhatsApp delivery and off-host restore operations still require target-environment checks.

## Launch prerequisites

The owner must authorize a public release and supply the chosen Linux host, domain, DNS access and production secrets. Configure an off-host encrypted backup destination and monitor, rehearse recovery on that host and confirm a public product photo from a separate device. The handoff has been validated locally without sending a real message. Paid messaging, customer conversations and delivery receipts are outside the current click-to-chat integration.

## Historical MVP 0.1

The baseline provided registration/login, vendor-profile and product endpoints, single-image upload, marketplace search, Brand Board, storefront, guest order creation and a vendor inbox. Production hardening, verified deployment and browser workflow coverage were previously listed as future work. Use Git to compare the baseline with the release. Refer to the [traceability matrix](TRACEABILITY.md), [decisions](DECISIONS.md) and [operations guide](OPERATIONS.md).
