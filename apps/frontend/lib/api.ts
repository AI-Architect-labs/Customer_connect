import { cache } from "react";
import type { Product, Vendor } from "./types";

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const base = typeof window === "undefined" ? (process.env.API_INTERNAL_ORIGIN || "http://127.0.0.1:8000") : "";
  const headers = new Headers(init.headers);
  if (init.method && init.method !== "GET") headers.set("X-Requested-With", "CustomerConnect");
  if (typeof init.body === "string") headers.set("Content-Type", "application/json");
  let response: Response;
  try {
    response = await fetch(base + "/api/v1" + path, { ...init, headers, cache: "no-store", credentials: "same-origin", signal: init.signal ?? AbortSignal.timeout(20000) });
  } catch {
    throw new ApiError(0, "Connection interrupted. Check your connection and try again.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const details = body?.detail;
    let message = typeof details === "string" ? details : "The request could not be completed. Please try again.";
    if (Array.isArray(details)) {
      message = details.map((item: {loc?: string[]; msg?: string}) =>
        [item.loc?.slice(1).join(" ").replaceAll("_", " "), item.msg].filter(Boolean).join(" — ")
      ).join(". ");
    }
    throw new ApiError(response.status, message);
  }
  return response.status === 204 ? undefined as T : response.json();
}

export type Filters = Record<string, string>;
export const PAGE_SIZE = 12;
export function pageNumber(value?: string) {
  const n = Number(value);
  return Number.isSafeInteger(n) && n > 0 && n <= 100000 ? n : 1;
}
export function listParams(filters: Filters, page: number) {
  const params = new URLSearchParams(Object.entries(filters).filter(([,value]) => value !== ""));
  params.set("limit", String(PAGE_SIZE + 1));
  params.set("offset", String((page - 1) * PAGE_SIZE));
  return params;
}
export function getProducts(filters: Filters, page: number) {
  return api<Product[]>("/products?" + listParams(filters, page));
}
export function getVendors(filters: Filters, page: number) {
  return api<Vendor[]>("/vendors/brand-board?" + listParams(filters, page));
}
// Cached per request, so a page and its metadata share one lookup.
export const getVendor = cache((slug: string) => api<Vendor>("/vendors/" + encodeURIComponent(slug)));
/** Optional page furniture: discovery still works if this fails. */
export const getCategories = () => api<{ category: string; count: number }[]>("/products/categories").catch(() => []);
export function getVendorProducts(slug: string, page: number, q = "") {
  return api<Product[]>("/vendors/" + encodeURIComponent(slug) + "/products?" + listParams({q}, page));
}
export const getProduct = cache((id: number) => api<Product>("/products/" + id));
export const errorText = (error: unknown) => error instanceof Error ? error.message : "Something went wrong. Try again.";
