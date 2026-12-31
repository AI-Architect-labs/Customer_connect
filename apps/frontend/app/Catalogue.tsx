import Link from "next/link";
import { PAGE_SIZE, type Filters } from "@/lib/api";
import { mediaUrl, money } from "@/lib/display";
import Name from "./Name";
import type { Product } from "@/lib/types";

export function ProductImage({ product, eager = false }: { product: Product; eager?: boolean }) {
  const url = mediaUrl(product.image_url);
  return <div className="productImage">{url
    ? <img src={url} alt={product.name} loading={eager ? "eager" : "lazy"} referrerPolicy="no-referrer" />
    : <span className="photoPlaceholder" aria-label="No product photo">{product.name.slice(0,1)}</span>}</div>;
}
export function Price({ product }: { product: Product }) {
  return <div className="priceRow"><strong>{product.kind === "service" && <span className="from">From </span>}{money(product.offer_price ?? product.selling_price)}</strong>{product.offer_price && <del>{money(product.selling_price)}</del>}</div>;
}
export function ProductCard({ product }: { product: Product }) {
  return <article className="card productCard"><Link className="photoLink" href={"/products/" + product.id} aria-label={"View " + product.name}><ProductImage product={product} /></Link>
    <div className="cardBody">{(product.category || product.kind === "service") && <span className="kicker">{[product.kind === "service" ? "Service" : null, product.category].filter(Boolean).join(" · ")}</span>}
    <h3><Link href={"/products/" + product.id}><Name>{product.name}</Name></Link></h3><Price product={product}/>
    {product.vendor_slug && <Link className="shopLink" href={"/stores/" + encodeURIComponent(product.vendor_slug)}><Name>{product.vendor_name ?? ""}</Name> →</Link>}
    {(product.vendor_locality || product.vendor_city) && <small>{[product.vendor_locality, product.vendor_city].filter(Boolean).join(", ")}</small>}
    {product.stock_status === "out_of_stock" && <small className="soldOut">{product.kind === "service" ? "Not taking enquiries" : "Out of stock"}</small>}</div>
  </article>;
}
export function Pager({ path, filters, page, more }: { path: string; filters?: Filters; page: number; more: boolean }) {
  const href = (n: number) => {
    const qs = new URLSearchParams(Object.entries(filters || {}).filter(([,value]) => !!value));
    if(n > 1) qs.set("page", String(n));
    return path + (qs.size ? "?" + qs.toString() : "");
  };
  return (page > 1 || more) && <nav aria-label="Results pages" className="pager">
    {page > 1 && <Link href={href(page - 1)}>← Previous</Link>}<span>Page {page}</span>{more && <Link href={href(page + 1)}>Next →</Link>}
  </nav>;
}
export function ProductGrid({ products, empty }: { products: Product[]; empty: React.ReactNode }) {
  return products.length ? <div className="grid products">{products.slice(0,PAGE_SIZE).map(product => <ProductCard key={product.id} product={product}/>)}</div> : <div className="empty">{empty}</div>;
}
