"use client";

import { useRef } from "react";
import FlowingMenu from "@/components/FlowingMenu";
import "@/components/FlowingMenu.css";
import { Head } from "@/components/journal/head";
import { photos } from "@/content/ggy";
import { CHAPTERS } from "@/lib/chapters";
import { gsap, MOTION_QUERIES, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { optimized } from "@/lib/image-url";

const ITEMS = CHAPTERS.slice(1).map((c) => ({
  text: c.label,
  link: c.href,
  meta: `Act ${c.n}`,
  marquee: c.title,
  image: optimized(photos[c.photo].src, 640, 75),
}));

/**
 * The rest of the Yatra, one page per chapter, as a flowing menu (React
 * Bits): each chapter is a row; under the pointer a cream band runs through
 * it carrying the act's title and its doorway photograph. Pressing a row
 * opens that chapter through the page curtain.
 */
export function ChapterIndex() {
  const root = useRef<HTMLElement>(null);

  // The rows rise out of their masks, one after another, as the list arrives.
  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_QUERIES.any, () => {
        gsap.from(".flowing-menu__label-text", {
          yPercent: 115,
          duration: 1,
          ease: "land",
          stagger: 0.08,
          scrollTrigger: { trigger: ".flowing-menu", start: "top 80%", once: true },
        });
        gsap.from(".flowing-menu__divider", {
          scaleX: 0,
          duration: 1.2,
          ease: EASE.enter,
          stagger: 0.08,
          scrollTrigger: { trigger: ".flowing-menu", start: "top 80%", once: true },
        });
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} id="chapters" className="j-sec j-deep on-dark x-chapters" data-nav="light" data-arch aria-labelledby="chapters-title">
      <div className="j-wrap">
        <Head id="chapters-title" title="The Yatra," em="in five chapters">
          <p>The route, the days, the record, the voices and the way in. Each chapter is its own page; open one, and read on from there.</p>
        </Head>
      </div>
      <div className="x-chapters__menu">
        <FlowingMenu
          items={ITEMS}
          ariaLabel="Chapters"
          align="left"
          showArrow
          intro={false}
          speed={70}
          bandInset={6}
          bandRadius={18}
          imageShape="rounded"
          textColor="#ffeed3"
          bgColor="transparent"
          marqueeBgColor="#ffeed3"
          marqueeTextColor="#cd1f36"
          borderColor="rgb(255 238 211 / 0.24)"
        />
      </div>
    </section>
  );
}
