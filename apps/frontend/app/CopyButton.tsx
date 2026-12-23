"use client";

import { useState } from "react";

/** Copies text, or shows it for manual copying when the browser blocks clipboard access. */
export default function CopyButton({ text, label }: { text: string; label: string }) {
  const [state, setState] = useState<"idle" | "copied" | "manual">("idle");
  async function copy() {
    try {
      await navigator.clipboard.writeText(text);
      setState("copied");
    } catch {
      setState("manual");
    }
  }
  if (state === "manual") {
    return <label className="wideField">Copy this link<input readOnly value={text} onFocus={event => event.target.select()} autoFocus /></label>;
  }
  return <>
    <button type="button" className="secondary" onClick={copy}>{state === "copied" ? "Link copied" : label}</button>
    <span className="srOnly" role="status">{state === "copied" ? "Link copied" : ""}</span>
  </>;
}
