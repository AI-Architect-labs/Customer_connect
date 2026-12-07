export type Product = {
  id: number;
  vendor_id: number;
  name: string;
  category: string | null;
  description: string | null;
  original_price: string | null;
  market_price: string | null;
  selling_price: string;
  offer_price: string | null;
  image_url: string | null;
  stock_status: string;
  vendor_name?: string;
  vendor_slug?: string;
  vendor_city?: string | null;
  vendor_locality?: string | null;
};

export type Vendor = {
  id: number;
  business_name: string;
  business_type: string;
  slug: string;
  description: string | null;
  city: string | null;
  locality: string | null;
  hero_video_url: string | null;
  logo_url: string | null;
};


export type Order = {
  id: number;
  vendor_id: number;
  product_id: number;
  customer_name: string;
  customer_phone: string;
  quantity: number;
  unit_price: string;
  total_price: string;
  status: string;
  delivery_address: string | null;
  customer_note: string | null;
  created_at: string;
};
export type VendorProfile = Vendor & { whatsapp_number: string; contact_phone: string | null };
