"use client";
import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { api, errorText } from "@/lib/api";

export default function Login() {
  const router = useRouter();
  const [busy,setBusy] = useState(false);
  const [error,setError] = useState("");
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true); setError("");
    try {
      await api("/auth/login", { method: "POST", body: JSON.stringify(Object.fromEntries(form)) });
      localStorage.removeItem("cc_vendor_token");
      router.replace("/vendor/dashboard");
    } catch(err) { setError(errorText(err)); setBusy(false); }
  }
  return <div className="shell narrow page"><div className="pageHead"><h1>Vendor sign in</h1><p>Manage your storefront, catalogue and customer orders.</p></div>
    <form className="form panel" onSubmit={submit}><label>Email<input type="email" name="email" autoComplete="username" required/></label>
    <label>Password<input type="password" name="password" autoComplete="current-password" required/></label>
    {error && <p role="alert" className="error">{error}</p>}<button disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button><small>New to Customer Connect? <Link href="/vendor/register">Open a store →</Link></small><small>Forgot your password? Contact the Customer Connect team. They will check your store details and give you a temporary one.</small></form></div>;
}
