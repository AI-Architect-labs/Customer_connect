import Link from "next/link";
import { getProducts, pageNumber, PAGE_SIZE } from "@/lib/api";
import { Pager, ProductGrid } from "./Catalogue";

type Query = { q?: string; city?: string; sort?: string; stock_status?: string; page?: string };
export default async function Home({ searchParams }: { searchParams: Promise<Query> }) {
  const params = await searchParams;
  const filters = {
    q: String(params.q ?? "").trim().slice(0,160), city: String(params.city ?? "").trim().slice(0,100),
    sort: ["price_asc","price_desc"].includes(params.sort ?? "") ? String(params.sort) : "newest",
    stock_status: params.stock_status === "in_stock" ? "in_stock" : "",
  };
  const page = pageNumber(params.page);
  const products = await getProducts(filters, page);
  return <div className="shell page">
    <section className="marketHero"><div className="heroCopy"><h1>Your local<br/><em>marketplace.</em></h1>
      <p>Discover independent shops and order directly from the people behind them.</p></div>
      <div className="storeArt" aria-hidden="true"><div className="artSun"/><div className="artShop"><div className="artAwning"/><div className="shopWindow"/><div className="shopDoor"/></div><div className="artGround"/></div>
    </section>
    <section aria-labelledby="products-heading"><div className="sectionTitle"><h2 id="products-heading">{filters.q ? "Search results" : "Explore products"}</h2><Link href="/brand-board">Browse stores →</Link></div>
    <form className="searchPanel" role="search" action="/"><label className="searchTerm">Search products<input name="q" defaultValue={filters.q} maxLength={160} placeholder="Product, category or shop"/></label>
      <label>City<input name="city" defaultValue={filters.city} maxLength={100} placeholder="Any city"/></label>
      <label>Sort by<select name="sort" defaultValue={filters.sort}><option value="newest">Newest first</option><option value="price_asc">Price · low to high</option><option value="price_desc">Price · high to low</option></select></label>
      <label className="check"><input type="checkbox" name="stock_status" value="in_stock" defaultChecked={!!filters.stock_status}/> In stock</label><button>Search</button>
    </form><ProductGrid products={products} empty={<><h3>{filters.q || filters.city || filters.stock_status ? "No matching products" : "No products on this page"}</h3><p>Explore the Brand Board or change your search.</p><Link href="/brand-board">Visit the Brand Board →</Link></>}/>
    <Pager path="/" filters={filters} page={page} more={products.length > PAGE_SIZE}/></section>
  </div>;
}
