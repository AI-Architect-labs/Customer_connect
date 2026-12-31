import Link from "next/link";
import { getVendors, pageNumber, PAGE_SIZE } from "@/lib/api";
import { mediaUrl } from "@/lib/display";
import Name from "../Name";
import { Pager } from "../Catalogue";

export const metadata = { title: "Brand Board" };
export default async function BrandBoard({ searchParams }: {searchParams: Promise<{ q?: string; city?: string; business_type?: string; page?: string }>}) {
  const params = await searchParams;
  const filters = { q: String(params.q || "").slice(0,160), city: String(params.city || "").slice(0,100), business_type: String(params.business_type || "").slice(0,100) };
  const page = pageNumber(params.page);
  const vendors = await getVendors(filters,page);
  return <div className="shell page"><div className="pageHead"><h1>Brand Board</h1><p>Find independent businesses by name, trade or city.</p></div>
    <form action="/brand-board" className="searchPanel" role="search"><label className="searchTerm">Find a business<input name="q" defaultValue={filters.q} maxLength={160} placeholder="Business name or locality"/></label><label>Category<input name="business_type" maxLength={100} defaultValue={filters.business_type} placeholder="e.g. Clothing"/></label><label>City<input name="city" maxLength={100} defaultValue={filters.city} placeholder="Any city"/></label><button>Find stores</button></form>
    <div className="grid">{vendors.slice(0,PAGE_SIZE).map(vendor => <article className="card shopCard" key={vendor.id}><div className="avatar">{mediaUrl(vendor.logo_url) ? <img src={mediaUrl(vendor.logo_url)} alt="" loading="lazy" referrerPolicy="no-referrer"/> : vendor.business_name[0]}</div>
      <span className="kicker">{vendor.business_type}</span><h2><Link href={"/stores/" + vendor.slug}><Name>{vendor.business_name}</Name></Link></h2>
      {vendor.description && <p>{vendor.description}</p>}<small>{[vendor.locality,vendor.city].filter(Boolean).join(", ")}</small>
      <Link className="shopLink" href={"/stores/" + vendor.slug}>Visit storefront →</Link></article>)}</div>
    {!vendors.length && <div className="empty"><h2>No stores on this page</h2><p>Try another name or city, or open your own storefront.</p><Link href="/vendor/register">Start a store →</Link></div>}
    <Pager path="/brand-board" filters={filters} page={page} more={vendors.length > PAGE_SIZE}/></div>;
}
