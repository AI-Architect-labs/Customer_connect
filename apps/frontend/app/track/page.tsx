import type { Metadata } from "next";
import TrackOrder from "./TrackOrder";

export const metadata: Metadata = { title: "Track an order", robots: { index: false } };
export default function TrackPage() {
  return <div className="shell page"><TrackOrder/></div>;
}
