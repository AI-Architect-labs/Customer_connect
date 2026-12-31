import { currentShop, mainOrigin } from "@/lib/shop";
export default async function NotFound() {
  const home = await currentShop() ? mainOrigin() : "/";
  return <div className="shell page"><div className="empty"><h1>Page unavailable</h1><p>This store or product may have moved or closed.</p><a href={home}>Return to the marketplace →</a></div></div>;
}
