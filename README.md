# Customer Connect

Customer Connect is a multi-vendor marketplace for small and medium local businesses. Vendors create their own storefront, publish products, and receive customer orders through a WhatsApp handoff. Customers can search products across vendors, compare options, browse vendor profiles on the Brand Board, and initiate an order.

This repository is intentionally organized for future team growth. Every meaningful folder contains a `SPEC.md` file describing why the folder exists, what belongs there, dependencies, ownership boundaries, and future extension points.

## MVP implemented

- Vendor registration and login with JWT authentication.
- Vendor profile/storefront with unique slug (future custom-domain ready).
- Product create/update/delete for authenticated vendor owners.
- Public marketplace product search.
- Public Brand Board listing vendors.
- Public vendor storefront endpoint and Next.js storefront page.
- Customer order initiation without mandatory customer account.
- WhatsApp deep-link generation with order details prefilled.
- Order status tracking in the backend.
- SQLite for local development; PostgreSQL-ready through `DATABASE_URL`.
- Docker Compose for local PostgreSQL.
- Folder-by-folder knowledge-transfer specs.
- Original requirement source preserved under `docs/source/`.
- Explicit assumption/gap register for future requirement changes.

## Repository map

```text
customer-connect/
├── apps/
│   ├── backend/       FastAPI API, persistence, auth, business logic
│   └── frontend/      Next.js customer + vendor web experience
├── docs/              Product, architecture, API and knowledge-transfer docs
├── infra/             Infrastructure/deployment configuration
├── scripts/           Developer automation utilities
├── tests/             Cross-cutting and smoke tests
├── requirements.txt   Python dependencies, grouped by consuming folder
├── DEPENDENCIES.md    Python + Node dependency ownership map
└── docker-compose.yml Local PostgreSQL
```

## Quick start

### 1. Backend

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn apps.backend.app.main:app --reload --port 8000
```

API docs: `http://localhost:8000/docs`

### 2. Frontend

```bash
cd apps/frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Web app: `http://localhost:3000`

## First-use flow

1. Open `/vendor/register` and create a vendor account.
2. Use the returned API token with Swagger (`/docs`) to create products, or use the vendor dashboard as it evolves.
3. Open `/` to search products.
4. Open `/brand-board` to discover vendors.
5. Open `/stores/<vendor-slug>` to view one vendor's store.
6. Start an order; the API returns a WhatsApp URL that opens a prefilled chat with the vendor.

## Important product boundary

The MVP records an order and generates a WhatsApp handoff. Address confirmation, UPI/QR exchange, payment proof, delivery choice, and final delivery confirmation remain in WhatsApp, matching the supplied requirement. A WhatsApp Business API/bot integration is intentionally left as a future phase.

## Documentation convention

Before changing a folder's responsibility, update its `SPEC.md`. When adding a new folder, add a `SPEC.md` in the same pull request.
