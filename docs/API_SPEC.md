# API Spec (MVP)

Base path: `/api/v1`

| Method | Endpoint | Auth | Purpose |
|---|---|---|---|
| GET | `/health` | No | Health check |
| POST | `/auth/register/vendor` | No | Create vendor user + storefront |
| POST | `/auth/login` | No | Vendor login |
| GET | `/vendors/brand-board` | No | Discover active vendors |
| GET | `/vendors/{slug}` | No | Public vendor profile |
| GET | `/vendors/{slug}/products` | No | Public vendor products |
| GET/PATCH | `/vendors/me` | Vendor | Read/update own profile |
| GET | `/products` | No | Marketplace search |
| POST | `/products` | Vendor | Create product |
| POST | `/products/{id}/image` | Vendor owner | Upload product image (JPEG/PNG/WebP, max 5 MB) |
| PATCH/DELETE | `/products/{id}` | Vendor owner | Update/soft-delete product |
| POST | `/orders` | No | Create order + return WhatsApp URL |
| GET | `/orders/vendor` | Vendor | Vendor order inbox |
| PATCH | `/orders/{id}/status` | Vendor owner | Update order status |
