"use client";

import { FormEvent, useCallback, useEffect, useState } from "react";
import { api, errorText } from "@/lib/api";
import { money, when, whatsappUrl } from "@/lib/display";
import { forgetOrder, readToken, savedOrders, saveOrder, trackingPath, type SavedOrder } from "@/lib/orders";
import Name from "../Name";
import type { Tracking } from "@/lib/types";
import CopyButton from "../CopyButton";
import FeedbackForm from "../FeedbackForm";

export default function TrackOrder() {
  const [token, setToken] = useState<string | null | undefined>(undefined);
  useEffect(() => {
    const read = () => setToken(readToken(location.hash));
    read();
    window.addEventListener("hashchange", read);
    return () => window.removeEventListener("hashchange", read);
  }, []);
  if (token === undefined) return <p role="status">Opening…</p>;
  return token ? <OrderProgress key={token} token={token} /> : <Finder />;
}

function Finder() {
  const [rows, setRows] = useState<SavedOrder[]>([]);
  const [error, setError] = useState("");
  useEffect(() => setRows(savedOrders()), []);
  function open(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const token = readToken(String(new FormData(event.currentTarget).get("link")));
    if (token) location.hash = token;
    else setError("That does not look like a tracking link. Copy the whole link and try again.");
  }
  return <>
    <div className="pageHead"><h1>Track an order</h1><p>Follow an order or enquiry you placed as a guest.</p></div>
    {rows.length > 0 && <section aria-labelledby="saved"><h2 id="saved">Saved on this device</h2>
      {rows.map(row => <article className="manageRow" key={row.token}>
        <div className="rowTitle"><h3><a href={trackingPath(row.token)}>{row.reference}</a></h3><p>{row.product}</p><small>{when(row.saved_at)}</small></div>
        <div className="actions"><a className="button" href={trackingPath(row.token)}>View progress</a>
          <button className="secondary" onClick={() => { forgetOrder(row.token); setRows(savedOrders()); }}>Remove <span className="srOnly">{row.reference} from this device</span></button></div>
      </article>)}
    </section>}
    <form className="form panel trackForm" onSubmit={open}>
      <label>Tracking link<input name="link" placeholder="https://…/track#…" autoComplete="off" required /></label>
      {error && <p className="error" role="alert">{error}</p>}
      <div><button>Open order</button></div>
      <small>You received this link when you placed the order. If you lost it, ask the store for a new one on WhatsApp.</small>
    </form>
  </>;
}

