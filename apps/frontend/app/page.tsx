import type { Metadata } from "next";
import Link from "next/link";
import { getCategories, getProducts, pageNumber, PAGE_SIZE } from "@/lib/api";
import { currentShop } from "@/lib/shop";
import { Pager, ProductGrid } from "./Catalogue";
import Storefront, { generateMetadata as shopMetadata } from "./stores/[slug]/page";

type Query = { q?: string; city?: string; sort?: string; stock_status?: string; kind?: string; category?: string; min_price?: string; max_price?: string; page?: string };
const text = (value: unknown, limit: number) => String(value ?? "").trim().slice(0, limit);
const price = (value: unknown) => /^\d{1,9}(\.\d{1,2})?$/.test(text(value, 12)) ? text(value, 12) : "";

export async function generateMetadata(): Promise<Metadata> {
  const shop = await currentShop();
  return shop ? shopMetadata({ params: Promise.resolve(shop) }) : {};
}

export default async function Home({ searchParams }: { searchParams: Promise<Query> }) {
  const shop = await currentShop();
  if (shop) return <Storefront params={Promise.resolve(shop)} searchParams={searchParams}/>;
  const params = await searchParams;
  const filters = {
    q: text(params.q, 160), city: text(params.city, 100), category: text(params.category, 100),
    kind: ["product", "service"].includes(params.kind ?? "") ? String(params.kind) : "",
    min_price: price(params.min_price), max_price: price(params.max_price),
    sort: ["price_asc", "price_desc"].includes(params.sort ?? "") ? String(params.sort) : "",
    stock_status: params.stock_status === "in_stock" ? "in_stock" : "",
  };
  const page = pageNumber(params.page);
  const [products, categories] = await Promise.all([getProducts(filters, page), getCategories()]);
  const { q, city, category, ...refinements } = filters;
  const refined = Object.values(refinements).filter(Boolean).length;
  const narrowed = Boolean(q || city || category || refined);
  const browsing = !narrowed && page === 1;
  return <div className="shell page">
    {browsing && <section className="marketHero"><div className="heroCopy"><div className="heroTitle"><h1>Your local<br/><em>marketplace.</em></h1></div>
      <p>Discover independent shops and order directly from the people behind them.</p></div>
      <div className="storeArt" aria-hidden="true"><div className="artSun"/><div className="artShop"><div className="artAwning"/><div className="shopWindow"/><div className="shopDoor"/></div><div className="artGround"/></div>
    </section>}
    <section aria-labelledby="products-heading"><div className="sectionTitle"><h2 id="products-heading">{q ? "Search results" : category || "Explore products"}</h2><Link href="/brand-board">Browse stores →</Link></div>
    <form className="searchPanel" role="search" action="/">
      <label className="searchTerm">Search products<input name="q" defaultValue={q} maxLength={160} placeholder="Product, category or shop"/></label>
      <label>City<input name="city" defaultValue={city} maxLength={100} placeholder="Any city"/></label>
      {category && <input type="hidden" name="category" value={category}/>}
      <button>Search</button>
      <details className="filters" open={refined > 0}><summary>Price, type and sorting{refined > 0 && ` (${refined} on)`}</summary><div>
        <label>Lowest price (₹)<input type="number" name="min_price" min="0" step="0.01" inputMode="decimal" defaultValue={filters.min_price}/></label>
        <label>Highest price (₹)<input type="number" name="max_price" min="0" step="0.01" inputMode="decimal" defaultValue={filters.max_price}/></label>
        <label>Type<select name="kind" defaultValue={filters.kind}><option value="">Products and services</option><option value="product">Products</option><option value="service">Services</option></select></label>
        <label>Sort by<select name="sort" defaultValue={filters.sort}><option value="">Newest first</option><option value="price_asc">Price · low to high</option><option value="price_desc">Price · high to low</option></select></label>
        <label className="check"><input type="checkbox" name="stock_status" value="in_stock" defaultChecked={!!filters.stock_status}/> Available now</label>
      </div></details>
    </form>
    {categories.length > 0 && <nav className="chips" aria-label="Categories">{categories.map(item => <Link key={item.category} href={"/?category=" + encodeURIComponent(item.category)} aria-current={item.category.toLowerCase() === category.toLowerCase() ? "true" : undefined}>{item.category}</Link>)}</nav>}
    {narrowed && <p className="resultNote"><Link href="/">Clear search and filters</Link></p>}
    <ProductGrid products={products} empty={<><h3>{narrowed ? "No matching products" : "No products on this page"}</h3><p>Explore the Brand Board or change your search.</p><Link href="/brand-board">Visit the Brand Board →</Link></>}/>
    <Pager path="/" filters={filters} page={page} more={products.length > PAGE_SIZE}/></section>
    {browsing && <section className="howItWorks" aria-labelledby="how"><h2 id="how">How ordering works</h2><ol>
      <li><h3>Choose</h3><p>Compare prices and store locations, then place an order. No account needed.</p></li>
      <li><h3>Chat</h3><p>Agree delivery and payment with the store on WhatsApp.</p></li>
      <li><h3>Track</h3><p>Follow each step with your private tracking link.</p></li></ol></section>}
  </div>;
}
