# Assumptions, Design Choices and Current Gaps

This file separates **what the source requirement explicitly asks for** from **MVP implementation choices**. Update it whenever stakeholder requirements change.

## Implemented directly
- 1-to-N vendors.
- Vendor account creation and login.
- Business name/type/contact/WhatsApp capture.
- Vendor-specific online store through a unique store slug.
- Product name, description, prices, offer price, image, category and stock status.
- Marketplace product search.
- Brand Board / public vendor directory.
- Customer order initiation.
- WhatsApp handoff with an order reference and prefilled order details.
- Vendor order inbox and order status changes.
- Optional vendor demonstration/video URL in the data model.

## MVP architectural choices

### 1. Vendor-specific database
The source says each vendor has its respective database. The MVP uses **one shared relational database with strict `vendor_id` ownership boundaries**, not one physical database per vendor. This is a deliberate operational choice for an early multi-tenant product. If business/regulatory isolation later requires database-per-tenant, the repository/service boundaries are designed so persistence can evolve.

### 2. Vendor domain
The source asks the vendor to enter a domain name and receive a vendor-specific website/application. The MVP immediately creates `/stores/{vendor-slug}`. Automated custom DNS/domain provisioning is deferred.

### 3. WhatsApp
The MVP uses a `wa.me` deep link and direct vendor/customer chat. It does not yet use the official WhatsApp Business API, a WhatsApp bot, webhooks, or WhatsApp conversation storage.

### 4. Delivery
Delivery remains an agreement between customer and vendor. Uber/Rapido/courier API integration is not implemented.

### 5. Payments
Payment/UPI QR exchange remains in WhatsApp. Customer Connect does not process or custody money in the MVP.

### 6. Nearest vendor ranking
City/locality are stored and filter-ready, but true distance-based ranking requires customer location/geocoding and is deferred.

### 7. Media
Single product image upload is supported locally. Vendor hero/demonstration video is represented as a URL. Production object storage/CDN and multi-image galleries are deferred.
