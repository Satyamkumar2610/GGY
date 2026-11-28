"use client";

type LenisLike = {
  stop: () => void;
  start: () => void;
  resize: () => void;
  scrollTo: (
    t: number | HTMLElement,
    o?: { offset?: number; duration?: number; immediate?: boolean; force?: boolean; easing?: (t: number) => number },
  ) => void;
};

/** The page's Lenis instance, when smooth scrolling is running (components/motion/smooth-scroll.tsx). */
export const lenis = () => (typeof window === "undefined" ? undefined : (window as unknown as { __lenis?: LenisLike }).__lenis);

/** The house curve for scrolls the page makes itself: a quick start, a long, soft arrival. */
export const glide = (t: number) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/** Duration for a programmatic scroll, from how far it travels: short hops are quick. */
function durationFor(distance: number) {
  return Math.min(1.8, Math.max(0.8, 0.6 + Math.abs(distance) / 3000));
}

/** Pause and resume page scrolling (for dialogs and the menu). */
export function lockScroll(on: boolean) {
  const l = lenis();
  if (on) l?.stop();
  else l?.start();
  document.documentElement.style.overflow = on ? "hidden" : "";
}

/** Scroll smoothly to a position, through Lenis when it is running. */
export function scrollToY(y: number) {
  const l = lenis();
  // Forced: a link pressed in the open menu glides even while the menu
  // still holds the page still (it lets go a moment later).
  if (l) l.scrollTo(y, { duration: durationFor(y - window.scrollY), easing: glide, force: true });
  else window.scrollTo({ top: y, behavior: reduced() ? "auto" : "smooth" });
}

/**
 * Scroll an element into view, clear of the bar (Lenis honours the page's
 * scroll-padding-top, set in globals.css), smoothly or at once.
 */
export function scrollToElement(el: HTMLElement, immediate = false) {
  const l = lenis();
  if (l) {
    const distance = el.getBoundingClientRect().top;
    l.scrollTo(el, immediate ? { immediate: true, force: true } : { duration: durationFor(distance), easing: glide, force: true });
  } else {
    el.scrollIntoView({ behavior: immediate || reduced() ? "auto" : "smooth" });
  }
}
