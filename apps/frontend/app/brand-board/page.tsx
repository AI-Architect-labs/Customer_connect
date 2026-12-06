import Link from "next/link";
import { getVendors } from "@/lib/api";

export default async function BrandBoard() {
  const vendors = await getVendors();
  return (
    <div className="container pageTop">
      <p className="eyebrow">BRAND BOARD</p>
      <h1>Meet the people building local businesses.</h1>
      <p className="lede">Every active vendor gets a place here so customers can discover the business behind the product.</p>
      <div className="grid">
        {vendors.map((vendor) => (
          <article className="card" key={vendor.id}>
            <div className="avatar">{vendor.business_name.slice(0, 1).toUpperCase()}</div>
            <p className="muted">{vendor.business_type}</p>
            <h2>{vendor.business_name}</h2>
            <p>{vendor.description || "Independent business on Customer Connect."}</p>
            <p className="muted">{[vendor.locality, vendor.city].filter(Boolean).join(", ") || "Location not added"}</p>
            <Link className="button" href={`/stores/${vendor.slug}`}>Visit store</Link>
          </article>
        ))}
      </div>
    </div>
  );
}
