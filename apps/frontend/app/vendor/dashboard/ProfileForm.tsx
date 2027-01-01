"use client";
import { FormEvent, useState } from "react";
import { api, errorText } from "@/lib/api";
import { mediaUrl } from "@/lib/display";
import { preparePhoto } from "@/lib/photo";
import type { VendorProfile } from "@/lib/types";

export default function ProfileForm({vendor,onSaved}:{vendor: VendorProfile; onSaved:(vendor: VendorProfile)=>void}) {
  const [error,setError] = useState("");
  const [busy,setBusy] = useState(false);
  const [logoKey,setLogoKey] = useState(0);
  const logo = mediaUrl(vendor.logo_url);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const file = form.get("logo_file");
    const payload = Object.fromEntries(Array.from(form).filter(([k]) => k !== "logo_file" && k !== "remove_logo").map(([k,v])=>[k,v || null]));
    if (form.has("remove_logo")) payload.logo_url = null;
    let stored = false;
    setBusy(true); setError("");
    try {
      const logo = file instanceof File && file.size > 0 ? await preparePhoto(file) : null;
      let saved = await api<VendorProfile>("/vendors/me",{method:"PATCH",body:JSON.stringify(payload)});
      stored = true;
      if (logo) {
        const image = new FormData(); image.set("image",logo);
        saved = await api<VendorProfile>("/vendors/me/logo",{method:"POST",body:image});
        setLogoKey(key => key + 1);
      }
      onSaved(saved);
    } catch(e) { setError((stored ? "Profile saved, but not the logo. " : "") + errorText(e)); } finally { setBusy(false); }
  }
  return <form className="form panel compactForm" onSubmit={submit}><h2 className="wide">Business profile</h2>
    <label>Business name<input name="business_name" minLength={2} maxLength={160} defaultValue={vendor.business_name} required/></label>
    <label>Business type<input name="business_type" minLength={2} maxLength={100} defaultValue={vendor.business_type} required/></label>
    <label>WhatsApp number with country code<input type="tel" name="whatsapp_number" minLength={8} maxLength={32} defaultValue={vendor.whatsapp_number} required/></label>
    <label>Contact phone<input type="tel" name="contact_phone" maxLength={32} defaultValue={vendor.contact_phone ?? ""}/></label>
    <label>City<input name="city" maxLength={100} defaultValue={vendor.city ?? ""}/></label><label>Locality<input name="locality" maxLength={160} defaultValue={vendor.locality ?? ""}/></label>
    <label className="wide">Store video link (optional)<input name="hero_video_url" type="url" defaultValue={vendor.hero_video_url ?? ""}/></label>
    <div className="wide logoField">{logo && <div className="avatar large"><img src={logo} alt="Current logo" referrerPolicy="no-referrer"/></div>}
      <label>Shop logo (JPEG, PNG or WebP)<input key={logoKey} name="logo_file" type="file" accept="image/jpeg,image/png,image/webp"/><small>Choose a photo from your phone or computer.</small></label>
      {logo && <label className="check" key={logo}><input type="checkbox" name="remove_logo"/>Remove the current logo</label>}</div>
    <label className="wide">About your business<textarea name="description" maxLength={2000} defaultValue={vendor.description ?? ""}/></label>
    {error && <p role="alert" className="error wide">{error}</p>}<div className="wide"><button disabled={busy}>{busy ? "Saving…" : "Save profile"}</button></div></form>;
}
