"use client";
import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { api, errorText } from "@/lib/api";

export default function Register() {
  const router = useRouter();
  const [error,setError] = useState("");
  const [busy,setBusy] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true); setError("");
    try {
      await api("/auth/register/vendor",{method:"POST", body:JSON.stringify(Object.fromEntries(Object.entries(values).filter(([,v]) => v !== "")))});
      localStorage.removeItem("cc_vendor_token");
      router.replace("/vendor/dashboard");
    } catch (e) { setError(errorText(e)); setBusy(false); }
  }
  return <div className="shell formWidth page"><div className="pageHead"><h1>Open a storefront</h1><p>Create your business profile and publish your first product.</p></div>
    <form className="form panel compactForm" onSubmit={submit}><label>Email<input name="email" type="email" autoComplete="email" required/></label>
    <label>Password (8 or more characters)<input type="password" name="password" autoComplete="new-password" minLength={8} maxLength={128} required/></label>
    <label>Business name<input name="business_name" autoComplete="organization" minLength={2} maxLength={160} required/></label>
    <label>Business type<input name="business_type" placeholder="e.g. Pottery" minLength={2} maxLength={100} required/></label>
    <label>WhatsApp number with country code<input type="tel" name="whatsapp_number" placeholder="+91…" autoComplete="tel" minLength={8} maxLength={32} required/></label>
    <label>Short name for your shop link (optional)<input name="requested_slug" maxLength={63} placeholder="e.g. ravi-fertilizers"/><small>Choose carefully. Your web address uses it and it stays the same.</small></label>
    <label>City (optional)<input name="city" autoComplete="address-level2" maxLength={100}/></label><label>Locality (optional)<input name="locality" maxLength={160}/></label>
    <label>Contact phone (optional)<input type="tel" name="contact_phone" maxLength={32}/></label>
    <label className="wide">About your business (optional)<textarea name="description" maxLength={2000}/></label>
    {error && <p className="wide error" role="alert">{error}</p>}<div className="actions wide"><button disabled={busy}>{busy ? "Creating store…" : "Create my store"}</button><Link href="/vendor/login">Already have a store?</Link></div></form></div>;
}
