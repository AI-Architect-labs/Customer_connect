"use client";

import { FormEvent, useState } from "react";
import { api, errorText } from "@/lib/api";
import { money, when, whatsappUrl } from "@/lib/display";
import { trackingPath } from "@/lib/orders";
import type { Order } from "@/lib/types";
import Name from "../../Name";
import CopyButton from "../../CopyButton";

const ACTIONS: Record<string, string> = {
  confirmed: "Confirm order", preparing: "Start preparing", packed: "Mark ready for dispatch",
  out_for_delivery: "Send out for delivery", delivered: "Mark delivered",
  accepted: "Accept enquiry", scheduled: "Mark scheduled", in_progress: "Start work", completed: "Mark completed",
};
const FINAL = ["cancelled", "declined"];

type Props = { order: Order; site: string; onChange: (order: Order) => void; onFailure: (error: unknown) => void };

export default function OrderCard({ order, site, onChange, onFailure }: Props) {
  const [busy, setBusy] = useState(false);
  const [choice, setChoice] = useState(order.status);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [link, setLink] = useState("");
  const [replacing, setReplacing] = useState(false);
  const service = order.kind === "service";
  const reference = "CC-" + order.id;
  const forward = order.next_statuses[0];
  const next = forward && ACTIONS[forward.status] && !order.updates.some(u => u.status === forward.status) ? forward : null;
  const chat = whatsappUrl(order.customer_whatsapp_url);

  async function run(work: () => Promise<void>) {
    setBusy(true); setError(""); setMessage("");
    try { await work(); } catch (err) { setError(errorText(err)); onFailure(err); } finally { setBusy(false); }
  }
  const update = (status: string, note: string | null) => run(async () => {
    const saved = await api<Order>("/orders/" + order.id + "/status", { method: "PATCH", body: JSON.stringify({ status, note }) });
    onChange(saved);
    setChoice(saved.status);
    setMessage("Progress updated. The customer can see it now.");
  });
  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const note = String(new FormData(form).get("note") || "").trim() || null;
    if (choice === order.status && !note) { setError("Choose a new status or write a note."); return; }
    update(choice, note).then(() => form.reset());
  }
  const issueLink = () => run(async () => {
    const { tracking_token } = await api<{ tracking_token: string }>("/orders/" + order.id + "/tracking-link", { method: "POST" });
    setLink(site + trackingPath(tracking_token));
    setReplacing(false);
  });
  function chatWithLink() {
    const url = new URL(chat!);
    url.searchParams.set("text", `Follow ${reference} on Customer Connect: ${link}`);
    return url.href;
  }

  return <article className="orderCard" aria-labelledby={"order-" + order.id}>
    <div className="orderTop"><div className="rowTitle"><h3 id={"order-" + order.id}>{reference} · <Name>{order.product_name || "Product #" + order.product_id}</Name></h3>
      <small>{service ? "Service enquiry" : "Quantity " + order.quantity} · {when(order.created_at)}</small></div>
      <span className={"badge " + order.status}>{order.status_label}</span><strong>{service && "From "}{money(order.total_price)}</strong></div>
    <dl className="facts">
      <dt>Customer</dt><dd>{order.customer_name}, +{order.customer_phone.replace(/^\+/, "")}</dd>
      {order.preferred_date && <><dt>Preferred date</dt><dd>{when(order.preferred_date, true)}</dd></>}
      {order.delivery_address && <><dt>{service ? "Location" : "Deliver to"}</dt><dd>{order.delivery_address}</dd></>}
      {order.customer_note && <><dt>Note</dt><dd>{order.customer_note}</dd></>}
    </dl>
    <div className="actions">
      {next && <button disabled={busy} onClick={() => update(next.status, null)}>{ACTIONS[next.status]}<span className="srOnly"> {reference}</span></button>}
      {chat && <a className="button secondary" href={chat} target="_blank" rel="noopener noreferrer">Message customer ↗</a>}
    </div>
    {message && <p className="notice" role="status">{message}</p>}
    {error && <p className="notice error" role="alert">{error}</p>}
    <details><summary>History and more options<span className="srOnly"> for {reference}</span></summary>
      <ul className="updates">{order.updates.map((entry, index) => <li key={index}><strong>{entry.label}</strong>{entry.note && <p>{entry.note}</p>}<small>{entry.actor === "vendor" ? "You" : "Customer"} · {when(entry.created_at)}</small></li>)}</ul>
      {order.next_statuses.length > 0 && <form className="form" onSubmit={submit}>
        <label>Status<select value={choice} onChange={event => setChoice(event.target.value)}><option value={order.status}>{order.status_label} (current)</option>
          {order.next_statuses.map(option => <option key={option.status} value={option.status}>{option.label}</option>)}</select></label>
        <label>Note for the customer (optional)<textarea name="note" maxLength={300} placeholder={service ? "e.g. Site visit on Saturday at 4 pm" : "e.g. Leaving at 5 pm today"} /></label>
        {FINAL.includes(choice) && choice !== order.status && <p className="error">This closes {reference} permanently. It cannot be reopened.</p>}
        <div><button disabled={busy} className={FINAL.includes(choice) && choice !== order.status ? "danger" : "secondary"}>{busy ? "Saving…" : "Save update"}</button></div>
      </form>}
      <div className="linkTools"><h4>Customer tracking link</h4>
        {link ? <div className="actions"><CopyButton text={link} label="Copy new link" />{chat && <a className="button secondary" href={chatWithLink()} target="_blank" rel="noopener noreferrer">Send on WhatsApp ↗</a>}</div>
          : replacing ? <><p>The customer’s current link will stop working. Continue?</p><div className="actions"><button disabled={busy} onClick={issueLink}>Replace link</button><button className="secondary" onClick={() => setReplacing(false)}>Keep current link</button></div></>
          : <><p>{order.has_tracking_link ? "The customer received a private link when ordering. Create a new one if they lost it." : "This earlier order has no tracking link yet."}</p>
            <button className="secondary" disabled={busy} onClick={() => order.has_tracking_link ? setReplacing(true) : issueLink()}>Create {order.has_tracking_link ? "a new" : "a"} link</button></>}
      </div>
    </details>
  </article>;
}
