import type { Metadata } from "next";
import Link from "next/link";
import FeedbackForm from "../FeedbackForm";

export const metadata: Metadata = { title: "Give feedback" };
export default function FeedbackPage() {
  return <div className="shell formWidth page"><div className="pageHead"><h1>Give feedback</h1>
    <p>Tell us how Customer Connect works for you. For a specific order, use the form on its <Link href="/track">tracking page</Link>.</p></div>
    <FeedbackForm path="/feedback" audience="customer"/></div>;
}
