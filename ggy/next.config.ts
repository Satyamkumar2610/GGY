import type { NextConfig } from "next";
import { OLD_PAGES } from "./lib/chapters";

const nextConfig: NextConfig = {
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  images: {
    // Next 16 requires an explicit quality allow-list. 75 is the default;
    // 80 for small brochure photographs, 82 for the large editorial ones.
    qualities: [75, 80, 82],
    formats: ["image/avif", "image/webp"],
  },
  // The chapter pages of the multi-page build now open at their act on the one page.
  async redirects() {
    return Object.entries(OLD_PAGES).map(([source, id]) => ({ source, destination: `/#${id}`, permanent: false }));
  },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "X-Frame-Options", value: "SAMEORIGIN" },
          { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
        ],
      },
    ];
  },
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
