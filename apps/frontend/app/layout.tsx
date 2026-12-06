import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "Customer Connect",
  description: "Discover and buy from local businesses directly.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <header className="siteHeader">
          <Link href="/" className="brand">Customer Connect</Link>
          <nav>
            <Link href="/brand-board">Brand Board</Link>
            <Link href="/vendor/login">Vendor Login</Link>
            <Link href="/vendor/register">Start a Store</Link>
          </nav>
        </header>
        <main>{children}</main>
        <footer>Local businesses. Direct relationships. Simple commerce.</footer>
      </body>
    </html>
  );
}
