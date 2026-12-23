# Security and operator access

## Boundaries

Storefront identity, business location and catalogue data are public. Vendor email, credentials, order contact details, notes and addresses belong on authenticated paths. Treat backups as customer data. Restrict host access, encrypt off-host copies, and decide retention and deletion periods with the product owner before public onboarding. Anyone holding a public product image URL may retain a copy.

Vendor ownership is derived from the authenticated session. SQLAlchemy parameterizes database queries. React renders text, and the application validates URL schemes used for media or external navigation. FastAPI validates write payloads. CORS, browser request headers and origin validation protect cookie-authenticated writes. The signing key and database credentials belong in the deployment environment. Use a randomly generated production key and HTTPS. Changing the signing key or upgrading from the old token format requires a fresh sign-in.

## Moderation and account support

The trusted host operator can suspend a vendor by matching both the numeric vendor ID and the storefront slug. The command targets the database configured for that shell. Verify the environment and identifiers, record the business reason in a private operator log, then apply the authorized action. Example for a disposable vendor with ID 42:

```sh
python -m scripts.vendor_visibility suspend --id 42 --slug example-store
python -m scripts.vendor_visibility restore --id 42 --slug example-store
```

Suspension removes public discovery, revokes the owner's existing sessions and blocks authenticated vendor operations. Existing orders, uploads and product records are retained. Public image URLs can continue to resolve. Handle media takedowns separately under the owner's retention policy. Administrative operators require host/database access. An authenticated admin website, verified-business badge and self-service password recovery by email would require identity and policy decisions beyond the original product spec.

## Release review

- Review the API, cookie, tenant isolation, upload and order regression results in `PROJECT_STATUS.md`. Run them on each release.
- Keep the database and application ports private. Permit traffic through the intended proxy and provide a restricted route for operator SSH.
- Keep proxy and application logs free of request bodies, order URLs, login tokens, customer names and phone numbers.
- Limit accepted uploads and request rates. Monitor disk space, repeated failed sign-ins and failed readiness checks. Configure resource limits to suit the host.
- Recheck Python, Node and container dependencies before each deployment. Apply supported updates and rerun the workflow, migration and restore tests.
- Decide who handles abuse reports, privacy requests and backup recovery before admitting real businesses. Record and periodically rehearse that ownership.

## Tracking links

A tracking link is a bearer credential: whoever holds it can view progress and cancel an unanswered order. It carries 256 bits of randomness. The database stores only a SHA-256 digest, so a leaked backup does not reveal working links. The token sits in the URL fragment and travels in a request header, which keeps it out of page requests, proxy logs and referrers. The tracking response omits the customer's name, phone, address and note. There is no lookup by order number and phone, because both are guessable. A vendor can replace a lost link, which disables the earlier one. Since the vendor then knows the link, treat order feedback as an opinion rather than proof.

Browsers remember links in local storage on that device. The Track order page lets customers remove them, which matters on shared devices.

## Feedback and spam

Feedback is private by default. Submissions are rate limited, length limited, deduplicated by retry key and screened by a hidden field. Text is stored as entered, rendered only as text, and stripped of control characters in the operator tool. Set a retention period with the owner. `scripts/feedback.py delete` removes an entry permanently.

## Account recovery

Verify the vendor through a contact already on record, then run `python -m scripts.vendor_password --id 42 --slug example-store`. It prints a temporary password once and ends every session. Share it privately and ask the vendor to change it under Business profile.

## December 2026 review

| Area | Finding and control |
|---|---|
| Ownership | Vendor routes derive the business from the session. Two-vendor tests cover products, orders, tracking links and feedback. |
| Injection and XSS | Queries are parameterized. React escapes text. URL schemes are validated. A Content Security Policy limits script, connection, form and frame sources. |
| CSRF and CORS | Cookie writes need a custom header and an allowed origin. |
| Sessions and passwords | Cookies are HttpOnly, Secure in production and SameSite. Sessions are revocable. New passwords reject common choices. Password change and reset end other sessions. |
| Brute force | Per-address limits cover sign-in, registration, orders, tracking and feedback. Limits reset when the API restarts. |
| Token signing | The algorithm is fixed in code, so configuration cannot weaken it. |
| Uploads and paths | Images are decoded, bounded and re-encoded. Only generated names are served. |
| Transport | Caddy redirects to HTTPS and sends HSTS. |

Accepted limitations:

- Next.js needs inline bootstrap scripts, so the policy allows `'unsafe-inline'` for scripts. Nonces would close this at the cost of static rendering.
- Pillow 13.0.0 has advisory GHSA-rr9w-vmjp-9cg9 with no fixed release as of 23 December 2026. It needs ImageMath arithmetic on a crafted signed 32-bit TIFF. This application never uses ImageMath and opens only JPEG, PNG and WebP. Upgrade when a fix is published.
- This is an internal review. No independent penetration test has been done.
