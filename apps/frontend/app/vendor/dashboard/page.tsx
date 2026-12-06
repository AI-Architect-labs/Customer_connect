"use client";

import Link from "next/link";
import { FormEvent, useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { API_BASE } from "@/lib/api";
import type { Order, Product, Vendor } from "@/lib/types";

const ORDER_STATUSES = ["initiated", "confirmed", "packed", "out_for_delivery", "delivered", "cancelled"];

export default function VendorDashboard() {
  const router = useRouter();
  const [vendor, setVendor] = useState<Vendor | null>(null);
  const [products, setProducts] = useState<Product[]>([]);
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  const authFetch = useCallback(async (path: string, init: RequestInit = {}) => {
    const token = localStorage.getItem("cc_vendor_token");
    if (!token) throw new Error("AUTH_REQUIRED");
    return fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { ...(init.headers || {}), Authorization: `Bearer ${token}` },
    });
  }, []);

  const refresh = useCallback(async () => {
    try {
      const [vendorRes, productRes, orderRes] = await Promise.all([
        authFetch("/vendors/me"),
        authFetch("/products/vendor/mine"),
        authFetch("/orders/vendor"),
      ]);
      if ([vendorRes, productRes, orderRes].some((response) => response.status === 401)) {
        localStorage.removeItem("cc_vendor_token");
        router.push("/vendor/login");
        return;
      }
      if (!vendorRes.ok || !productRes.ok || !orderRes.ok) throw new Error("Unable to load vendor workspace");
      setVendor(await vendorRes.json());
      setProducts(await productRes.json());
      setOrders(await orderRes.json());
      setError("");
    } catch (err) {
      if (err instanceof Error && err.message === "AUTH_REQUIRED") router.push("/vendor/login");
      else setError(err instanceof Error ? err.message : "Unable to load dashboard");
    } finally {
      setLoading(false);
    }
  }, [authFetch, router]);

  useEffect(() => { refresh(); }, [refresh]);

  async function createProduct(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    const payload = {
      name: data.get("name"),
      category: data.get("category") || null,
      description: data.get("description") || null,
      selling_price: data.get("selling_price"),
      offer_price: data.get("offer_price") || null,
      image_url: data.get("image_url") || null,
      stock_status: "in_stock",
    };
    const response = await authFetch("/products", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not create product");
      return;
    }
    const created = await response.json();
    const image = data.get("image_file");
    if (image instanceof File && image.size > 0) {
      const upload = new FormData();
      upload.append("image", image);
      const imageResponse = await authFetch(`/products/${created.id}/image`, { method: "POST", body: upload });
      if (!imageResponse.ok) {
        const imageBody = await imageResponse.json();
        setError(`Product created, but image upload failed: ${imageBody.detail || "unknown error"}`);
      }
    }
    form.reset();
    await refresh();
  }

  async function removeProduct(productId: number) {
    const response = await authFetch(`/products/${productId}`, { method: "DELETE" });
    if (response.ok) await refresh();
  }

  async function setOrderStatus(orderId: number, status: string) {
    const response = await authFetch(`/orders/${orderId}/status`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status }),
    });
    if (response.ok) await refresh();
  }

  function logout() {
  localStorage.removeItem("cc_vendor_token");
  window.location.replace("/vendor/login");
  }

  if (loading) return <div className="container pageTop"><p>Loading vendor workspace…</p></div>;

  return (
    <div className="container pageTop">
      <div className="dashboardHeader">
        <div>
          <p className="eyebrow">VENDOR DASHBOARD</p>
          <h1>{vendor?.business_name || "Your store"}</h1>
          {vendor && <Link href={`/stores/${vendor.slug}`} target="_blank">Open public storefront ↗</Link>}
        </div>
        <button className="button secondary" onClick={logout}>Log out</button>
      </div>
      {error && <p className="error">{error}</p>}

      <section className="dashboardSection">
        <h2>Add a product</h2>
        <form className="form compactForm" onSubmit={createProduct}>
          <label>Product name<input name="name" required /></label>
          <label>Category<input name="category" /></label>
          <label>Selling price (₹)<input name="selling_price" type="number" min="1" step="0.01" required /></label>
          <label>Offer price (₹)<input name="offer_price" type="number" min="1" step="0.01" /></label>
          <label>Product image<input name="image_file" type="file" accept="image/jpeg,image/png,image/webp" /></label>
          <label>Or image URL<input name="image_url" type="url" placeholder="https://..." /></label>
          <label className="wide">Description<textarea name="description" /></label>
          <button className="button" type="submit">Publish product</button>
        </form>
      </section>

      <section className="dashboardSection">
        <div className="sectionTitle"><h2>Products</h2><span className="muted">{products.length} active</span></div>
        <div className="tableWrap"><table><thead><tr><th>Product</th><th>Price</th><th>Stock</th><th></th></tr></thead><tbody>
          {products.map((product) => <tr key={product.id}><td><strong>{product.name}</strong><br/><span className="muted">{product.category}</span></td><td>₹{product.offer_price || product.selling_price}</td><td>{product.stock_status}</td><td><button className="textButton" onClick={() => removeProduct(product.id)}>Remove</button></td></tr>)}
        </tbody></table></div>
        {!products.length && <p className="empty">No products yet.</p>}
      </section>

      <section className="dashboardSection">
        <div className="sectionTitle"><h2>Orders</h2><span className="muted">{orders.length} recorded</span></div>
        <div className="tableWrap"><table><thead><tr><th>Order</th><th>Customer</th><th>Total</th><th>Status</th></tr></thead><tbody>
          {orders.map((order) => <tr key={order.id}><td><strong>CC-{order.id}</strong><br/><span className="muted">Product #{order.product_id} × {order.quantity}</span></td><td>{order.customer_name}<br/><span className="muted">{order.customer_phone}</span></td><td>₹{order.total_price}</td><td><select value={order.status} onChange={(event) => setOrderStatus(order.id, event.target.value)}>{ORDER_STATUSES.map((status) => <option key={status} value={status}>{status.replaceAll("_", " ")}</option>)}</select></td></tr>)}
        </tbody></table></div>
        {!orders.length && <p className="empty">No orders yet.</p>}
      </section>
    </div>
  );
}
