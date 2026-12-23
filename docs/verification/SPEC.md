# Browser acceptance evidence

Each captured screen also passed automated axe-core WCAG 2.2 A/AA checks. These Chrome screenshots use a generated textile swatch, synthetic business name and disposable records. They were captured during the passing automated workflow against the release build. No real customer or vendor data is pictured.

| Capture | State |
|---|---|
| [Marketplace](marketplace-mobile.png) | Product search, image, effective price and vendor link at 390 px |
| [Storefront](store-mobile.png) | Mobile profile, store-specific search and catalogue at 390 px |
| [Guest receipt](order-mobile.png) | Order reference, total and WhatsApp handoff at 390 px |
| [Vendor catalogue](vendor-catalogue.png) | Product update feedback and actions at 1280 px |
| [Vendor workspace](vendor-mobile.png) | Compact navigation, catalogue and actions at 360 px |
| [Home](home-mobile.png) | Search, categories, listing and ordering steps at 390 px |
| [New order tracking](track-mobile.png) | Timeline, summary and cancellation at 390 px |
| [Delivered order](track-delivered.png) | Completed timeline and feedback form at 1280 px |
| [Service enquiry](enquiry-form-mobile.png) | Starting price and preferred date at 390 px |
| [Vendor orders](vendor-orders.png), [mobile](vendor-orders-mobile.png) | Next step, history, note and tracking link at 1280 and 360 px |
| [Vendor feedback](vendor-feedback.png) | Shared feedback and platform feedback form at 1280 px |

Regenerate with `CC_SCREENSHOTS` and `tests/browser.test.mjs`. Verify each image before replacing it. Browser, device and font differences can affect rendering.
