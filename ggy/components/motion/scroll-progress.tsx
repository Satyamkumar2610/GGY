"use client";

import { useRef } from "react";
import { gsap, ScrollTrigger, useGSAP } from "@/lib/gsap";

/** A hairline across the top of the window that fills as the page is read. */
export function ScrollProgress() {
  const bar = useRef<HTMLDivElement>(null);
  useGSAP(() => {
    if (!bar.current) return;
    const set = gsap.quickSetter(bar.current, "scaleX");
    const st = ScrollTrigger.create({ start: 0, end: "max", onUpdate: (self) => set(self.progress) });
    set(0);
    return () => st.kill();
  });
  return <div ref={bar} aria-hidden="true" className="scroll-progress" data-scroll-progress />;
}
