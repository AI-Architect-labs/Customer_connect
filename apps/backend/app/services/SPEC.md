# Backend services

Slug generation, WhatsApp phone and message composition, image validation and managed media URLs. Handoff generation never sends a message. Media uses Pillow to enforce the pixel budget, downscale and re-encode uploads. Check docs/WHATSAPP.md for the click-to-chat contract.
`lifecycle.py` owns statuses, labels, allowed transitions and the timeline. `tracking.py` creates token digests and finds an order by token.

`slug.py` also reserves names a shop cannot use and builds the shop's own address from `SHOP_DOMAIN`.
