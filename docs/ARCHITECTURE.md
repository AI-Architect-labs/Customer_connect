# Architecture

## Request flow

```mermaid
flowchart LR
    B[Customer or vendor browser] --> C[Caddy / HTTPS]
    C -->|pages and assets| W[Next.js App Router]
    C -->|API and managed media| A[FastAPI]
    W -->|server-side catalogue reads| A
    A -->|SQLAlchemy| D[(PostgreSQL)]
    A --> M[(Persistent product media)]
    B -->|customer sends prepared text| WA[WhatsApp]
```

Development uses Next.js rewrites and SQLite. Public pages request fresh catalogue data. The marketplace, Brand Board and vendor catalogues use bounded pagination with a one-row lookahead. Storefronts support search and vendor demonstration video URLs. The server returns public and owner-specific profile contracts.

## Data ownership

```mermaid
erDiagram
    USERS ||--o{ AUTH_SESSIONS : authorizes
    USERS ||--o{ VENDORS : owns
    VENDORS ||--o{ PRODUCTS : lists
    VENDORS ||--o{ ORDERS : receives
    PRODUCTS ||--o{ ORDERS : requested_in
```

Registration creates one vendor and owner in a transaction. Email and storefront slug are unique. An order belongs to one product and vendor, retains unit price and total, and can carry a unique request-key digest for safe retries. Catalogue retirement preserves order references. Availability is an in-stock flag. Owner, visibility and ID indexes support catalogue and inbox pagination. Measure substring search with the actual catalogue before adding a search engine.

## Components

| Folder | Responsibility |
|---|---|
| `apps/backend/app/api` | Routing, identity dependencies, ownership checks and transactions |
| `core`, `db`, `models`, `schemas` under the backend | Settings, authentication, abuse limits, database connections and public/private contracts |
| `repositories`, `services` | Queries, slugs, phone normalization, image decoding and handoff formatting |
| `apps/frontend/app` | Server-rendered discovery, stores and detail views, interactive vendor forms and guest orders |
| `apps/frontend/lib` | Shared types, price formatting, URL handling and fetch errors |
| `infra/docker`, `scripts` | Container packaging, proxy, migrations, import, deployment and recovery |

Browser authentication issues a revocable HttpOnly cookie scoped to the API. Production adds Secure. API clients can use a bearer token. The server verifies signature, expiry, database session and active account. Cookie writes require the application header and pass origin checks.

Uploaded images are re-encoded to WebP under generated names inside vendor directories. The public origin resolves managed URLs, including legacy local URLs. Immutable media paths support caching. Retained older versions count against disk usage. Vendor-provided external image URLs are loaded by the browser.

## Design system

Shared CSS tokens define warm neutral surfaces, forest-green actions, error colors, serif headings and sans-serif body text. Responsive grids collapse on narrow screens. Catalogue components render prices, cards and pagination consistently. Labelled inputs, visible focus, a skip link, status messages, retirement confirmation and text stock indicators support keyboard and mobile use.
