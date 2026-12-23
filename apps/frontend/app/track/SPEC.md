# Order tracking

`page.tsx` is a static shell. `TrackOrder.tsx` reads the private token from the URL fragment and sends it in the `X-Order-Token` header, so the token never reaches page requests, access logs or referrers. It shows the timeline, cancellation before the store responds, and order feedback. Without a token it lists orders saved in this browser by `lib/orders.ts`. Never add customer contact details to this view.
