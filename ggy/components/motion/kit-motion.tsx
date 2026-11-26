"use client";

import type { RefObject } from "react";
import { useMotionKit } from "@/lib/motion/kit";

/** The motion kit (lib/motion/kit.ts), wired to one page. */
export function KitMotion({ scope }: { scope: RefObject<HTMLElement | null> }) {
  useMotionKit(scope);
  return null;
}
