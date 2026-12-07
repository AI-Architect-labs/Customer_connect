"use client";
import { FormEvent, useState } from "react";
import { api, errorText } from "@/lib/api";
import type { VendorProfile } from "@/lib/types";

export default function ProfileForm({vendor,onSaved}:{vendor: VendorProfile; onSaved:(vendor: VendorProfile)=>void}) {
  const [error,setError] = useState("");
  const [busy,setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const payload = Object.fromEntries(Array.from(new FormData(event.currentTarget)).map(([k,v])=>[k,v || null]));
    setBusy(true); setError("");
    try { onSaved(await api<VendorProfile>("/vendors/me",{method:"PATCH",body:JSON.stringify(payload)})); }
    catch(e) { setError(errorText(e)); } finally { setBusy(false); }
  }
  return <form className="form panel compactForm" onSubmit={submit}><h2 className="wide">Business profile</h2>
    <label>Business name<input name="business_name" minLength={2} maxLength={160} defaultValue={vendor.business_name} required/></label>
    <label>Business type<input name="business_type" minLength={2} maxLength={100} defaultValue={vendor.business_type} required/></label>
    <label>WhatsApp number with country code<input type="tel" name="whatsapp_number" minLength={8} maxLength={32} defaultValue={vendor.whatsapp_number} required/></label>
    <label>Contact phone<input type="tel" name="contact_phone" maxLength={32} defaultValue={vendor.contact_phone ?? ""}/></label>
    <label>City<input name="city" maxLength={100} defaultValue={vendor.city ?? ""}/></label><label>Locality<input name="locality" maxLength={160} defaultValue={vendor.locality ?? ""}/></label>
    <label>Store video URL<input name="hero_video_url" type="url" defaultValue={vendor.hero_video_url ?? ""}/></label>
    <label>Logo URL<input name="logo_url" type="url" defaultValue={vendor.logo_url ?? ""}/></label>
    <label className="wide">About your business<textarea name="description" maxLength={2000} defaultValue={vendor.description ?? ""}/></label>
    {error && <p role="alert" className="error wide">{error}</p>}<div className="wide"><button disabled={busy}>{busy ? "Saving…" : "Save profile"}</button></div></form>;
}
