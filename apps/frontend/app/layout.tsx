import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: { default: "Customer Connect · Local marketplace", template: "%s · Customer Connect" },
  description: "Discover independent shops, explore their catalogues, and order directly with a local business.",
};
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>
    <a className="skip" href="#main">Skip to content</a>
    <header><div className="shell mast"><Link href="/" className="brand"><span className="mark" aria-hidden="true">cc</span>Customer Connect</Link>
      <nav aria-label="Main navigation"><Link href="/">Marketplace</Link><Link href="/brand-board">Brand Board</Link><Link href="/track">Track order</Link><Link className="vendorLink" href="/vendor/dashboard"><span className="longLabel">Vendor workspace</span><span className="shortLabel">Sell</span></Link></nav>
    </div></header>
    <main id="main">{children}</main>
    <footer><div className="shell footer"><span className="brand">Customer Connect</span><nav aria-label="Footer"><Link href="/track">Track an order</Link><Link href="/feedback">Give feedback</Link><Link href="/vendor/register">Open a storefront →</Link></nav></div></footer>
  </body></html>;
}
