"use client";

import { useLayoutEffect, useRef, type ReactNode } from "react";
import { CinemaMotion } from "@/components/motion/cinema-motion";
import { KitMotion } from "@/components/motion/kit-motion";
import { ScrollProgress } from "@/components/motion/scroll-progress";
import { ScrollRefresh } from "@/components/motion/scroll-refresh";
import { ARRIVE } from "@/lib/page-events";

/**
 * One page of the site. It holds the page's sections and the shared
 * scroll motion, scoped to this page alone: Next keeps up to three visited
 * pages in the document (hidden, under React's Activity), so nothing here
 * may reach into another page's sections. When the page is hidden its
 * motion is reverted; when it is shown again, it is set up afresh.
 */
export function PageShell({ children }: { children: ReactNode }) {
  const root = useRef<HTMLDivElement>(null);

  // Children's effects (the motion below) have run by now, so the page is
  // complete when the transition is told it has arrived.
  useLayoutEffect(() => {
    window.dispatchEvent(new CustomEvent(ARRIVE, { detail: { path: window.location.pathname } }));
  }, []);

  return (
    <div ref={root} className="lp-page" data-page>
      <ScrollProgress />
      {children}
      <KitMotion scope={root} />
      <CinemaMotion scope={root} />
      <ScrollRefresh />
    </div>
  );
}
