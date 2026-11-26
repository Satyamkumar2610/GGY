/**
 * The site's motion language. Every movement takes its ease, duration and
 * stagger from here, so the whole site moves as if one hand made it.
 *
 * Eases (registered in lib/gsap.ts):
 *   enter   things arriving: a long, soft deceleration ("land")
 *   exit    things leaving: a short acceleration away
 *   move    things travelling across the screen: symmetric ("swing")
 *   settle  a small physical overshoot, for things that land (stamps, pins)
 *   follow  a pointer-following spring (quickTo)
 *
 * Durations: fast for feedback, base for small arrivals, slow for headlines
 * and camera moves, cinema for the signature moves (hero, route draws).
 *
 * Scrub: `locked` for anything that must stay with the scroll (pins, maps,
 * acts); Lenis already smooths the wheel, so adding lag on top makes them
 * wade. `drift` for decorative parallax only.
 */
export const EASE = {
  enter: "land",
  exit: "power2.in",
  move: "swing",
  settle: "back.out(1.4)",
  follow: "power3",
  none: "none",
} as const;

export const DUR = {
  fast: 0.25,
  base: 0.6,
  slow: 1.1,
  cinema: 1.8,
} as const;

export const STAGGER = 0.08;

export const SCRUB = {
  locked: true,
  drift: 0.3,
} as const;

/** CSS mirrors of the same tokens live in app/site.css (--m-*). */
