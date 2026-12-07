# Product Spec — Customer Connect MVP

## Problem
Small and medium local vendors can have good products without the capital, location, technical skill, or delivery infrastructure of a large e-commerce seller. Customer Connect gives each vendor an online presence while keeping the vendor as the product owner/supplier and keeping customer-vendor communication direct.

## MVP actors

### Vendor
- Registers a business.
- Receives a unique store slug.
- Maintains business profile and WhatsApp number.
- Adds, updates and retires products.
- Can show a product/demonstration video link.
- Receives orders through WhatsApp handoff.
- Tracks platform-created orders and updates order status.

### Customer
- Searches products across all vendors.
- Sees product price and vendor identity/location.
- Opens a vendor storefront.
- Initiates an order without mandatory account creation.
- Continues delivery/payment discussion through WhatsApp.

## Brand Board
Public directory of active vendors. It supports discovery and gives every early-stage business a persistent identity inside Customer Connect.

## Not in MVP
- Customer account/login.
- In-platform online payments.
- Courier aggregation (Uber/Rapido APIs).
- WhatsApp Business API bot or message archival.
- Custom DNS/domain provisioning.
- Reviews/ratings.
- Multi-image galleries and managed cloud media storage. Single product photos persist locally and in the production media volume.
- Geo-distance ranking.

These are intentionally deferred, not forgotten.

## Release behavior

Customers can narrow results by city and availability, sort by effective price, search within a store and inspect a product before ordering. Order creation returns an on-screen reference and an explicit WhatsApp handoff. When a shareable image is available, the prepared text includes its URL. A vendor can update a profile, demonstration video, availability, prices, product image and order status in the workspace. Retiring a product preserves existing order records. See the [traceability matrix](TRACEABILITY.md) for implementation and verification.
