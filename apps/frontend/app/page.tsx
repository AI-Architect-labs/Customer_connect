import Link from "next/link";
import { getProducts } from "@/lib/api";

export default async function Home({ searchParams }: { searchParams: Promise<{ q?: string }> }) {
  const params = await searchParams;
  const q = params.q || "";
  const products = await getProducts(q);

  return (
    <div className="container">
      <section className="hero">
        <p className="eyebrow">YOUR LOCAL MARKET, ONLINE</p>
        <h1>Discover products from independent businesses around you.</h1>
        <p>Search across local vendors, compare options, and continue the order directly with the business on WhatsApp.</p>
        <form className="search" action="/">
          <input name="q" defaultValue={q} placeholder="Search sarees, pickles, milk, paintings…" />
          <button type="submit">Search</button>
        </form>
      </section>

      <section>
        <div className="sectionTitle"><h2>{q ? `Results for “${q}”` : "Latest products"}</h2><Link href="/brand-board">Explore vendors →</Link></div>
        <div className="grid">
          {products.map((product) => (
            <article className="card" key={product.id}>
              <div className="productImage" style={product.image_url ? { backgroundImage: `url(${product.image_url})` } : undefined} />
              <p className="muted">{product.category || "Local product"}</p>
              <h3>{product.name}</h3>
              <p>{product.description || "Sold directly by a Customer Connect vendor."}</p>
              <div className="priceRow"><strong>₹{product.offer_price || product.selling_price}</strong>{product.offer_price && <span className="strike">₹{product.selling_price}</span>}</div>
              {product.vendor_slug && <Link className="button secondary" href={`/stores/${product.vendor_slug}`}>{product.vendor_name || "View store"}</Link>}
            </article>
          ))}
        </div>
        {!products.length && <div className="empty">No products found yet. Start by registering the first vendor store.</div>}
      </section>
    </div>
  );
}
