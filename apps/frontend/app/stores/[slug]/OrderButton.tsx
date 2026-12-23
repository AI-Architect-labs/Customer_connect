"use client";

import { FormEvent, useRef, useState } from "react";
import { api, errorText } from "@/lib/api";
import { money, whatsappUrl } from "@/lib/display";
import { saveOrder, trackingPath } from "@/lib/orders";
import type { Product } from "@/lib/types";
import CopyButton from "../../CopyButton";

type Receipt = { id: number; total_price: string; whatsapp_url: string; tracking_token: string | null };

export default function OrderButton({ product }: { product: Product }) {
  const service = product.kind === "service";
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const [saved, setSaved] = useState(false);
  const intent = useRef({ payload: "", key: "" });

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const fields = new FormData(event.currentTarget);
    const payload = JSON.stringify({
      product_id: product.id, customer_name: fields.get("customer_name"), customer_phone: fields.get("customer_phone"),
      quantity: Number(fields.get("quantity") || 1), delivery_address: fields.get("delivery_address") || null,
      customer_note: fields.get("customer_note") || null, preferred_date: fields.get("preferred_date") || null,
    });
    // The same details reuse the same key, so a retry can never create a second order.
    if (intent.current.payload !== payload) intent.current = { payload, key: crypto.randomUUID() };
    setBusy(true);
    setError("");
    try {
      const result = await api<Receipt>("/orders", { method: "POST", headers: { "Idempotency-Key": intent.current.key }, body: payload });
      if (result.tracking_token) setSaved(saveOrder({ token: result.tracking_token, reference: "CC-" + result.id, product: product.name }));
      setReceipt(result);
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  if (receipt) {
    const handoff = whatsappUrl(receipt.whatsapp_url);
    return <div className="receipt" role="status"><h2>{service ? "Enquiry" : "Order"} CC-{receipt.id} created</h2>
      <p>{service ? <>Listed from {money(receipt.total_price)}. Send the prepared message so the store can confirm its availability and final price.</>
        : <>Total {money(receipt.total_price)}. Send the prepared message to confirm delivery and payment with the store.</>}</p>
      <div className="actions">{handoff && <a className="button" href={handoff} target="_blank" rel="noopener noreferrer">Continue to WhatsApp ↗</a>}
        {receipt.tracking_token && <><a className="button secondary" href={trackingPath(receipt.tracking_token)}>Track progress</a>
          <CopyButton text={location.origin + trackingPath(receipt.tracking_token)} label="Copy tracking link" /></>}</div>
      {receipt.tracking_token && <small>{saved ? "Saved under Track order on this device. Copy the link to open it anywhere else." : "Copy the tracking link now. It is the only way to follow this order later."}</small>}
    </div>;
  }
  if (!open) return <button onClick={() => setOpen(true)}>{service ? "Enquire on WhatsApp" : "Order on WhatsApp"}</button>;
  return <form className="form miniForm" onSubmit={submit}><h2>{service ? "Enquire about" : "Order"} {product.name}</h2>
    <label>Your name<input name="customer_name" autoComplete="name" minLength={2} maxLength={120} required /></label>
    <label>Phone number<input type="tel" name="customer_phone" autoComplete="tel" minLength={8} maxLength={32} required /></label>
    {service ? <label>Preferred date (optional)<input type="date" name="preferred_date" /></label>
      : <label>Quantity<input type="number" name="quantity" min="1" max="100" defaultValue={1} required /></label>}
    <label>{service ? "Location (optional)" : "Delivery address (optional)"}<textarea name="delivery_address" autoComplete="street-address" maxLength={500} /></label>
    <label>{service ? "What do you need? (optional)" : "Note for the store (optional)"}<textarea name="customer_note" maxLength={500} /></label>
    <small>The store receives these details. You can review the WhatsApp message before sending it.</small>
    {error && <p role="alert" className="error">{error}</p>}
    <div className="actions"><button disabled={busy}>{busy ? "Sending…" : service ? "Send enquiry" : "Create order"}</button><button className="secondary" type="button" disabled={busy} onClick={() => setOpen(false)}>Cancel</button></div>
  </form>;
}
