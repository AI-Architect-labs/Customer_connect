import Link from "next/link";
export default function NotFound() {
  return <div className="shell page"><div className="empty"><h1>Page unavailable</h1><p>This store or product may have moved or closed.</p><Link href="/">Return to the marketplace →</Link></div></div>;
}
