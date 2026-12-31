export type Product = {
  id: number;
  vendor_id: number;
  kind: "product" | "service";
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
  kind: "product" | "service";
  product_name: string | null;
  customer_name: string;
  customer_phone: string;
  quantity: number;
  unit_price: string;
  total_price: string;
  status: string;
  status_label: string;
  next_statuses: { status: string; label: string }[];
  updates: OrderUpdate[];
  has_tracking_link: boolean;
  customer_whatsapp_url: string | null;
  preferred_date: string | null;
  delivery_address: string | null;
  customer_note: string | null;
  created_at: string;
};
export type VendorProfile = Vendor & { shop_url: string | null; whatsapp_number: string; contact_phone: string | null };

export type OrderUpdate = { status: string; label: string; actor: string; note: string | null; created_at: string };
export type Tracking = {
  reference: string;
  kind: "product" | "service";
  product_name: string | null;
  vendor_name: string;
  vendor_slug: string | null;
  quantity: number;
  unit_price: string;
  total_price: string;
  preferred_date: string | null;
  status: string;
  status_label: string;
  finished: boolean;
  created_at: string;
  timeline: { status: string; label: string; state: "done" | "skipped" | "current" | "upcoming"; reached_at: string | null }[];
  updates: OrderUpdate[];
  can_cancel: boolean;
  feedback_sent: boolean;
  whatsapp_url: string | null;
};
export type SharedFeedback = {
  id: number;
  order_id: number;
  rating: number;
  ease: number | null;
  problem: string | null;
  suggestion: string | null;
  comment: string | null;
  created_at: string;
};
export type VendorSummary = { waiting: number; open_orders: number; open_enquiries: number; feedback_count: number; average_rating: number | null };
