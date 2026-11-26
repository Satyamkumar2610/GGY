"use client";

import { gsap, MOTION_QUERIES, useGSAP } from "@/lib/gsap";
import { DUR, EASE } from "@/lib/motion/tokens";

/**
 * The pass is dealt onto the page: it slides up, turns and settles with a
 * small overshoot. Visited pages stay in the document (hidden), so the pass
 * is looked for on the page that is on screen only.
 */
export function TicketMotion() {
  useGSAP(() => {
    const ticket = [...document.querySelectorAll<HTMLElement>("[data-ticket]")].find((t) => t.getClientRects().length > 0);
    const mm = gsap.matchMedia();
    mm.add(MOTION_QUERIES.any, () => {
      if (ticket) {
        gsap.from(ticket, { y: 140, rotation: -5, autoAlpha: 0, duration: DUR.slow, ease: EASE.settle, scrollTrigger: { trigger: ticket, start: "top 90%", toggleActions: "play none none none" } });
      }
    });
    return () => mm.revert();
  });
  return null;
}
