"use client";
import { FormEvent, useState } from "react";
import { api, errorText } from "@/lib/api";
import { preparePhoto } from "@/lib/photo";
import type { Product } from "@/lib/types";

type Props = { product?: Product; onSaved: (message: string) => void; onCancel: () => void };
export default function ProductForm({ product, onSaved, onCancel }: Props) {
  const [savedId,setSavedId] = useState<number | undefined>(product?.id);
  const [error,setError] = useState("");
  const [busy,setBusy] = useState(false);
  const [kind,setKind] = useState(product?.kind ?? "product");
  const service = kind === "service";
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const file = form.get("image_file");
    if(form.get("offer_price") && Number(form.get("offer_price")) > Number(form.get("selling_price"))) { setError("Offer price must be at or below the selling price."); return; }
    setBusy(true); setError("");
    let stored = false;
    try {
      const photo = file instanceof File && file.size > 0 ? await preparePhoto(file) : null;
      const payload = Object.fromEntries(Array.from(form.entries()).filter(([key]) => key !== "image_file").map(([key,value]) => [key,value || null]));
      const persisted = await api<Product>(savedId ? "/products/" + savedId : "/products", { method: savedId ? "PATCH" : "POST", body: JSON.stringify(payload) });
      setSavedId(persisted.id); stored = true;
      if(photo) {
        const image = new FormData(); image.set("image",photo);
        await api("/products/" + persisted.id + "/image", {method:"POST", body:image});
      }
      onSaved(product ? "Product updated." : "Product published.");
    } catch(err) {
      setError((stored ? "Product saved. Retry the image upload here. " : "") + errorText(err));
    } finally { setBusy(false); }
  }
  return <form className="form panel compactForm" onSubmit={submit}><h2 className="wide">{product ? "Edit product" : "Add a product"}</h2>
    <label className="wide">What are you listing?<select name="kind" value={kind} onChange={event => setKind(event.target.value as Product["kind"])}><option value="product">A product customers order</option><option value="service">A service customers enquire about, such as interior design</option></select></label>
    <label>{service ? "Service name" : "Product name"}<input name="name" defaultValue={product?.name} minLength={2} maxLength={180} required/></label>
    <label>Category<input name="category" defaultValue={product?.category ?? ""} maxLength={100}/></label>
    <label>{service ? "Starting price (₹)" : "Selling price (₹)"}<input type="number" name="selling_price" min="0.01" step="0.01" defaultValue={product?.selling_price} required/></label>
    <label>Offer price (₹)<input type="number" name="offer_price" min="0.01" step="0.01" defaultValue={product?.offer_price ?? ""}/></label>
    <label>Original price (₹)<input name="original_price" type="number" min="0" step="0.01" defaultValue={product?.original_price ?? ""}/></label>
    <label>Market price (₹)<input name="market_price" type="number" min="0" step="0.01" defaultValue={product?.market_price ?? ""}/></label>
    <label>Availability<select name="stock_status" defaultValue={product?.stock_status ?? "in_stock"}><option value="in_stock">{service ? "Taking enquiries" : "In stock"}</option><option value="out_of_stock">{service ? "Not taking enquiries" : "Out of stock"}</option></select></label>
    <label>Product image (JPEG, PNG or WebP)<input name="image_file" type="file" accept="image/jpeg,image/png,image/webp"/><small>Large photos are resized for you.</small></label>
    <label className="wide">Image URL (optional)<input name="image_url" defaultValue={product?.image_url ?? ""} maxLength={500} placeholder="https://…"/></label>
    <label className="wide">Description<textarea name="description" defaultValue={product?.description ?? ""} maxLength={2000}/></label>
    {error && <p className="wide error" role="alert">{error}</p>}<div className="actions wide"><button disabled={busy}>{busy ? "Saving…" : product ? "Save product" : "Publish product"}</button><button className="secondary" type="button" onClick={onCancel} disabled={busy}>Close</button></div></form>;
}
