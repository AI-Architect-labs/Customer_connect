"use client";

import { FormEvent, useState } from "react";
import { API_BASE } from "@/lib/api";

export default function OrderButton({ productId, productName }: { productId: number; productName: string }) {
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true); setError("");
    const form = new FormData(event.currentTarget);
    const response = await fetch(`${API_BASE}/orders`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        product_id: productId,
        customer_name: form.get("name"),
        customer_phone: form.get("phone"),
        quantity: Number(form.get("quantity") || 1),
        delivery_address: form.get("address") || null,
      }),
    });
    const data = await response.json();
    setLoading(false);
    if (!response.ok) { setError(data.detail || "Could not start order"); return; }
    window.location.href = data.whatsapp_url;
  }

  if (!open) return <button className="button" onClick={() => setOpen(true)}>Order on WhatsApp</button>;
  return (
    <form className="miniForm" onSubmit={submit}>
      <strong>Order {productName}</strong>
      <input name="name" placeholder="Your name" required minLength={2} />
      <input name="phone" placeholder="Your phone number" required minLength={8} />
      <input name="quantity" type="number" min="1" max="100" defaultValue="1" required />
      <textarea name="address" placeholder="Address (optional — you can share it in WhatsApp)" />
      {error && <p className="error">{error}</p>}
      <button className="button" disabled={loading}>{loading ? "Starting order…" : "Continue to WhatsApp"}</button>
    </form>
  );
}
