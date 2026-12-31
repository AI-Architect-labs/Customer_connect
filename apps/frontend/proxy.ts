import { NextResponse, type NextRequest } from "next/server";
import { mainOrigin, SHOP_HEADER, shopFromHost } from "@/lib/shop";

/** Serves a shop's own address from the same pages as /stores/{slug}. Everything else belongs to the marketplace. */
export function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  const shop = shopFromHost(request.headers.get("host"));
  const headers = new Headers(request.headers);
  headers.delete(SHOP_HEADER);
  if (shop === null) return NextResponse.next({ request: { headers } });
  headers.set(SHOP_HEADER, shop);
  // The home page shows the shop itself. A rewrite here would depend on the server's own host name.
  if (shop && (pathname === "/" || pathname === "/track" || pathname.startsWith("/products/"))) return NextResponse.next({ request: { headers } });
  if (shop && pathname === "/stores/" + shop) return NextResponse.redirect(mainOrigin().replace("://", "://" + shop + ".") + "/" + search);
  return NextResponse.redirect(mainOrigin() + pathname + search);
}

// The API, photos and build files are the same on every address.
export const config = { matcher: ["/((?!api/|media/|_next/|favicon.ico|robots.txt).*)"] };
