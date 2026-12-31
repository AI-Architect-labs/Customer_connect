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
The source asks the vendor to enter a domain name and receive a vendor-specific website/application. The MVP immediately creates `/stores/{vendor-slug}`. Each shop can also open at a subdomain of the platform domain (`SHOP_DOMAIN`). Domains owned by individual vendors are deferred.

### 3. WhatsApp
The MVP uses a `wa.me` deep link and direct vendor/customer chat. It does not yet use the official WhatsApp Business API, a WhatsApp bot, webhooks, or WhatsApp conversation storage.

### 4. Delivery
Delivery remains an agreement between customer and vendor. Uber/Rapido/courier API integration is not implemented.

### 5. Payments
Payment/UPI QR exchange remains in WhatsApp. Customer Connect does not process or custody money in the MVP.

### 6. Nearest vendor ranking
City and locality identify the vendor. Marketplace and Brand Board searches support a city filter. Distance-based ranking would require customer location and geocoding.

### 7. Media
Each product supports one current photo, served from local disk during development and a persistent volume on the production host. An image URL can accompany the prepared WhatsApp order. An external video URL can open in a separate tab, and supported direct video files have inline playback. Multiple-image galleries and CDN delivery remain future options.

### 8. Operational limits
Local operator suspension supports the initial moderation need. Business verification, identity recovery, dispute adjudication and retention timeframes need an owner-defined process. The initial rate limiter is per process. Run a single API worker and monitor capacity before horizontal scaling. Uploaded image revisions remain on disk to preserve previously shared links. Establish a media retention process before storage needs exceed the host budget.

### 9. Tracking and notifications
Order progress depends on the vendor updating it. Nothing is sent automatically, so customers must open their link. Automatic WhatsApp or SMS updates cost money and need founder approval.

### 10. Services
A listing is either a product or a service. A preferred date is a request, not a reserved slot. Prices are starting prices.

### 11. Feedback
Sharing order feedback with the vendor is ticked by default in the form and labelled clearly. The founder should confirm this default, a retention period and who reviews feedback.

### 12. Account recovery
There is no email service, so operators reset passwords after verifying the vendor. Publish a support contact before launch: the sign-in page tells vendors to contact the Customer Connect team.
