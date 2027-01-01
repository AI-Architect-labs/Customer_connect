import type { Metadata } from "next";
import Link from "next/link";
import { notFound, redirect } from "next/navigation";
import { ApiError, getProduct } from "@/lib/api";
import { Price, ProductImage } from "../../Catalogue";
import { currentShop, mainOrigin } from "@/lib/shop";
import { money } from "@/lib/display";
import Name from "../../Name";
import OrderButton from "../../stores/[slug]/OrderButton";

type Props = { params: Promise<{id:string}> };
export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const product = await getProduct(Number((await params).id)).catch(() => null);
  if (!product) return { title: "Product" };
  const description = product.description?.slice(0, 160) || `Available from ${product.vendor_name}.`;
  return { title: product.name, description, openGraph: { title: product.name, description, images: product.image_url ? [product.image_url] : [] } };
}

export default async function ProductDetail({ params }: Props) {
  const {id} = await params;
  if (!/^\d+$/.test(id) || !Number.isSafeInteger(Number(id))) notFound();
  const product = await getProduct(Number(id)).catch(error => {
    if(error instanceof ApiError && error.status === 404) notFound();
    throw error;
  });
  const shop = await currentShop();
  // Another shop's product must not appear under this shop's name.
  if (shop && shop.slug !== product.vendor_slug) redirect(mainOrigin() + "/products/" + product.id);
  return <div className="shell page"><Link href="/" className="backLink">← {shop ? "All products" : "Marketplace"}</Link><div className="detail">
    <ProductImage product={product} eager/><section><span className="kicker">{[product.kind === "service" ? "Service" : null, product.category].filter(Boolean).join(" · ")}</span><h1><Name>{product.name}</Name></h1>
    {product.vendor_slug && !shop && <Link className="shopLink" href={"/stores/" + product.vendor_slug}><Name>{product.vendor_name ?? ""}</Name> →</Link>}
    <small>{[product.vendor_locality, product.vendor_city].filter(Boolean).join(", ")}</small><Price product={product}/>
    <p className="copy">{product.description && <Name>{product.description}</Name>}</p>
    {(product.original_price || product.market_price) && <dl className="referencePrices">
      {product.original_price && <><dt>Original price</dt><dd>{money(product.original_price)}</dd></>}
      {product.market_price && <><dt>Market price</dt><dd>{money(product.market_price)}</dd></>}
    </dl>}
    {product.stock_status === "out_of_stock" ? <div className="notice">{product.kind === "service" ? "Not taking enquiries right now" : "Currently out of stock"}</div> : <OrderButton product={product}/>}
  </section></div></div>;
}
