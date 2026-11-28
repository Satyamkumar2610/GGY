import type { MetadataRoute } from "next";
import { SITE_URL } from "@/lib/site";

/** The site is one page; the old chapter pages redirect to their acts. */
export default function sitemap(): MetadataRoute.Sitemap {
  return [{ url: SITE_URL, changeFrequency: "monthly", priority: 1 }];
}
