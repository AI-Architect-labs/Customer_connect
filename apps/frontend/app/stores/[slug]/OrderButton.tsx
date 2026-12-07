"use client";

import { FormEvent, useRef, useState } from "react";
import { api, errorText } from "@/lib/api";
import { money } from "@/lib/display";

type Receipt = { id: number; total_price: string; whatsapp_url: string };
export default function OrderButton({ productId, productName }: { productId: number; productName: string }) {
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [receipt, setReceipt] = useState<Receipt | null>(null);
  const intent = useRef({ payload: "", key: "" });
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const fields = new FormData(event.currentTarget);
    const payload = JSON.stringify({ product_id: productId, customer_name: fields.get("customer_name"), customer_phone: fields.get("customer_phone"),
      quantity: Number(fields.get("quantity")), delivery_address: fields.get("delivery_address") || null, customer_note: fields.get("customer_note") || null });
    if (intent.current.payload !== payload) intent.current = { payload, key: crypto.randomUUID() };
    setBusy(true); setError("");
    try {
      const result = await api<Receipt>("/orders", { method: "POST", headers: {"Idempotency-Key": intent.current.key}, body: payload });
      setReceipt(result);
    } catch (err) { setError(errorText(err)); } finally { setBusy(false); }
  }
  if (receipt) {
    const handoff = /^https:\/\/wa\.me\/[0-9]+\?/.test(receipt.whatsapp_url) ? receipt.whatsapp_url : null;
    return <div className="receipt" role="status"><h2>Order CC-{receipt.id} created</h2><p>Total {money(receipt.total_price)}. Send the prepared message to confirm delivery and payment with the store.</p>
      {handoff && <a className="button" href={handoff} target="_blank" rel="noopener noreferrer">Continue to WhatsApp ↗</a>}</div>;
  }
  if (!open) return <button onClick={() => setOpen(true)}>Order on WhatsApp</button>;
  return <form className="form miniForm" onSubmit={submit}><h2>Order {productName}</h2><label>Your name<input name="customer_name" autoComplete="name" minLength={2} maxLength={120} required/></label>
    <label>Phone number<input type="tel" name="customer_phone" autoComplete="tel" minLength={8} maxLength={32} required/></label>
    <label>Quantity<input type="number" name="quantity" min="1" max="100" defaultValue={1} required/></label>
    <label>Delivery address (optional)<textarea name="delivery_address" autoComplete="street-address" maxLength={500}/></label>
    <label>Note for the store (optional)<textarea name="customer_note" maxLength={500}/></label>
    <small>The store receives these details. You can review the WhatsApp message before sending it.</small>
    {error && <p role="alert" className="error">{error}</p>}<div className="actions"><button disabled={busy}>{busy ? "Creating order…" : "Create order"}</button><button className="secondary" type="button" disabled={busy} onClick={() => setOpen(false)}>Cancel</button></div></form>;
}
