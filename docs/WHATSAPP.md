# Order handoff and product images

The customer submits the order on the product page and receives a Customer Connect order reference. The vendor can see that order in the dashboard even if the customer closes the browser. **Continue to WhatsApp** opens a draft addressed to the vendor. The customer reviews and sends it inside WhatsApp. The platform cannot infer delivery, payment or chat status from the click. [WhatsApp click-to-chat documentation](https://faq.whatsapp.com/5913398998672934/)

The draft contains the reference, product name, quantity, estimated total, customer contact details, optional address and note. A product with a shareable image can contribute its image URL. For an uploaded image, deploy the media service under the HTTPS origin configured in `PUBLIC_API_ORIGIN`. Test that URL from a device outside the host. Localhost points back to the recipient's device. WhatsApp controls previews. The link itself carries text and never uploads an attachment.

## If a business-sent attachment is required

The official Cloud API sends an outbound message from a registered business phone number. It cannot send an attachment as the visiting customer. Agree first on the business sender, vendor recipient consent and who pays messaging fees. Set up a Meta business portfolio, WhatsApp Business Account, registered sending number, phone-number ID and securely stored server access token with messaging permission. Complete the business or phone verification required for that account. Select the applicable approved template for a business-initiated conversation or use permitted session messaging in an open customer service window. Media messages use a supported hosted image URL or a previously uploaded media ID. Track acceptance and delivery separately using verified webhooks. [Meta WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview/) · [Meta message templates](https://developers.facebook.com/docs/graph-api/reference/whats-app-business-hsm/)

No provider token is required for the current handoff. The automated suite inspects the generated destination and message. Live receipt, media preview and message delivery require a separate authorized test with consenting accounts.

## Services, updates and tracking

A service enquiry uses the same handoff with its starting price and optional preferred date. The tracking page can reopen a chat with the store, and the vendor inbox can open one with the customer. Each link only prepares a message that a person must send. The tracking link is not included in the message to the vendor. When a vendor issues a replacement link, they can choose to send it to the customer on WhatsApp.
