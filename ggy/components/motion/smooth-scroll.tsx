"use client";

import Lenis from "lenis";
import { useEffect } from "react";
import { gsap, ScrollTrigger } from "@/lib/gsap";
import { glide } from "@/lib/scroll";

/**
 * Smooth, inertial scrolling (Lenis), stepped by GSAP's ticker so every
 * ScrollTrigger scrub reads the same scroll position in the same frame as
 * Lenis writes it: one clock, so nothing shudders against anything else.
 *
 * The wheel glides (a slightly longer lerp than Lenis's default); touch
 * keeps the platform's own momentum, which no script improves on. Off
 * when the visitor prefers reduced motion. The instance is shared on
 * window.__lenis (see lib/scroll.ts), and the page transition stops and
 * restarts it while a page changes.
 */
export function SmoothScroll() {
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const lenis = new Lenis({
      lerp: 0.085,
      wheelMultiplier: 0.95,
      smoothWheel: true,
      syncTouch: false,
      autoRaf: false,
      easing: glide,
      // Links to a place on the page are handled by the page transition
      // (components/site/page-transition.tsx), which also covers links
      // to a place on another page.
    });
    lenis.on("scroll", ScrollTrigger.update);
    (window as unknown as { __lenis?: Lenis }).__lenis = lenis;
    const tick = (time: number) => lenis.raf(time * 1000);
    gsap.ticker.add(tick);
    gsap.ticker.lagSmoothing(0);
    return () => {
      gsap.ticker.remove(tick);
      lenis.destroy();
      delete (window as unknown as { __lenis?: Lenis }).__lenis;
    };
  }, []);
  return null;
}
