import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ApiError, getVendor, getVendorProducts, pageNumber, PAGE_SIZE } from "@/lib/api";
import { mediaUrl, externalUrl } from "@/lib/display";
import { ProductGrid, Pager } from "../../Catalogue";

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }): Promise<Metadata> {
  const vendor = await getVendor((await params).slug).catch(() => null);
  if (!vendor) return { title: "Store" };
  const description = vendor.description?.slice(0, 160) || [vendor.business_type, vendor.city].filter(Boolean).join(" in ");
  return { title: vendor.business_name, description, openGraph: { title: vendor.business_name, description } };
}

export default async function Storefront({ params, searchParams }: { params: Promise<{ slug: string }>; searchParams: Promise<{page?: string; q?: string}> }) {
  const { slug } = await params;
  const query = await searchParams;
  const page = pageNumber(query.page);
  const q = String(query.q ?? "").trim().slice(0, 180);
  const [vendor,products] = await Promise.all([getVendor(slug),getVendorProducts(slug,page,q)]).catch(err => {
    if(err instanceof ApiError && err.status === 404) notFound();
    throw err;
  });
  const video = externalUrl(vendor.hero_video_url);
  return <div className="shell page"><Link className="backLink" href="/brand-board">← Brand Board</Link>
    <div className="storeHead"><div className="avatar large">{mediaUrl(vendor.logo_url) ? <img src={mediaUrl(vendor.logo_url)} alt="" referrerPolicy="no-referrer"/> : vendor.business_name[0]}</div>
    <div><span className="kicker">{vendor.business_type}</span><h1>{vendor.business_name}</h1><p>{vendor.description}</p><small>{[vendor.locality,vendor.city].filter(Boolean).join(", ")}</small>
    </div></div>
    <h2>Store catalogue</h2>
    <form className="searchPanel" role="search" action={"/stores/" + slug}><label className="searchTerm">Search this store<input name="q" defaultValue={q} maxLength={180} placeholder="Product or category"/></label><button>Search catalogue</button></form>
    {video && <section className="storeVideo"><h2>From the studio</h2>{/\.(mp4|webm|ogv)$/i.test(new URL(video).pathname) && <video controls playsInline preload="none" aria-label={vendor.business_name + " demonstration video"} src={video}/>}<p><a href={video} target="_blank" rel="noopener noreferrer">Watch the store video ↗</a></p></section>}
    <ProductGrid products={products} empty={<><h3>{q ? "No matching products" : "No products on this page"}</h3><Link href={q ? "/stores/" + slug : "/"}>{q ? "See all store products" : "Explore the marketplace"} →</Link></>}/>
    <Pager path={"/stores/" + slug} filters={{q}} page={page} more={products.length > PAGE_SIZE}/></div>;
}
