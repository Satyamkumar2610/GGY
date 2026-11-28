"use client";

import { useRef } from "react";
import { gsap, MOTION_QUERIES, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";

type Word = { word: string; line: string };

/**
 * The four words from the brochure cover, inked in one after another.
 *
 * Each word waits as a cream outline. When the row comes into view the ink
 * runs through the words from left to right, a wipe per word, and as each
 * fills, the line the brochure gives for it rises beneath. One movement,
 * played once (clip-path is kept to one-shot moves in this site's motion).
 * Without motion the words are already inked and the lines already there.
 */
export function BandWords({ words, label }: { words: Word[]; label: string }) {
  const root = useRef<HTMLParagraphElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_QUERIES.any, () => {
        const fills = gsap.utils.toArray<HTMLElement>("[data-word-fill]");
        const lines = gsap.utils.toArray<HTMLElement>("[data-word-line]");
        const tl = gsap.timeline({ scrollTrigger: { trigger: root.current, start: "top 82%", once: true } });
        fills.forEach((f, i) => {
          tl.fromTo(f, { clipPath: "inset(-20% 100% -30% 0%)" }, { clipPath: "inset(-20% 0% -30% 0%)", duration: 0.9, ease: EASE.move }, i * 0.32).fromTo(
            lines[i],
            { autoAlpha: 0, y: 14 },
            { autoAlpha: 1, y: 0, duration: 0.7, ease: EASE.enter },
            i * 0.32 + 0.45,
          );
        });
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <p ref={root} className="j-wrap j-words" aria-label={label}>
      {words.map((w) => (
        <span key={w.word} className="j-word" aria-hidden="true">
          <span className="j-word__ghost">{w.word}</span>
          <span className="j-word__fill" data-word-fill>
            {w.word}
          </span>
          <small className="j-word__line" data-word-line>
            {w.line}
          </small>
        </span>
      ))}
    </p>
  );
}
