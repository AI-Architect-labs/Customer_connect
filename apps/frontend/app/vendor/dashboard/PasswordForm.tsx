"use client";

import { FormEvent, useState } from "react";
import { api, errorText } from "@/lib/api";

export default function PasswordForm() {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [done, setDone] = useState(false);
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setDone(false);
    if (data.get("new_password") !== data.get("repeat_password")) { setError("The new passwords do not match."); return; }
    setBusy(true); setError("");
    try {
      await api("/auth/password", { method: "POST", body: JSON.stringify({ current_password: data.get("current_password"), new_password: data.get("new_password") }) });
      form.reset();
      setDone(true);
    } catch (err) { setError(errorText(err)); } finally { setBusy(false); }
  }
  return <form className="form panel compactForm passwordForm" onSubmit={submit}><h2 className="wide">Change password</h2>
    <label className="wide">Current password<input type="password" name="current_password" autoComplete="current-password" maxLength={128} required /></label>
    <label>New password (8 or more characters)<input type="password" name="new_password" autoComplete="new-password" minLength={8} maxLength={128} required /></label>
    <label>Repeat new password<input type="password" name="repeat_password" autoComplete="new-password" minLength={8} maxLength={128} required /></label>
    {error && <p className="error wide" role="alert">{error}</p>}
    {done && <p className="wide" role="status">Password changed. Other devices were signed out.</p>}
    <div className="wide"><button className="secondary" disabled={busy}>{busy ? "Changing…" : "Change password"}</button></div>
  </form>;
}
