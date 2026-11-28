"use client";

import type { RefObject } from "react";
import { gsap, MOTION_QUERIES, ScrollTrigger, SplitText, useGSAP } from "@/lib/gsap";
import { ENTER, SETTLE } from "@/lib/page-events";
import { DUR, EASE, SCRUB, STAGGER } from "@/lib/motion/tokens";

/**
 * The site's motion kit: one registry of named movements, one scanner.
 *
 * Markup asks for a movement with `data-m="<variant>"` (or the <Reveal>
 * component, which only writes that attribute). Options ride along as
 * attributes:
 *   data-m-at="85%"     where in the window the movement starts (default 88%)
 *   data-m-scrub="0.6"  tie it to the scroll instead of playing it once
 *   data-m-delay="0.2"  seconds to wait once triggered
 *   data-m-intro        it is on screen when the page arrives: hold it until
 *                       the page change has settled, then play it on time
 *   data-m-loop         it plays by itself (a belt, a deck on a timer): it
 *                       is paused whenever it is off screen
 *
 * Older attributes (data-settle, data-split, data-rise, data-pop, …) map to
 * the same variants, so markup can move across gradually.
 *
 * House rules, enforced here so no section has to remember them:
 *   - transforms and opacity only; clip-path only in one-shot movements
 *   - nothing runs when the reader prefers reduced motion: the markup is
 *     already the finished state
 *   - [data-arch] and [data-act] elements, and anything inside [data-m-own],
 *     animate themselves (cinema-motion.tsx, act.tsx) and are left alone
 */

export type Variant =
  | "lines" // a headline rises line by line out of a mask
  | "split" // a headline's children rise one after another
  | "rise" // an element lifts into place
  | "stamp" // lands like an ink stamp, with a small overshoot
  | "rule" // a hairline draws from its left edge
  | "ink" // a statement inks in word by word with the scroll
  | "words" // a row of words rises into place with the scroll
  | "draw" // SVG linework (pathLength=1) draws itself with the scroll
  | "deal" // a stack of prints is dealt out onto the table
  | "mask" // a photograph's frame opens upward while the image settles
  | "count" // a figure counts up to its printed value, and again on hover
  | "parallax" // a photograph drifts inside its frame (large screens)
  | "window"; // a framed photograph grows from a window to full bleed

type Opts = {
  at: string;
  scrub: number | false;
  delay: number;
  wide: boolean;
  /** Registers a one-shot animation; held paused if it is an intro. */
  hold: <A extends gsap.core.Animation>(el: HTMLElement, a: A) => A;
};
type Make = (els: HTMLElement[], o: (el: HTMLElement) => Opts) => void | (() => void);

/** Older attributes and the variant each one now means. */
const ALIAS: Record<string, Variant> = {
  // Section titles take a quiet rise; the masked line reveal (lines) is
  // kept for page titles, so it still means something.
  "data-settle": "rise",
  "data-split": "split",
  "data-rise": "rise",
  "data-row": "rise",
  "data-tile": "rise",
  "data-pop": "stamp",
  "data-rule": "rule",
  "data-ink": "ink",
  "data-words": "words",
  "data-lp-draw": "draw",
  "data-lp-parallax": "parallax",
  "data-window": "window",
};
const SELECTOR = ["[data-m]", ...Object.keys(ALIAS).map((a) => `[${a}]`)].join(",");

function variantOf(el: HTMLElement): Variant | undefined {
  if (el.dataset.m) return el.dataset.m as Variant;
  for (const a of Object.keys(ALIAS)) if (el.hasAttribute(a)) return ALIAS[a];
}

/** A once-only trigger, or a scrubbed one when asked. */
const trig = (el: Element, o: Opts, end = "top 45%"): ScrollTrigger.Vars =>
  o.scrub === false ? { trigger: el, start: `top ${o.at}`, once: true } : { trigger: el, start: `top ${o.at}`, end, scrub: o.scrub };

