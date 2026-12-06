import { notFound } from "next/navigation";
import OrderButton from "./OrderButton";
import { getVendor, getVendorProducts } from "@/lib/api";

export default async function Storefront({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params;
  const [vendor, products] = await Promise.all([getVendor(slug), getVendorProducts(slug)]);
  if (!vendor) notFound();

  return (
    <div className="container pageTop">
      <section className="storeHero">
        <div className="avatar large">{vendor.business_name.slice(0, 1).toUpperCase()}</div>
        <div>
          <p className="eyebrow">{vendor.business_type}</p>
          <h1>{vendor.business_name}</h1>
          <p>{vendor.description || "Welcome to our Customer Connect store."}</p>
          <p className="muted">{[vendor.locality, vendor.city].filter(Boolean).join(", ")}</p>
        </div>
      </section>

      {vendor.hero_video_url && (
        <section className="demoBanner"><strong>Product story / demonstration</strong><a href={vendor.hero_video_url} target="_blank">Watch vendor video ↗</a></section>
      )}

      <div className="grid">
        {products.map((product) => (
          <article className="card" key={product.id}>
            <div className="productImage" style={product.image_url ? { backgroundImage: `url(${product.image_url})` } : undefined} />
            <h3>{product.name}</h3>
            <p>{product.description}</p>
            <div className="priceRow"><strong>₹{product.offer_price || product.selling_price}</strong>{product.offer_price && <span className="strike">₹{product.selling_price}</span>}</div>
            <OrderButton productId={product.id} productName={product.name} />
          </article>
        ))}
      </div>
    </div>
  );
}