function OrderProgress({ token }: { token: string }) {
  const [order, setOrder] = useState<Tracking | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [cancelling, setCancelling] = useState(false);
  const [saved, setSaved] = useState(true);
  const [justSent, setJustSent] = useState(false);

  const load = useCallback(async () => {
    setBusy(true);
    try {
      setOrder(await api<Tracking>("/orders/track", { headers: { "X-Order-Token": token } }));
      setError("");
    } catch (err) {
      setError(errorText(err));
    } finally {
      setBusy(false);
    }
  }, [token]);

  useEffect(() => {
    setSaved(savedOrders().some(row => row.token === token));
    load();
    const onReturn = () => { if (document.visibilityState === "visible") load(); };
    document.addEventListener("visibilitychange", onReturn);
    return () => document.removeEventListener("visibilitychange", onReturn);
  }, [load, token]);

  async function cancel(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const reason = String(new FormData(event.currentTarget).get("reason") || "").trim() || null;
    setBusy(true);
    try {
      setOrder(await api<Tracking>("/orders/track/cancel", { method: "POST", headers: { "X-Order-Token": token }, body: JSON.stringify({ reason }) }));
      setCancelling(false);
      setError("");
    } catch (err) {
      // The store may have responded first, so show the latest state beside the message.
      const message = errorText(err);
      await load();
      setCancelling(false);
      setError(message);
    } finally {
      setBusy(false);
    }
  }

  if (!order) {
    return error
      ? <div className="empty" role="alert"><h1>Unable to open this order</h1><p>{error}</p><div className="actions centred"><button onClick={load} disabled={busy}>Try again</button><a href="/track">Other orders</a></div></div>
      : <p role="status">Loading order progress…</p>;
  }
  const service = order.kind === "service";
  const noun = service ? "enquiry" : "order";
  const chat = whatsappUrl(order.whatsapp_url);
  const notes = order.updates.filter(update => update.note);
  return <>
    <a className="backLink" href="/track" onClick={event => { event.preventDefault(); location.hash = ""; }}>← All my orders</a>
    <div className="pageHead"><span className="kicker">{service ? "Service enquiry" : "Order"} {order.reference}</span>
      <h1>{order.status_label}</h1>
      <p><Name>{order.product_name ?? "Order"}</Name> from {order.vendor_slug ? <a href={"/stores/" + order.vendor_slug}><Name>{order.vendor_name}</Name></a> : order.vendor_name}</p></div>
    {error && <p className="notice error" role="alert">{error}</p>}
    <div className="trackLayout">
      <section className="panel" aria-labelledby="progress"><div className="panelHead"><h2 id="progress">Progress</h2><button className="secondary" onClick={load} disabled={busy}>{busy ? "Refreshing…" : "Refresh"}</button></div>
        <ol className={"timeline" + (order.finished ? " finished" : "")}>{order.timeline.map(step => <li key={step.status} className={step.state + (["cancelled", "declined"].includes(step.status) ? " closed" : "")} aria-current={step.state === "current" ? "step" : undefined}>
          <strong>{step.label}</strong>
          <small>{step.reached_at ? when(step.reached_at) : step.state === "upcoming" ? "Not yet" : "Time not recorded"}</small>
        </li>)}</ol>
        {notes.length > 0 && <><h3>Messages</h3><ul className="updates">{notes.map((update, index) => <li key={index}><p>{update.note}</p><small>{update.actor === "vendor" ? order.vendor_name : "You"} · {update.label} · {when(update.created_at)}</small></li>)}</ul></>}
      </section>
      <aside className="panel" aria-labelledby="summary"><h2 id="summary">Summary</h2>
        <dl className="facts">
          <dt>Placed</dt><dd>{when(order.created_at)}</dd>
          {service ? <>{order.preferred_date && <><dt>Preferred date</dt><dd>{when(order.preferred_date, true)}</dd></>}<dt>Starting price</dt><dd>{money(order.total_price)}</dd></>
            : <><dt>Quantity</dt><dd>{order.quantity}</dd><dt>Total</dt><dd>{money(order.total_price)}</dd></>}
        </dl>
        <p><small>{service ? "The store confirms the scope and final price with you." : "You arrange payment and delivery directly with the store."}</small></p>
        <div className="actions">{chat && <a className="button" href={chat} target="_blank" rel="noopener noreferrer">Message the store ↗</a>}
          <CopyButton text={location.origin + trackingPath(token)} label="Copy tracking link" />
          {!saved && <button className="secondary" onClick={() => { if (saveOrder({ token, reference: order.reference, product: order.product_name || "" })) setSaved(true); }}>Save on this device</button>}</div>
        <p><small>Anyone with this link can see progress{order.can_cancel ? ` and cancel the ${noun}` : ""}, so share it with care.</small></p>
        {order.can_cancel && !cancelling && <button className="danger" onClick={() => setCancelling(true)}>Cancel this {noun}</button>}
        {cancelling && <form className="form" onSubmit={cancel}><label>Reason (optional, the store sees this)<textarea name="reason" maxLength={300} /></label>
          <div className="actions"><button className="danger" disabled={busy}>Confirm cancellation</button><button type="button" className="secondary" onClick={() => setCancelling(false)}>Keep {noun}</button></div></form>}
      </aside>
    </div>
    <section aria-labelledby="feedback">
      {order.feedback_sent && !justSent ? <p className="notice">You have already sent feedback for this {noun}. Thank you.</p>
        : <details className="feedbackBox" open={order.finished || justSent}><summary id="feedback">{order.finished ? "How did it go?" : "Leave feedback or report a problem"}</summary>
          <FeedbackForm path="/orders/track/feedback" audience="customer" headers={{ "X-Order-Token": token }} store={order.vendor_name} onDone={() => setJustSent(true)} /></details>}
    </section>
  </>;
}
