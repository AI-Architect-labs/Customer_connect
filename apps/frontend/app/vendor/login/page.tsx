"use client";

import Link from "next/link";
import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { API_BASE } from "@/lib/api";

export default function VendorLogin() {
  const router = useRouter();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoading(true);
    setError("");
    const form = new FormData(event.currentTarget);
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: form.get("email"), password: form.get("password") }),
    });
    const body = await response.json();
    setLoading(false);
    if (!response.ok) {
      setError(body.detail || "Login failed");
      return;
    }
    localStorage.setItem("cc_vendor_token", body.access_token);
    router.push("/vendor/dashboard");
  }

  return (
    <div className="container narrow pageTop">
      <p className="eyebrow">VENDOR WORKSPACE</p>
      <h1>Sign in to manage your store.</h1>
      <form className="form" onSubmit={submit}>
        <label>Email<input type="email" name="email" required /></label>
        <label>Password<input type="password" name="password" required /></label>
        {error && <p className="error">{error}</p>}
        <button className="button" disabled={loading}>{loading ? "Signing in…" : "Sign in"}</button>
        <p className="muted">No store yet? <Link href="/vendor/register"><strong>Create one</strong></Link>.</p>
      </form>
    </div>
  );
}
