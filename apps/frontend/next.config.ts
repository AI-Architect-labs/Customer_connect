import type { NextConfig } from "next";

const origin = process.env.API_INTERNAL_ORIGIN || "http://127.0.0.1:8000";
const config: NextConfig = {
  reactStrictMode: true,
  output: process.env.NEXT_STANDALONE === "1" ? "standalone" : undefined,
  poweredByHeader: false,
  async rewrites() {
    return ["/api/:path*", "/media/:path*"].map(source => ({
      source,
      destination: origin + source,
    }));
  },
};
export default config;
