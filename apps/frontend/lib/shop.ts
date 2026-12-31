import { headers } from "next/headers";
import { getVendor } from "./api";

export const SHOP_HEADER = "x-shop";

/** Set when each shop also opens at its own address, such as ravi.example.com. Read at run time. */
const domain = () => (process.env.SHOP_DOMAIN ?? "").trim().toLowerCase();
const scheme = () => /(^|\.)localhost(:\d+)?$/.test(domain()) ? "http://" : "https://";
/** Address of the marketplace. Shop addresses link and redirect here. */
export const mainOrigin = () => scheme() + domain();

/** Which site a request is for: the marketplace (null), one shop (its slug), or no shop (""). */
export function shopFromHost(host: string | null): string | null {
  const name = (host ?? "").toLowerCase();
  if (!domain() || !name.endsWith("." + domain())) return null;
  const label = name.slice(0, -domain().length - 1);
  return label !== "www" && /^[a-z0-9-]{1,63}$/.test(label) ? label : "";
}

/** The shop whose own address this page is served on, or null on the marketplace. */
export async function currentShop() {
  const slug = (await headers()).get(SHOP_HEADER);
  if (!slug) return null;
  const vendor = await getVendor(slug).catch(() => null);
  return { slug, name: vendor?.business_name ?? "Shop" };
}
