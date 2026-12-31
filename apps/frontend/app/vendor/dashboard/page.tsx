"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { ApiError, api, errorText, PAGE_SIZE, listParams } from "@/lib/api";
import { mediaUrl, money } from "@/lib/display";
import type { Order, Product, SharedFeedback, VendorProfile, VendorSummary } from "@/lib/types";
import CopyButton from "../../CopyButton";
import Name from "../../Name";
import { FeedbackList, PlatformFeedback } from "./FeedbackPanel";
import OrderCard from "./OrdersPanel";
import PasswordForm from "./PasswordForm";
import ProductForm from "./ProductForm";
import ProfileForm from "./ProfileForm";

const TABS = ["Orders", "Catalogue", "Feedback", "Business profile"] as const;
type Tab = (typeof TABS)[number];
const EMPTY: Record<Exclude<Tab, "Business profile">, [string, string]> = {
  Orders: ["No orders here", "Orders and enquiries appear when customers submit them from your store."],
  Catalogue: ["No products on this page", "Add a product or service to start your catalogue."],
  Feedback: ["No feedback yet", "Customers can share feedback with you from their order tracking page."],
};

export default function Dashboard() {
  const router = useRouter();
  const [vendor, setVendor] = useState<VendorProfile | null>(null);
  const [summary, setSummary] = useState<VendorSummary | null>(null);
  const [tab, setTab] = useState<Tab>("Catalogue");
  const [products, setProducts] = useState<Product[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [feedback, setFeedback] = useState<SharedFeedback[]>([]);
  const [state, setState] = useState("open");
  const [page, setPage] = useState(1);
  const [revision, setRevision] = useState(0);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState<Product | "new" | null>(null);
  const [retiring, setRetiring] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const signedOut = useCallback((err: unknown) => {
    const expired = err instanceof ApiError && err.status === 401;
    if (expired) router.replace("/vendor/login");
    return expired;
  }, [router]);
  const handleFailure = useCallback((err: unknown) => { if (!signedOut(err)) setError(errorText(err)); }, [signedOut]);
  const loadSummary = useCallback(() => api<VendorSummary>("/vendors/me/summary").then(setSummary).catch(() => undefined), []);

  useEffect(() => {
    let live = true;
    api<VendorProfile>("/vendors/me").then(data => { if (live) setVendor(data); }).catch(err => { if (live) handleFailure(err); });
    return () => { live = false; };
  }, [handleFailure, revision]);

  useEffect(() => {
    if (!vendor) return;
    let live = true;
    setLoading(true);
    setError("");
    loadSummary();
    async function loadList() {
      const query = "?" + listParams(tab === "Orders" ? { state } : {}, page);
      if (tab === "Catalogue") { const data = await api<Product[]>("/products/vendor/mine" + query); if (live) setProducts(data); }
      if (tab === "Orders") { const data = await api<Order[]>("/orders/vendor" + query); if (live) setOrders(data); }
      if (tab === "Feedback") {
        const [received, recent] = await Promise.all([api<SharedFeedback[]>("/feedback/received" + query), api<Order[]>("/orders/vendor?limit=20")]);
        if (live) { setFeedback(received); setOrders(recent); }
      }
    }
    loadList().catch(err => { if (live) handleFailure(err); }).finally(() => { if (live) setLoading(false); });
    return () => { live = false; };
    // Reload for a different vendor, not for profile edits.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [vendor?.id, tab, state, page, revision, handleFailure, loadSummary]);

  async function retire(item: Product) {
    setBusy(true); setError(""); setMessage("");
    try {
      await api("/products/" + item.id, { method: "DELETE" });
      setRetiring(null);
      setEditing(null);
      if (products.length === 1 && page > 1) setPage(page - 1);
      setMessage("Product retired.");
      setRevision(value => value + 1);
    } catch (err) { handleFailure(err); } finally { setBusy(false); }
  }
  function selectTab(value: Tab) {
    // Clear rows that belong to the previous tab before the next list arrives.
    if (value !== tab) { setLoading(true); setOrders([]); }
    setTab(value); setPage(1); setEditing(null); setRetiring(null); setError(""); setMessage("");
  }
  function selectState(value: string) { setState(value); setPage(1); setOrders([]); setLoading(true); }
  async function logout() {
    setBusy(true); setError("");
    try { await api("/auth/logout", { method: "POST" }); router.replace("/vendor/login"); }
    catch (err) { handleFailure(err); setBusy(false); }
  }

  const rows = tab === "Catalogue" ? products : tab === "Orders" ? orders : feedback;
  const storeUrl = vendor ? vendor.shop_url ?? location.origin + "/stores/" + vendor.slug : "";
  return <div className="shell page">
    {vendor && <>
      <div className="dashboardHead"><div><span className="kicker">Vendor workspace</span><h1><Name>{vendor.business_name}</Name></h1><div className="actions"><a href={storeUrl}>View storefront →</a><CopyButton text={storeUrl} label="Copy store link" /></div></div>
        <button className="secondary" onClick={logout} disabled={busy}>Log out</button></div>
      {summary && <ul className="stats"><li><strong>{summary.waiting}</strong>Waiting for you</li><li><strong>{summary.open_orders}</strong>Open orders</li><li><strong>{summary.open_enquiries}</strong>Open enquiries</li><li><strong>{summary.average_rating ?? "–"}</strong>Average rating</li></ul>}
      <nav className="tabBar" aria-label="Store management">{TABS.map(value => <button key={value} aria-pressed={tab === value} onClick={() => selectTab(value)}>{value}</button>)}</nav>
    </>}
    {vendor && !vendor.city && tab !== "Business profile" && <div className="notice nudge"><span>Add your city so nearby customers can find your shop.</span><button className="secondary" onClick={() => selectTab("Business profile")}>Add city</button></div>}
    {error && <div className="notice error" role="alert">{error} <button className="secondary" onClick={() => setRevision(value => value + 1)}>Retry</button></div>}
    {message && <p className="notice" role="status">{message}</p>}
    {!vendor && !error && <p role="status">Opening your workspace…</p>}

    {vendor && tab === "Business profile" && <><ProfileForm vendor={vendor} onSaved={value => { setVendor(value); setMessage("Business profile updated."); }} /><PasswordForm /></>}
    {vendor && tab === "Catalogue" && <><div className="sectionTitle"><h2>Your catalogue</h2><button onClick={() => { setEditing("new"); setMessage(""); }}>Add a product</button></div>
      {editing && <ProductForm key={editing === "new" ? "new" : editing.id} product={editing === "new" ? undefined : editing} onCancel={() => { setEditing(null); setRevision(value => value + 1); }} onSaved={text => { setEditing(null); setMessage(text); setPage(1); setRevision(value => value + 1); }} />}</>}
    {vendor && tab === "Orders" && <div className="sectionTitle"><h2>Orders and enquiries</h2><label className="inlineField">Show<select value={state} onChange={event => selectState(event.target.value)}><option value="open">Open</option><option value="finished">Finished</option><option value="">All</option></select></label></div>}
    {vendor && tab === "Feedback" && <div className="sectionTitle"><h2>Customer feedback</h2></div>}

    {vendor && tab !== "Business profile" && (loading ? <p role="status">Loading {tab.toLowerCase()}…</p> : !error && <>
      {!rows.length && <div className="empty"><h3>{EMPTY[tab][0]}</h3><p>{EMPTY[tab][1]}</p></div>}
      {tab === "Catalogue" && products.slice(0, PAGE_SIZE).map(item => <article key={item.id} className="manageRow">
        {mediaUrl(item.image_url) && <img className="thumb" src={mediaUrl(item.image_url)} alt="" loading="lazy" referrerPolicy="no-referrer" />}
        <div className="rowTitle"><h3><Name>{item.name}</Name></h3><small>{[item.kind === "service" ? "Service" : null, item.category, item.stock_status === "in_stock" ? "Available" : "Unavailable"].filter(Boolean).join(" · ")}</small></div>
        <strong>{item.kind === "service" && "From "}{money(item.offer_price ?? item.selling_price)}</strong>
        {retiring !== item.id
          ? <div className="actions"><button className="secondary" onClick={() => { setEditing(item); setMessage(""); window.scrollTo({ top: 0, behavior: "instant" }); }}>Edit <span className="srOnly">{item.name}</span></button><button className="danger" onClick={() => setRetiring(item.id)}>Retire <span className="srOnly">{item.name}</span></button></div>
          : <div className="actions"><span>Remove from public sale?</span><button className="danger" disabled={busy} onClick={() => retire(item)}>Confirm retirement</button><button className="secondary" onClick={() => setRetiring(null)}>Cancel</button></div>}
      </article>)}
      {tab === "Orders" && orders.slice(0, PAGE_SIZE).map(order => <OrderCard key={order.id} order={order} onFailure={signedOut} site={vendor.shop_url ?? location.origin}
        onChange={saved => { setOrders(list => list.map(row => row.id === saved.id ? saved : row)); loadSummary(); }} />)}
      {tab === "Feedback" && <FeedbackList rows={feedback.slice(0, PAGE_SIZE)} summary={summary} />}
      {(page > 1 || rows.length > PAGE_SIZE) && <nav className="pager" aria-label="Workspace pages">{page > 1 && <button onClick={() => setPage(page - 1)}>Previous</button>}<span>Page {page}</span>{rows.length > PAGE_SIZE && <button onClick={() => setPage(page + 1)}>Next</button>}</nav>}
      {tab === "Feedback" && <PlatformFeedback orders={orders.map(order => ({ id: order.id, label: `CC-${order.id} · ${order.product_name ?? ""}` }))} />}
    </>)}
  </div>;
}
