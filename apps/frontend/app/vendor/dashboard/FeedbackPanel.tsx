"use client";

import { useState } from "react";
import { when } from "@/lib/display";
import type { SharedFeedback, VendorSummary } from "@/lib/types";
import FeedbackForm from "../../FeedbackForm";

export function FeedbackList({ rows, summary }: { rows: SharedFeedback[]; summary: VendorSummary | null }) {
  return <>
    {summary?.average_rating != null && <p><strong>{summary.average_rating} out of 5</strong> across {summary.feedback_count} {summary.feedback_count === 1 ? "response" : "responses"}. Only you and Customer Connect can see this.</p>}
    {rows.map(row => <article key={row.id} className="orderCard">
      <div className="orderTop"><div className="rowTitle"><h3>{row.rating} out of 5</h3><small>CC-{row.order_id} · {when(row.created_at)}{row.ease ? ` · Ease ${row.ease} out of 5` : ""}</small></div></div>
      <dl className="facts">
        {row.problem && <><dt>Problem</dt><dd>{row.problem}</dd></>}
        {row.suggestion && <><dt>Suggestion</dt><dd>{row.suggestion}</dd></>}
        {row.comment && <><dt>Comment</dt><dd>{row.comment}</dd></>}
      </dl>
    </article>)}
  </>;
}

export function PlatformFeedback({ orders }: { orders: { id: number; label: string }[] }) {
  const [open, setOpen] = useState(false);
  return <section className="platformFeedback"><h2>Help us improve Customer Connect</h2>
    {open ? <FeedbackForm path="/feedback/vendor" audience="vendor" orders={orders} />
      : <><p>Tell us what works and what gets in your way.</p><button className="secondary" onClick={() => setOpen(true)}>Give feedback</button></>}
  </section>;
}
