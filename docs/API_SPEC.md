# API specification

FastAPI publishes request fields, response types and constraints at `/openapi.json`. Interactive local documentation is at `/docs`. Routes below use the `/api/v1` prefix.

| Method | Route | Contract |
|---|---|---|
| GET | `/health`, `/ready` | Liveness and database/schema readiness |
| POST | `/auth/register/vendor`, `/auth/login` | Create owner and store or sign in. Browser mode sets cookie. API clients receive bearer credentials. |
| POST | `/auth/logout` | Revoke current session and expire cookie |
| GET | `/vendors/brand-board` | Active businesses, filter by q, city and business_type |
| GET, PATCH | `/vendors/me` | Read or edit authenticated business and private contact fields. `shop_url` is the shop's own address, or null without `SHOP_DOMAIN`. |
| POST | `/vendors/me/logo` | Multipart image field. Same formats and limits as product images. |
| GET | `/vendors/{slug}`, `/vendors/{slug}/products` | Public store and catalogue. Products accept q. |
| GET | `/products`, `/products/{id}` | Search or read product with vendor. Search by q, city, business_type, category, kind (product, service), min_price, max_price, stock_status and sort (newest, price_asc, price_desc). |
| GET | `/products/vendor/mine` | Owner catalogue |
| POST | `/products` | Create listing with selling price and optional offer, market and original prices |
| PATCH, DELETE | `/products/{id}` | Update or retire owned listing |
| POST | `/products/{id}/image` | Multipart image field, JPEG/PNG/WebP, up to 5 MiB and 16 megapixels |
| POST | `/orders` | Guest order for an available listing. Returns reference, prices, WhatsApp URL and a private `tracking_token`. Services accept `preferred_date`. Optional Idempotency-Key UUIDv4 allows retries with identical details. |
| GET | `/orders/vendor` | Owner inbox with contact details, history and allowed next steps. Filter by state (open, finished) and kind. |
| PATCH | `/orders/{id}/status` | Owner sets an allowed next status with an optional `note`. Refuses changes to closed orders. |
| POST | `/orders/{id}/tracking-link` | Owner issues a replacement `tracking_token`. The earlier link stops working. |
| GET | `/orders/track` | Progress for the order matching the `X-Order-Token` header. Excludes customer contact details. |
| POST | `/orders/track/cancel` | Customer cancels, with an optional `reason`, while the order is at its first step |
| POST | `/orders/track/feedback` | One feedback entry per order. `share_with_vendor` defaults to false. |
| POST | `/feedback`, `/feedback/vendor` | Private platform feedback from a visitor or signed-in vendor |
| GET | `/feedback/received` | Order feedback shared with the signed-in vendor |
| GET | `/vendors/me/summary` | Owner's waiting, open and feedback totals |
| GET | `/products/categories` | Categories in the public catalogue with counts |
| POST | `/auth/password` | Change password after checking the current one. Ends other sessions. |

Lists accept offset (zero or greater) and limit (1–100). Login and registration with `X-Requested-With: CustomerConnect` select cookie mode. Cookie writes send the same header and use a permitted origin. Other clients can send `Authorization: Bearer …`. Migrating from the recovered JWT format requires signing in again.

Responses include 401 for an expired session, 403 for inactive vendor or untrusted cookie write, 404 for inaccessible items, 409 for unavailable stock or conflicting requests, 413/415 for invalid uploads, 422 for validation and 429 for a rate limit. Error bodies use `detail`. Order creation confirms local persistence. Message delivery requires user action in WhatsApp.

Stored product statuses are `initiated`, `confirmed`, `preparing`, `packed`, `out_for_delivery`, `delivered` and `cancelled`. Service statuses are `requested`, `accepted`, `scheduled`, `in_progress`, `completed`, `declined` and `cancelled`. Clients should display `status_label`.

An unknown or replaced tracking token returns 404. Send the token only in the `X-Order-Token` header, never in a URL path or query.
