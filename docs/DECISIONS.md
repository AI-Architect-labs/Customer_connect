# Architecture decisions

The first three decisions come from the original MVP handover. The remaining decisions were made during the December 2026 engineering passes.

| Decision | Reason and consequence |
|---|---|
| Keep a shared SQL database with vendor ownership keys | One owner-operated service can back up and migrate all storefronts together. Public queries filter for active businesses and catalogue entries. Seller queries must constrain every resource by authenticated vendor. |
| Keep permanent store slugs under one domain | Sellers get a shareable identity immediately. Domains owned by individual sellers would require independent DNS ownership and TLS operations. |
| Keep guest orders and direct vendor fulfilment | The household business examples depend on a low-friction conversation. The platform records the order and estimated total. The parties arrange delivery, payment and confirmation privately. |
| Add an explicit WhatsApp review step | Persist the order before showing the handoff. A hosted image URL fits inside prefilled text. Media delivery via a business sender has different permissions, cost and sender identity. |
| Use a revocable browser session | An HttpOnly cookie keeps the credential out of application storage. Backing the signed token with a database session enables logout and expiration. Existing passwords remain usable. Sellers sign in again after the upgrade. |
| Use one Linux host for the first deployment | Caddy, Next.js, FastAPI and PostgreSQL can run together with persistent volumes. The operator owns the domain, media and data. Host failure affects the whole service, so a separately stored, tested recovery copy matters. |
| Use a local operator command for moderation | The source has no platform-admin role or seller verification policy. A trusted host operator can suspend and restore the exact storefront while retaining orders and products. No public admin account or verification badge is needed. |
| Recover into the selected workspace | The selected directory was empty and the source had no Git history. A local baseline preserves the original project and permits a reproducible diff. Runtime data remains in the original installation. |
| Track guest orders with a secret link | Customers have no accounts, and order number plus phone is guessable. A 256-bit token gives access to one order. Losing the link means asking the vendor for a new one. |
| Derive the token from the retry key | A customer whose connection drops can retry and receive the same link, while the database holds only a digest. |
| Keep the token out of the WhatsApp message | The draft goes to the vendor. The link lets its holder cancel, so the customer keeps it. |
| Keep the stored `initiated` and `packed` statuses | Existing rows and API clients stay valid. Labels show the clearer wording. |
| Treat services as listings with their own steps | One catalogue, inbox and tracking page cover both. A calendar would need availability rules nobody has specified. |
| Allow vendors to skip steps and undo once | Small shops will not record every step. Closed orders stay closed so customers can rely on them. |
| Keep all feedback private | Public ratings need a moderation policy and proof of purchase. The data can support them later. |
| Review feedback and reset passwords from the host | It avoids exposing an admin login before an admin role is defined. It suits a small number of vendors. |
| Never upgrade an existing database at startup | The API refuses an older schema and names the command to run. That command copies a local SQLite file first. |
| Recover from the snapshot after a failed schema upgrade | The previous release rejects revision 2. Additive changes make the upgrade safe to repeat, but going back to an older release needs the pre-deploy backup. |
| Run the invited trial on Render and Neon | Both have free plans, and the database plan has no 30-day expiry. One container fits the memory limit. The self-hosted design is unchanged. |
| Store trial photos in the database | Free hosts erase local files. `MEDIA_STORAGE=database` is off by default, so production keeps its media volume. |
| Open each shop at a subdomain of the platform domain | The owner asked for `ravi.customer-connect.in`. One wildcard record covers every shop, and `/stores/` links stay valid. It is off until `SHOP_DOMAIN` is set. |
| Serve only the shop, its products and order tracking on a shop address | Vendor sign-in stays on the main domain, so the session cookie never reaches a shop address. Another shop's product redirects to the marketplace. |
| Limit new slugs to 63 characters and reserve some names | DNS labels allow no more, and names such as `www`, `mail` or `support` could mislead visitors. Existing slugs are unchanged. |
