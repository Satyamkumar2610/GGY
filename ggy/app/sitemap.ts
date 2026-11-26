import type { MetadataRoute } from "next";
import { CHAPTERS } from "@/lib/chapters";
import { SITE_URL } from "@/lib/site";

export default function sitemap(): MetadataRoute.Sitemap {
  return CHAPTERS.map((c) => ({
    url: c.href === "/" ? SITE_URL : `${SITE_URL}${c.href}`,
    changeFrequency: "monthly",
    priority: c.href === "/" ? 1 : 0.8,
  }));
}