export const VARIANTS: Record<Variant, Make> = {
  lines: (els, opt) =>
    els.forEach((el) => {
      const o = opt(el);
      SplitText.create(el, {
        type: "lines",
        mask: "lines",
        autoSplit: true,
        onSplit: (s) => o.hold(el, gsap.from(s.lines, { yPercent: 105, duration: DUR.slow, ease: EASE.enter, stagger: STAGGER, delay: o.delay, scrollTrigger: trig(el, o) })),
      });
    }),

  split: (els, opt) =>
    els.forEach((el) => {
      const o = opt(el);
      o.hold(el, gsap.from(el.children, { yPercent: 70, autoAlpha: 0, rotate: 1.5, duration: DUR.slow, ease: EASE.enter, stagger: STAGGER, delay: o.delay, scrollTrigger: trig(el, o) }));
    }),

  rise: (els, opt) =>
    els.forEach((el, i) => {
      const o = opt(el);
      // Tiles in one row arrive one after another.
      const step = el.hasAttribute("data-tile") ? i * STAGGER * 1.5 : 0;
      o.hold(el, gsap.from(el, { y: el.hasAttribute("data-tile") ? 60 : 24, autoAlpha: 0, duration: DUR.slow, ease: EASE.enter, delay: o.delay + step, scrollTrigger: trig(el, o) }));
    }),

  stamp: (els, opt) =>
    els.forEach((el, i) => {
      const o = opt(el);
      o.hold(el, gsap.from(el, { scale: 1.5, rotation: -8, autoAlpha: 0, duration: DUR.base, ease: EASE.settle, delay: o.delay + (i % 6) * STAGGER, scrollTrigger: trig(el, o) }));
    }),

  rule: (els) => {
    gsap.set(els, { scaleX: 0, transformOrigin: "left center" });
    ScrollTrigger.batch(els, {
      start: "top 92%",
      once: true,
      onEnter: (batch) => gsap.to(batch, { scaleX: 1, duration: DUR.slow, ease: EASE.enter, stagger: STAGGER, overwrite: true }),
    });
  },

  ink: (els) =>
    els.forEach((el) => {
      SplitText.create(el, {
        type: "words",
        autoSplit: true,
        onSplit: (s) =>
          gsap.fromTo(s.words, { opacity: 0.22 }, { opacity: 1, ease: EASE.none, stagger: 0.1, scrollTrigger: { trigger: el, start: "top 78%", end: "bottom 55%", scrub: SCRUB.drift } }),
      });
    }),

  words: (els) =>
    els.forEach((el) => {
      gsap.fromTo(
        el.querySelectorAll(":scope > span"),
        { yPercent: 45, opacity: 0.2 },
        { yPercent: 0, opacity: 1, ease: EASE.none, stagger: 0.1, force3D: true, scrollTrigger: { trigger: el, start: "top 100%", end: "top 78%", scrub: SCRUB.drift } },
      );
    }),

  // Paths of one drawing are drawn together, in a loose random order.
  draw: (els) => {
    const groups = new Map<Element, HTMLElement[]>();
    els.forEach((p) => {
      const svg = (p as unknown as SVGElement).ownerSVGElement ?? p;
      groups.set(svg, [...(groups.get(svg) ?? []), p]);
    });
    groups.forEach((paths, svg) => {
      gsap.set(paths, { strokeDasharray: 1, strokeDashoffset: 1 });
      gsap.to(paths, {
        strokeDashoffset: 0,
        ease: "none",
        stagger: { each: 0.02, from: "random" },
        scrollTrigger: { trigger: svg.closest("section") ?? svg, start: "top 80%", end: "top 10%", scrub: SCRUB.drift },
      });
    });
  },

  // xPercent / yPercent / rotation: they compose with any pointer x / y a
  // print is given elsewhere, so a dealt print can still lean.
  deal: (els, opt) =>
    els.forEach((el) => {
      const o = opt(el);
      o.hold(
        el,
        gsap.from(el.children, {
          yPercent: 45,
          xPercent: (i: number) => (i % 2 ? -22 : 22),
          rotation: (i: number) => (i % 2 ? -9 : 7),
          autoAlpha: 0,
          duration: DUR.slow,
          ease: EASE.settle,
          stagger: STAGGER,
          delay: o.delay,
          scrollTrigger: trig(el, o),
        }),
      );
    }),

  // One-shot only: clip-path is painted on the main thread, so it is never scrubbed.
  mask: (els, opt) =>
    els.forEach((el) => {
      const o = opt(el);
      const tl = o.hold(el, gsap.timeline({ delay: o.delay, scrollTrigger: trig(el, { ...o, scrub: false }, "") }));
      tl.fromTo(el, { clipPath: "inset(100% 0% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: DUR.slow, ease: EASE.move, clearProps: "clipPath" });
      const img = el.querySelector("img");
      if (img) tl.fromTo(img, { scale: 1.2 }, { scale: 1, duration: DUR.cinema, ease: EASE.enter }, 0.1);
    }),

  // The printed figure ("1000+") is the target, so a figure is never left half-counted.
  count: (els, opt) => {
    const offs: (() => void)[] = [];
    els.forEach((el, i) => {
      const o = opt(el);
      const full = (el.dataset.mFull ??= el.textContent ?? "");
      const to = parseInt(full.replace(/[^\d]/g, ""), 10);
      if (!to) return;
      // Counting up only means something for a real quantity: a "1" or a "3"
      // simply rises into place.
      if (to < 10) {
        o.hold(el, gsap.from(el, { yPercent: 40, autoAlpha: 0, duration: DUR.base, ease: EASE.enter, delay: o.delay + i * STAGGER, scrollTrigger: trig(el, o) }));
        return;
      }
      // Whatever leads the figure ("~10") and follows it ("1000+") is kept.
      const head = full.match(/^[^\d]*/)?.[0] ?? "";
      const tail = full.slice(head.length).replace(/^[\d,]+/, "");
      const n = { v: 0 };
      const show = () => (el.textContent = `${head}${Math.round(n.v)}${tail}`);
      const count = (duration: number, delay = 0) => gsap.fromTo(n, { v: 0 }, { v: to, duration, delay, ease: EASE.enter, onUpdate: show, overwrite: true });
      o.hold(el, gsap.from(el, { yPercent: 40, autoAlpha: 0, duration: DUR.base, ease: EASE.enter, delay: o.delay + i * STAGGER, scrollTrigger: trig(el, o), onStart: () => void count(DUR.cinema) }));
      el.textContent = `${head}0${tail}`;
      // Count again under a mouse pointer.
      const host = el.closest<HTMLElement>("[data-m-count-host]") ?? el.parentElement!;
      const again = (e: PointerEvent) => e.pointerType === "mouse" && count(DUR.base);
      host.addEventListener("pointerenter", again);
      offs.push(() => {
        host.removeEventListener("pointerenter", again);
        el.textContent = full;
      });
    });
    return () => offs.forEach((f) => f());
  },

  parallax: (els, opt) =>
    els.forEach((el) => {
      if (!opt(el).wide) return;
      const media = el.querySelector<HTMLElement>("[data-m-media]") ?? el;
      gsap.fromTo(media, { yPercent: -7 }, { yPercent: 7, ease: EASE.none, scrollTrigger: { trigger: el.parentElement ?? el, start: "top bottom", end: "bottom top", scrub: SCRUB.drift } });
    }),

  // Scale on a clipped frame rather than a scrubbed clip-path: the frame
  // starts as a window inset in the band and grows to fill it.
  window: (els) =>
    els.forEach((el) => {
      const band = el.closest("section") ?? el;
      gsap.fromTo(el, { scale: 0.86, borderRadius: "2rem" }, { scale: 1, borderRadius: "0rem", ease: EASE.none, force3D: true, scrollTrigger: { trigger: band, start: "top 85%", end: "top 5%", scrub: SCRUB.locked } });
      const img = el.querySelector("img");
      if (img) gsap.fromTo(img, { scale: 1.25 }, { scale: 1, ease: EASE.none, scrollTrigger: { trigger: band, start: "top bottom", end: "bottom bottom", scrub: SCRUB.locked } });
    }),
};

/** Run now, or once the new page is rising into place (page-transition.tsx marks the change on <html data-pt>). */
export function onSettled(cb: () => void): () => void {
  if (!("pt" in document.documentElement.dataset)) {
    cb();
    return () => {};
  }
  // The arrival starts part-way through the page rising (ENTER), so the page
  // feels ready sooner; SETTLE is the fallback if ENTER never comes.
  let done = false;
  const run = () => {
    if (done) return;
    done = true;
    off();
    cb();
  };
  const off = () => {
    window.removeEventListener(ENTER, run);
    window.removeEventListener(SETTLE, run);
  };
  window.addEventListener(ENTER, run);
  window.addEventListener(SETTLE, run);
  return off;
}

/** Wires every movement asked for inside `scope`. Reverted with the page. */
export function useMotionKit(scope: RefObject<HTMLElement | null>) {
  useGSAP(
    () => {
      const root = scope.current;
      if (!root) return;
      const mm = gsap.matchMedia();
      mm.add({ motion: MOTION_QUERIES.any, wide: "(min-width: 64rem)" }, (ctx) => {
        const { motion, wide } = ctx.conditions as { motion: boolean; wide: boolean };
        if (!motion) return;
        const intros: gsap.core.Animation[] = [];
        const byVariant = new Map<Variant, HTMLElement[]>();
        root.querySelectorAll<HTMLElement>(SELECTOR).forEach((el) => {
          if (el.matches("[data-arch],[data-act]") || el.closest("[data-m-own]")) return;
          const v = variantOf(el);
          if (v && VARIANTS[v]) byVariant.set(v, [...(byVariant.get(v) ?? []), el]);
        });
        const opt = (el: HTMLElement): Opts => ({
          at: el.dataset.mAt ?? "88%",
          scrub: el.dataset.mScrub ? Number(el.dataset.mScrub) : false,
          delay: Number(el.dataset.mDelay ?? 0),
          wide: !!wide,
          hold: (node, a) => {
            if ("mIntro" in node.dataset) {
              a.scrollTrigger?.kill();
              a.pause(0);
              intros.push(a);
            }
            return a;
          },
        });
        const cleanups: (() => void)[] = [];
        byVariant.forEach((els, v) => {
          const off = VARIANTS[v](els, opt);
          if (off) cleanups.push(off);
        });
        cleanups.push(onSettled(() => intros.forEach((a) => a.play())));
        return () => cleanups.forEach((f) => f());
      });

      // Anything that plays by itself ([data-m-loop]: a belt, a dealing
      // deck, a reel) only plays while it is on screen. CSS holds every
      // animation inside a paused one (app/site.css), timers included.
      const loops = root.querySelectorAll<HTMLElement>("[data-m-loop]");
      if (!loops.length) return;
      const io = new IntersectionObserver((entries) => entries.forEach((e) => e.target.toggleAttribute("data-m-paused", !e.isIntersecting)), { rootMargin: "10% 0px" });
      loops.forEach((l) => io.observe(l));
      return () => {
        io.disconnect();
        loops.forEach((l) => l.removeAttribute("data-m-paused"));
      };
    },
    { scope },
  );
}
