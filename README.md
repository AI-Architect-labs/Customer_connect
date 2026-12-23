# Customer Connect

Customer Connect gives independent businesses a storefront and a searchable catalogue. Customers discover vendors on the Brand Board, compare products and initiate guest orders or service enquiries. A private link shows each order's progress. Each vendor remains the supplier and arranges delivery and payment with the customer through WhatsApp.

## Run locally

Use Python 3.11 or 3.12, Node.js 22 and npm. Run these commands from the repository root in PowerShell. Start with a fresh database. For an existing installation, stop the API and run `python -m scripts.migrate`, which saves a copy of a local database before upgrading it.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m scripts.migrate
.\.venv\Scripts\python -m uvicorn apps.backend.app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

In a second terminal run:

```powershell
cd apps/frontend
npm.cmd ci
npm.cmd run dev -- --hostname 127.0.0.1
```

Open [the local marketplace](http://localhost:3000). Defaults create a local SQLite database and image directory. Development generates a temporary signing key if one is absent. For sessions that persist across restarts, copy `.env.example` to `.env` and set a unique random key. Use a browser origin listed in `CORS_ORIGINS`. Browsers use same-origin API and media routes. Server-rendered pages use `API_INTERNAL_ORIGIN`, defaulting to `http://127.0.0.1:8000`. On POSIX systems use `.venv/bin/python` and `npm`.

## First order

1. Open **Open a storefront**, register a test business and add a product with a photo in the vendor workspace.
2. In a private window, open the Brand Board, visit the store and open its product.
3. Choose **Order on WhatsApp** and create the order. Inspect the reference. The customer reviews and sends the prepared message inside WhatsApp.
4. Choose **Track progress** to open the private tracking page.
5. In the vendor workspace, open **Orders**, confirm the order and add a note. Refresh the tracking page to see it. Use **Business profile** to maintain contact details and the store demonstration video.

## Run the checks

```powershell
.\.venv\Scripts\python -m pytest -q apps/backend/tests tests
.\.venv\Scripts\python scripts/check_specs.py
cd apps/frontend
npm.cmd run typecheck
npm.cmd run build
cd ../../tests
npm.cmd ci
npm.cmd test
```

The browser test launches loopback services with synthetic contacts and temporary storage. Install Chrome or set `CC_BROWSER` to a Chromium-family executable. Use `CC_PYTHON` for an alternate Python interpreter. Set `CC_SCREENSHOTS` to a private output directory to capture layouts.

## Handover

[Readiness and test results](docs/PROJECT_STATUS.md) · [Requirements traceability](docs/TRACEABILITY.md) · [Architecture](docs/ARCHITECTURE.md) · [API](docs/API_SPEC.md) · [KT](docs/KNOWLEDGE_TRANSFER.md) · [Production deployment and rollback](infra/docker/README.md) · [Security](docs/SECURITY.md) · [Free trial](docs/FREE_TRIAL.md) · [WhatsApp](docs/WHATSAPP.md) · [Decisions](docs/DECISIONS.md)
