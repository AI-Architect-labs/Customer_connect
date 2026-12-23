"use client";

import { FormEvent, useRef, useState } from "react";
import { api, errorText } from "@/lib/api";

const RATINGS = ["Poor", "Fair", "Okay", "Good", "Excellent"];
const EASE = ["Very hard", "Hard", "Okay", "Easy", "Very easy"];
export const TOPICS = {
  customer: [["finding", "Finding a product or store"], ["ordering", "Placing an order"], ["whatsapp", "Continuing on WhatsApp"], ["tracking", "Tracking an order"], ["service", "The product or service"], ["other", "Something else"]],
  vendor: [["account", "Registering or signing in"], ["catalogue", "Managing my catalogue"], ["ordering", "Handling orders"], ["whatsapp", "Continuing on WhatsApp"], ["other", "Something else"]],
} as const;

function Scale({ name, legend, labels, required }: { name: string; legend: string; labels: string[]; required?: boolean }) {
  return <fieldset className="scale"><legend>{legend}</legend><div>
    {labels.map((label, index) => <label key={label}>
      <input type="radio" name={name} value={index + 1} required={required} /><span><b>{index + 1}</b>{label}</span>
    </label>)}
  </div></fieldset>;
}

type Props = {
  path: string;
  audience: keyof typeof TOPICS;
  headers?: Record<string, string>;
  /** Offer to share an order's feedback with its store. */
  store?: string;
  /** Vendor's recent orders that feedback can refer to. */
  orders?: { id: number; label: string }[];
  onDone?: () => void;
};

export default function FeedbackForm({ path, audience, headers, store, orders, onDone }: Props) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [sent, setSent] = useState(false);
  const retryKey = useRef("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (busy) return;
    const data = new FormData(event.currentTarget);
    const text = (name: string) => String(data.get(name) ?? "").trim() || null;
    const number = (name: string) => (data.get(name) ? Number(data.get(name)) : null);
    const body: Record<string, unknown> = {
      rating: number("rating"), ease: number("ease"), topic: text("topic"),
      problem: text("problem"), suggestion: text("suggestion"), comment: text("comment"), website: text("website"),
    };
    if (store) body.share_with_vendor = data.get("share_with_vendor") === "on";
    if (orders) body.order_id = number("order_id");
    retryKey.current ||= crypto.randomUUID();
    setBusy(true);
    setError("");
    try {
      await api(path, { method: "POST", headers: { ...headers, "Idempotency-Key": retryKey.current }, body: JSON.stringify(body) });
      setSent(true);
      onDone?.();
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }

  if (sent) {
    return <div className="notice" role="status"><h2>Thank you</h2><p>Your feedback was received. It is never shown publicly.</p></div>;
  }
  return <form className="form panel" onSubmit={submit}>
    <Scale name="rating" legend="How was your experience?" labels={RATINGS} required />
    <Scale name="ease" legend="How easy was it to use? (optional)" labels={EASE} />
    <label>What is this about? (optional)<select name="topic" defaultValue=""><option value="">Choose a topic</option>
      {TOPICS[audience].map(([value, label]) => <option key={value} value={value}>{label}</option>)}
    </select></label>
    {orders && orders.length > 0 && <label>Related order (optional)<select name="order_id" defaultValue=""><option value="">None</option>
      {orders.map(order => <option key={order.id} value={order.id}>{order.label}</option>)}
    </select></label>}
    <label>Did anything go wrong? (optional)<textarea name="problem" maxLength={1000} /></label>
    <label>What should we improve? (optional)<textarea name="suggestion" maxLength={1000} /></label>
    <label>Anything else? (optional)<textarea name="comment" maxLength={1000} /></label>
    <div className="trap" aria-hidden="true"><label>Website<input name="website" tabIndex={-1} autoComplete="off" /></label></div>
    {store && <label className="check"><input type="checkbox" name="share_with_vendor" defaultChecked /> Share this with {store}</label>}
    <small>{store ? "Untick to send it only to Customer Connect. " : "Only Customer Connect reads this. "}Please leave out phone numbers, addresses and payment details.</small>
    {error && <p className="error" role="alert">{error}</p>}
    <div><button disabled={busy}>{busy ? "Sending…" : "Send feedback"}</button></div>
  </form>;
}
