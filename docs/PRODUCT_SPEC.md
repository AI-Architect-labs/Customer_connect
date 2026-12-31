# Product Spec — Customer Connect MVP

## Problem
Small and medium local vendors can have good products without the capital, location, technical skill, or delivery infrastructure of a large e-commerce seller. Customer Connect gives each vendor an online presence while keeping the vendor as the product owner/supplier and keeping customer-vendor communication direct.

## MVP actors

### Vendor
- Registers a business.
- Receives a unique store slug, and its own web address such as `ravi.customer-connect.in` when the platform domain is set.
- Maintains business profile and WhatsApp number.
- Adds, updates and retires products and services.
- Can show a product/demonstration video link.
- Receives orders through WhatsApp handoff.
- Moves platform-created orders and enquiries through their steps, with optional notes to the customer.
- Reads feedback that customers chose to share, and sends private feedback about the platform.
- Changes the account password. An operator can issue a temporary one after verifying the vendor.

### Customer
- Searches products across all vendors.
- Sees product price and vendor identity/location.
- Opens a vendor storefront.
- Initiates an order without mandatory account creation.
- Continues delivery/payment discussion through WhatsApp.
- Follows progress with a private tracking link, and can cancel until the vendor responds.
- Sends private feedback, optionally shared with the vendor.

## Brand Board
Public directory of active vendors. It supports discovery and gives every early-stage business a persistent identity inside Customer Connect.

## Not in MVP
- Customer account/login.
- In-platform online payments.
- Courier aggregation (Uber/Rapido APIs).
- WhatsApp Business API bot or message archival.
- Domains owned by individual vendors.
- Public reviews/ratings. Feedback is private until a moderation policy exists.
- Automatic notifications. Customers open the tracking link to see changes.
- Appointment calendars and availability slots. A preferred date is a request only.
- Multi-image galleries and managed cloud media storage. Single product photos persist locally and in the production media volume.
- Geo-distance ranking.

These are intentionally deferred, not forgotten.

## Release behavior

Customers can narrow results by city, category, type, price range and availability, sort by effective price, search within a store and inspect a product before ordering. Order creation returns an on-screen reference and an explicit WhatsApp handoff. When a shareable image is available, the prepared text includes its URL. A vendor can update a profile, demonstration video, availability, prices, product image and order status in the workspace. Retiring a product preserves existing order records. See the [traceability matrix](TRACEABILITY.md) for implementation and verification.

## Order and enquiry steps

| Listing | Steps | Closing outcomes |
|---|---|---|
| Product | Order placed, Vendor confirmed, Preparing, Ready for dispatch, Out for delivery, Delivered | Cancelled |
| Service | Enquiry sent, Accepted by vendor, Scheduled, In progress, Completed | Declined by vendor, Cancelled |

Each change records its time and who made it. Vendors may skip steps that do not apply, step back once to correct a mistake, or close an open order. Closed orders stay closed. Customers can cancel only while the order is at its first step. A service shows a starting price, and the vendor agrees the final price with the customer.

Orders from before this release keep their status, price and reference. Only their creation time was recorded, so other completed steps show "Time not recorded".

## Feedback

Customers can rate the platform at `/feedback`, or an order from its tracking page. Vendors use the Feedback tab. Each form collects a rating, optional ease of use, topic, problem, suggestion and comment. Order feedback reaches the vendor only when the customer leaves sharing ticked. Nothing is published. The operator reviews everything with `scripts/feedback.py`.
