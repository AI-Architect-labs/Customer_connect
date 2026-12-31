import type { Metadata } from "next";
import Link from "next/link";
import { currentShop, mainOrigin } from "@/lib/shop";
import Name from "./Name";
import "./globals.css";

export async function generateMetadata(): Promise<Metadata> {
  const shop = await currentShop();
  if (shop) return { title: { default: shop.name, template: "%s · " + shop.name.replaceAll("%", "") } };
  return {
    title: { default: "Customer Connect · Local marketplace", template: "%s · Customer Connect" },
    description: "Discover independent shops, explore their catalogues, and order directly with a local business.",
  };
}
export default async function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  const shop = await currentShop();
  if (shop) return <html lang="en"><body>
    <a className="skip" href="#main">Skip to content</a>
    <header><div className="shell mast"><Link href="/" className="brand"><span><Name>{shop.name}</Name></span></Link>
      <nav aria-label="Main navigation"><Link href="/">Products</Link><Link href="/track">Track order</Link></nav>
    </div></header>
    <main id="main">{children}</main>
    <footer><div className="shell footer"><span>{shop.name}</span><nav aria-label="Footer"><a href={mainOrigin()}>Powered by Customer Connect</a></nav></div></footer>
  </body></html>;
  return <html lang="en"><body>
    <a className="skip" href="#main">Skip to content</a>
    <header><div className="shell mast"><Link href="/" className="brand"><span className="mark" aria-hidden="true">cc</span>Customer Connect</Link>
      <nav aria-label="Main navigation"><Link href="/">Marketplace</Link><Link href="/brand-board">Brand Board</Link><Link href="/track">Track order</Link><Link className="vendorLink" href="/vendor/dashboard"><span className="longLabel">Vendor workspace</span><span className="shortLabel">Sell</span></Link></nav>
    </div></header>
    <main id="main">{children}</main>
    <footer><div className="shell footer"><span className="brand">Customer Connect</span><nav aria-label="Footer"><Link href="/track">Track an order</Link><Link href="/feedback">Give feedback</Link><Link href="/vendor/register">Open a storefront →</Link></nav></div></footer>
  </body></html>;
}
