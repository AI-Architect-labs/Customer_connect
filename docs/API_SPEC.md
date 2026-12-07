# API specification

FastAPI publishes request fields, response types and constraints at `/openapi.json`. Interactive local documentation is at `/docs`. Routes below use the `/api/v1` prefix.

| Method | Route | Contract |
|---|---|---|
| GET | `/health`, `/ready` | Liveness and database/schema readiness |
| POST | `/auth/register/vendor`, `/auth/login` | Create owner and store or sign in. Browser mode sets cookie. API clients receive bearer credentials. |
| POST | `/auth/logout` | Revoke current session and expire cookie |
| GET | `/vendors/brand-board` | Active businesses, filter by q, city and business_type |
| GET, PATCH | `/vendors/me` | Read or edit authenticated business and private contact fields |
| GET | `/vendors/{slug}`, `/vendors/{slug}/products` | Public store and catalogue. Products accept q. |
| GET | `/products`, `/products/{id}` | Search or read product with vendor. Search by q, city, business_type, stock_status and sort (newest, price_asc, price_desc). |
| GET | `/products/vendor/mine` | Owner catalogue |
| POST | `/products` | Create listing with selling price and optional offer, market and original prices |
| PATCH, DELETE | `/products/{id}` | Update or retire owned listing |
| POST | `/products/{id}/image` | Multipart image field, JPEG/PNG/WebP, up to 5 MiB and 16 megapixels |
| POST | `/orders` | Guest order for an available listing. Returns reference, prices and WhatsApp URL. Optional Idempotency-Key UUIDv4 allows retries with identical details. |
| GET | `/orders/vendor` | Owner inbox with customer-supplied contact details |
| PATCH | `/orders/{id}/status` | Owner sets initiated, confirmed, packed, out_for_delivery, delivered or cancelled |

Lists accept offset (zero or greater) and limit (1–100). Login and registration with `X-Requested-With: CustomerConnect` select cookie mode. Cookie writes send the same header and use a permitted origin. Other clients can send `Authorization: Bearer …`. Migrating from the recovered JWT format requires signing in again.

Responses include 401 for an expired session, 403 for inactive vendor or untrusted cookie write, 404 for inaccessible items, 409 for unavailable stock or conflicting requests, 413/415 for invalid uploads, 422 for validation and 429 for a rate limit. Error bodies use `detail`. Order creation confirms local persistence. Message delivery requires user action in WhatsApp.
