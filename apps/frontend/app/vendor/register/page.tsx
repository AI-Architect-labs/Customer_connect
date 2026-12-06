"use client";

import { FormEvent, useState } from "react";
import { API_BASE } from "@/lib/api";

export default function VendorRegister() {
  const [result, setResult] = useState<{ vendor_slug: string; access_token: string } | null>(null);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault(); setError("");
    const data = Object.fromEntries(new FormData(event.currentTarget).entries());
    const response = await fetch(`${API_BASE}/auth/register/vendor`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data),
    });
    const body = await response.json();
    if (!response.ok) { setError(body.detail || "Registration failed"); return; }
    localStorage.setItem("cc_vendor_token", body.access_token);
    setResult(body);
  }

  if (result) return (
    <div className="container narrow pageTop">
      <div className="successBox"><h1>Your store is created.</h1><p>Store URL: <a href={`/stores/${result.vendor_slug}`}>/stores/{result.vendor_slug}</a></p><p>Your login token has been stored in this browser for the upcoming vendor dashboard.</p></div>
    </div>
  );

  return (
    <div className="container narrow pageTop">
      <p className="eyebrow">START YOUR BUSINESS ONLINE</p>
      <h1>Create a Customer Connect store</h1>
      <p className="lede">Your public store will receive its own unique URL. Custom domains can be connected in a later infrastructure phase.</p>
      <form className="form" onSubmit={submit}>
        <label>Email<input type="email" name="email" required /></label>
        <label>Password<input type="password" name="password" minLength={8} required /></label>
        <label>Business name<input name="business_name" required /></label>
        <label>Business type<input name="business_type" placeholder="Clothing, Pickles, Farm Produce…" required /></label>
        <label>Preferred store name<input name="requested_slug" placeholder="my-store (optional)" /></label>
        <label>WhatsApp number<input name="whatsapp_number" placeholder="+91..." required /></label>
        <label>Contact phone<input name="contact_phone" /></label>
        <label>City<input name="city" /></label>
        <label>Locality<input name="locality" /></label>
        <label>About your business<textarea name="description" /></label>
        {error && <p className="error">{error}</p>}
        <button className="button" type="submit">Create my store</button>
      </form>
    </div>
  );
}
