/** Orders remembered on this device, so guests can find their tracking links again. */
export type SavedOrder = { token: string; reference: string; product: string; saved_at: string };

const KEY = "cc_orders";
const LIMIT = 30;
const TOKEN = /[A-Za-z0-9_-]{43}$/;

/** Accepts a full tracking link or a bare token. */
export function readToken(value: string): string | null {
  return value.trim().match(TOKEN)?.[0] ?? null;
}

/** The token sits after "#", so browsers never send it to the server or to other sites. */
export function trackingPath(token: string) {
  return "/track#" + token;
}

export function savedOrders(): SavedOrder[] {
  try {
    const rows = JSON.parse(localStorage.getItem(KEY) || "[]");
    return Array.isArray(rows) ? rows.filter(row => typeof row?.token === "string" && readToken(row.token)) : [];
  } catch {
    return [];
  }
}

function write(rows: SavedOrder[]) {
  try {
    localStorage.setItem(KEY, JSON.stringify(rows.slice(0, LIMIT)));
    return true;
  } catch {
    return false; // Private browsing or full storage. The customer still has the link.
  }
}

export function saveOrder(order: Omit<SavedOrder, "saved_at">) {
  const others = savedOrders().filter(row => row.reference !== order.reference);
  return write([{ ...order, saved_at: new Date().toISOString() }, ...others]);
}

export function forgetOrder(token: string) {
  write(savedOrders().filter(row => row.token !== token));
}
