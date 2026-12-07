"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import { ApiError, api, errorText, PAGE_SIZE, listParams } from "@/lib/api";
import { mediaUrl, money } from "@/lib/display";
import type { Order, Product, VendorProfile } from "@/lib/types";
import ProductForm from "./ProductForm";
import ProfileForm from "./ProfileForm";

const statuses = ["initiated","confirmed","packed","out_for_delivery","delivered","cancelled"];
type Tab = "Catalogue" | "Orders" | "Business profile";

export default function Dashboard() {
  const router = useRouter();
  const [vendor,setVendor] = useState<VendorProfile | null>(null);
  const [tab,setTab] = useState<Tab>("Catalogue");
  const [products,setProducts] = useState<Product[]>([]);
  const [orders,setOrders] = useState<Order[]>([]);
  const [page,setPage] = useState(1);
  const [revision,setRevision] = useState(0);
  const [loading,setLoading] = useState(true);
  const [editing,setEditing] = useState<Product | "new" | null>(null);
  const [retiring,setRetiring] = useState<number | null>(null);
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState("");
  const [message,setMessage] = useState("");
  const handleFailure = useCallback((err: unknown) => {
    if (err instanceof ApiError && err.status === 401) router.replace("/vendor/login");
    else setError(errorText(err));
  },[router]);
  useEffect(() => {
    let live = true;
    api<VendorProfile>("/vendors/me").then(data => { if(live) setVendor(data); }).catch(err => { if(live) handleFailure(err); });
    return () => { live = false; };
  },[handleFailure, revision]);
  useEffect(() => {
    if(!vendor) return;
    let live = true;
    setLoading(true); setError("");
    async function loadList() {
      const query = "?" + listParams({},page);
      if(tab === "Catalogue") { const data = await api<Product[]>("/products/vendor/mine" + query); if(live) setProducts(data); }
      if(tab === "Orders") { const data = await api<Order[]>("/orders/vendor" + query); if(live) setOrders(data); }
    }
    loadList().catch(err => { if(live) handleFailure(err); }).finally(() => {if(live) setLoading(false);});
    return () => { live = false; };
  },[vendor?.id,tab,page,revision,handleFailure]);
  async function mutate(work:()=>Promise<void>,success:string) {
    setBusy(true); setError(""); setMessage("");
    try { await work(); setMessage(success); setRevision(v => v+1); }
    catch(err) { handleFailure(err); } finally { setBusy(false); }
  }
  function selectTab(value:Tab) { setTab(value); setPage(1); setEditing(null); setRetiring(null); setError(""); setMessage(""); }
  async function logout() {
    setBusy(true); setError("");
    try { await api("/auth/logout",{method:"POST"}); router.replace("/vendor/login"); }
    catch(err) { handleFailure(err); setBusy(false); }
  }
  const rows = tab === "Catalogue" ? products : orders;
  return <div className="shell page">
    {vendor && <><div className="dashboardHead"><div><span className="kicker">Vendor workspace</span><h1>{vendor.business_name}</h1><Link href={"/stores/" + vendor.slug}>View storefront →</Link></div><button className="secondary" onClick={logout} disabled={busy}>Log out</button></div>
      <nav className="tabBar" aria-label="Store management">{(["Catalogue","Orders","Business profile"] as Tab[]).map(value => <button key={value} aria-pressed={tab === value} onClick={() => selectTab(value)}>{value}</button>)}</nav></>}
    {error && <div className="notice error" role="alert">{error} <button className="secondary" onClick={()=>setRevision(x=>x+1)}>Retry</button></div>}
    {message && <p className="notice" role="status">{message}</p>}
    {!vendor && !error && <p role="status">Opening your workspace…</p>}
    {vendor && tab === "Business profile" && <ProfileForm vendor={vendor} onSaved={value=>{setVendor(value); setMessage("Business profile updated.");}}/>}
    {vendor && tab === "Catalogue" && <><div className="sectionTitle"><h2>Your products</h2><button onClick={()=>{setEditing("new");setMessage("");}}>Add a product</button></div>
      {editing && <ProductForm key={editing === "new" ? "new" : editing.id} product={editing === "new" ? undefined : editing} onCancel={()=>{setEditing(null);setRevision(x=>x+1);}} onSaved={msg=>{setEditing(null);setMessage(msg);setPage(1);setRevision(x=>x+1);}}/>}</>}
    {vendor && tab === "Orders" && <h2>Customer orders</h2>}
    {vendor && tab !== "Business profile" && (loading ? <p role="status">Loading {tab.toLowerCase()}…</p> : !error && <>
      {!rows.length && <div className="empty"><h3>{tab === "Orders" ? "No orders on this page" : "No products on this page"}</h3><p>{tab === "Orders" ? "Orders appear when customers submit an order from your catalogue." : "Add a product to start your catalogue."}</p></div>}
      {tab === "Catalogue" ? products.slice(0,PAGE_SIZE).map(item => <article key={item.id} className="manageRow">{mediaUrl(item.image_url) && <img className="thumb" src={mediaUrl(item.image_url)} alt="" loading="lazy" referrerPolicy="no-referrer"/>}
        <div className="rowTitle"><h3>{item.name}</h3><small>{[item.category,item.stock_status.replaceAll("_"," ")].filter(Boolean).join(" · ")}</small></div><strong>{money(item.offer_price ?? item.selling_price)}</strong>
        {retiring !== item.id ? <div className="actions"><button className="secondary" onClick={()=>{setEditing(item);setMessage("");window.scrollTo({top:0,behavior:"instant"});}}>Edit <span className="srOnly">{item.name}</span></button><button className="danger" onClick={()=>setRetiring(item.id)}>Retire <span className="srOnly">{item.name}</span></button></div> :
        <div className="actions"><span>Remove from public sale?</span><button className="danger" disabled={busy} onClick={()=>mutate(async()=>{await api("/products/" + item.id,{method:"DELETE"});setRetiring(null);setEditing(null);if(products.length===1 && page>1) setPage(page-1);},"Product retired.")}>Confirm retirement</button><button className="secondary" onClick={()=>setRetiring(null)}>Cancel</button></div>}</article>) :
        orders.slice(0,PAGE_SIZE).map(order=><article key={order.id} className="manageRow"><div className="rowTitle"><h3>CC-{order.id}</h3><small>{order.customer_name} · {order.customer_phone}</small><p>Product #{order.product_id} × {order.quantity}</p>{order.delivery_address && <p>Delivery address · {order.delivery_address}</p>}{order.customer_note && <p>Customer note · {order.customer_note}</p>}</div><strong>{money(order.total_price)}</strong><label>Order status<select value={order.status} disabled={busy} onChange={e=>{const status=e.target.value;mutate(async()=>{await api("/orders/"+order.id+"/status",{method:"PATCH",body:JSON.stringify({status})});},"Order status updated.");}}>{statuses.map(s=><option value={s} key={s}>{s.replaceAll("_"," ")}</option>)}</select></label></article>)}
      {(page>1 || rows.length>PAGE_SIZE) && <nav className="pager" aria-label="Workspace pages">{page>1 && <button onClick={()=>setPage(page-1)}>Previous</button>}<span>Page {page}</span>{rows.length>PAGE_SIZE && <button onClick={()=>setPage(page+1)}>Next</button>}</nav>}
    </>)}
  </div>;
}
