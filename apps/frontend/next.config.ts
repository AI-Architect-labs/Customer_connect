import type { NextConfig } from "next";

const origin = process.env.API_INTERNAL_ORIGIN || "http://127.0.0.1:8000";
const development = process.env.NODE_ENV === "development";
// Vendors may link images and videos from any HTTPS host. Everything else is same-origin.
// Next.js bootstraps pages with inline scripts, so scripts keep 'unsafe-inline'.
const policy = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${development ? " 'unsafe-eval'" : ""}`,
  "style-src 'self' 'unsafe-inline'",
  `img-src 'self' data: https:${development ? " http:" : ""}`,
  "media-src 'self' https:",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

const config: NextConfig = {
  reactStrictMode: true,
  output: process.env.NEXT_STANDALONE === "1" ? "standalone" : undefined,
  poweredByHeader: false,
  async headers() {
    return [{
      source: "/:path*",
      headers: [
        { key: "Content-Security-Policy", value: policy },
        { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        { key: "X-Content-Type-Options", value: "nosniff" },
        // Keep an invited trial out of search results.
        ...(process.env.TRIAL_SITE === "1" ? [{ key: "X-Robots-Tag", value: "noindex, nofollow" }] : []),
        { key: "Strict-Transport-Security", value: "max-age=31536000" },
        { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
      ],
    }];
  },
  async rewrites() {
    return ["/api/:path*", "/media/:path*"].map(source => ({
      source,
      destination: origin + source,
    }));
  },
};
export default config;
