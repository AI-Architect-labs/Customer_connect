import { Product, Vendor } from "./types";

export const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

export async function getProducts(query = ""): Promise<Product[]> {
  const url = new URL(`${API_BASE}/products`);
  if (query) url.searchParams.set("q", query);
  const response = await fetch(url, { cache: "no-store" });
  if (!response.ok) return [];
  return response.json();
}

export async function getVendors(): Promise<Vendor[]> {
  const response = await fetch(`${API_BASE}/vendors/brand-board`, { cache: "no-store" });
  if (!response.ok) return [];
  return response.json();
}

export async function getVendor(slug: string): Promise<Vendor | null> {
  const response = await fetch(`${API_BASE}/vendors/${slug}`, { cache: "no-store" });
  if (!response.ok) return null;
  return response.json();
}

export async function getVendorProducts(slug: string): Promise<Product[]> {
  const response = await fetch(`${API_BASE}/vendors/${slug}/products`, { cache: "no-store" });
  if (!response.ok) return [];
  return response.json();
}
