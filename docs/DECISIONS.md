# Architecture decisions

The first three decisions come from the original MVP handover. The remaining decisions were made during the December 2026 engineering pass.

| Decision | Reason and consequence |
|---|---|
| Keep a shared SQL database with vendor ownership keys | One owner-operated service can back up and migrate all storefronts together. Public queries filter for active businesses and catalogue entries. Seller queries must constrain every resource by authenticated vendor. |
| Keep permanent store slugs under one domain | Sellers get a shareable identity immediately. Custom domains would require independent DNS ownership and TLS operations. |
| Keep guest orders and direct vendor fulfilment | The household business examples depend on a low-friction conversation. The platform records the order and estimated total. The parties arrange delivery, payment and confirmation privately. |
| Add an explicit WhatsApp review step | Persist the order before showing the handoff. A hosted image URL fits inside prefilled text. Media delivery via a business sender has different permissions, cost and sender identity. |
| Use a revocable browser session | An HttpOnly cookie keeps the credential out of application storage. Backing the signed token with a database session enables logout and expiration. Existing passwords remain usable. Sellers sign in again after the upgrade. |
| Use one Linux host for the first deployment | Caddy, Next.js, FastAPI and PostgreSQL can run together with persistent volumes. The operator owns the domain, media and data. Host failure affects the whole service, so a separately stored, tested recovery copy matters. |
| Use a local operator command for moderation | The source has no platform-admin role or seller verification policy. A trusted host operator can suspend and restore the exact storefront while retaining orders and products. No public admin account or verification badge is needed. |
| Recover into the selected workspace | The selected directory was empty and the source had no Git history. A local baseline preserves the original project and permits a reproducible diff. Runtime data remains in the original installation. |
