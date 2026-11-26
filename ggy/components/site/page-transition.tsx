"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { flushSync } from "react-dom";
import { CHAPTERS } from "@/lib/chapters";
import { gsap, ScrollTrigger } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { ARRIVE, ENTER, LEAVE, SETTLE } from "@/lib/page-events";
import { lenis, scrollToElement, scrollToY } from "@/lib/scroll";

const reduced = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const clean = (p: string) => p.replace(/\/+$/, "") || "/";
const SITE = new Set(CHAPTERS.map((c) => c.href));
const wait = (ms: number) => new Promise<void>((r) => window.setTimeout(r, ms));

/** The name a doorway print carries across a page change (app/site.css, "Page change"). */
const PRINT = "chapter-print";

type ViewTransitionLike = { finished: Promise<void>; ready?: Promise<void> };
type DocWithVT = Document & { startViewTransition?: (cb: () => Promise<void>) => ViewTransitionLike };

/** Scroll to an element on the current page: smoothly, or at once while the page changes. */
function scrollToHash(hash: string, immediate: boolean) {
  const id = decodeURIComponent(hash.replace(/^#/, ""));
  const el = id ? document.getElementById(id) : null;
  if (!el || !el.getClientRects().length) return false;
  scrollToElement(el, immediate);
  // A target that takes focus (the skip link's <main>) is given it.
  if (el.hasAttribute("tabindex")) el.focus({ preventScroll: true });
  return true;
}

/** Resolve once the page at `path` reports that it is on screen (or after a wait). */
function arrival(path: string, limit: number) {
  return new Promise<void>((resolve) => {
    const done = () => {
      window.removeEventListener(ARRIVE, on);
      window.clearTimeout(t);
      resolve();
    };
    const on = (e: Event) => (e as CustomEvent<{ path: string }>).detail?.path === path && done();
    const t = window.setTimeout(done, limit);
    window.addEventListener(ARRIVE, on);
  });
}

/** The page on screen: visited pages are kept in the document at display: none. */
const shownPage = () => [...document.querySelectorAll<HTMLElement>("[data-page]")].find((p) => p.getClientRects().length > 0) ?? null;

/** Wait (briefly) for the pictures that open a page, so it does not rise in blank. */
function opening(page: HTMLElement | null, limit = 450) {
  const first = page?.querySelector("section");
  const imgs = first ? [...first.querySelectorAll("img")].slice(0, 6) : [];
  return Promise.race([Promise.allSettled(imgs.map((i) => i.decode())), wait(limit)]);
}

/** When, into the new page's rise (app/site.css: page-rise), its arrivals may start. */
const RISE_ENTER_MS = 480;

function named(el: Element | null | undefined, n: string) {
  if (!(el instanceof HTMLElement)) return null;
  el.style.viewTransitionName = n;
  return el;
}

/**
 * Moving between pages: the next page is laid on the one before it.
 *
 * This is the site's own stacked-pages device (cinema-motion.tsx, where a
 * section slides up over the last) carried across a page change, through
 * the browser's View Transitions: the page being left sinks back, shrinks
 * a little and dims onto a deep crimson ground, and the next page rises
 * over it from the foot of the window as a sheet whose leading edge is a
 * shallow dome that settles flat, in about 0.85s; the new page's own
 * arrivals start part-way through the rise (ENTER), not after it.
 *
 * Two things carry across the cut, so the eye has something to follow:
 * the nav's mark slides from the old page's name to the new one, and when
 * the link pressed holds a chapter's doorway photograph (the close of each
 * chapter), that print flies to the place the next act holds it.
 *
 * Links to a place on the same page scroll there. Where View Transitions
 * are not supported, or motion is reduced, the route changes with a short
 * fade; back and forward are the browser's, and the restored page rises in.
 */
export function PageTransition() {
  const router = useRouter();

  // Warm every page, so a change is immediate.
  useEffect(() => {
    const warm = () => CHAPTERS.forEach((c) => router.prefetch(c.href));
    const w = window as unknown as { requestIdleCallback?: (f: () => void) => number; cancelIdleCallback?: (n: number) => void };
    const id = w.requestIdleCallback ? w.requestIdleCallback(warm) : window.setTimeout(warm, 1200);
    return () => (w.cancelIdleCallback ? w.cancelIdleCallback(id) : window.clearTimeout(id));
  }, [router]);

  useEffect(() => {
    let busy = false;
    let queued: { url: URL; source: HTMLAnchorElement } | null = null;

    /** Swap the route and put the new page where it should open. */
    const swap = async (url: URL) => {
      const path = clean(url.pathname);
      // Back to the top first (the page being left is already a picture by
      // now): the next page's scroll motion is set up at its opening state,
      // and nothing ticks while the change is being prepared.
      lenis()?.scrollTo(0, { immediate: true, force: true });
      window.scrollTo(0, 0);
      const landed = arrival(path, 3200);
      router.push(path + url.search + url.hash, { scroll: false });
      await landed;
      lenis()?.resize();
      ScrollTrigger.refresh();
      // Scrubbed timelines catch up on the next tick; settle them now.
      ScrollTrigger.getAll().forEach((st) => st.animation?.progress(st.progress));
      if (url.hash && scrollToHash(url.hash, true)) {
        ScrollTrigger.refresh();
        scrollToHash(url.hash, true);
      }
      return shownPage();
    };

    const go = async (url: URL, source: HTMLAnchorElement): Promise<void> => {
      busy = true;
      document.documentElement.dataset.pt = "";
      // Close the menu first, so it is not carried into the picture of the page being left.
      flushSync(() => window.dispatchEvent(new Event(LEAVE)));
      lenis()?.stop();
      const marked: HTMLElement[] = [];
      const doc = document as DocWithVT;
      try {
        if (!reduced() && doc.startViewTransition) {
          // A doorway print inside the link pressed flies to the act's centre print.
          const from = named(source.querySelector("[data-vt-print]"), PRINT);
          if (from) marked.push(from);
          const vt = doc.startViewTransition(async () => {
            if (from) from.style.viewTransitionName = "";
            const page = await swap(url);
            if (from && !url.hash) {
              const to = named(page?.querySelector("[data-act] .act__zoom.is-main .act__print"), PRINT);
              if (to) marked.push(to);
            }
            await opening(page);
          });
          // The new page's arrivals start as its sheet is about 60% risen,
          // not after it has landed: the page feels ready sooner.
          let early = 0;
          vt.ready
            ?.then(() => {
              early = window.setTimeout(() => window.dispatchEvent(new Event(ENTER)), RISE_ENTER_MS);
            })
            .catch(() => undefined);
          await vt.finished.catch(() => undefined);
          window.clearTimeout(early);
        } else {
          const page = await swap(url);
          if (page) await gsap.fromTo(page, { opacity: 0 }, { opacity: 1, duration: 0.25, ease: EASE.enter, clearProps: "opacity" });
        }
        document.getElementById("main")?.focus({ preventScroll: true });
      } finally {
        marked.forEach((el) => (el.style.viewTransitionName = ""));
        delete document.documentElement.dataset.pt;
        lenis()?.start();
        busy = false;
      }
      window.dispatchEvent(new Event(SETTLE));
      // A link pressed while the page was changing is followed now.
      const next = queued;
      queued = null;
      if (next && clean(next.url.pathname) !== clean(window.location.pathname)) await go(next.url, next.source);
    };

    const onClick = (e: MouseEvent) => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = (e.target as Element | null)?.closest?.("a[href]") as HTMLAnchorElement | null;
      if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download")) return;
      const url = new URL(a.href, window.location.href);
      if (url.origin !== window.location.origin || !SITE.has(clean(url.pathname))) return;
      e.preventDefault();
      if (busy) {
        queued = { url, source: a };
        return;
      }
      if (clean(window.location.pathname) === clean(url.pathname)) {
        window.dispatchEvent(new Event(LEAVE));
        if (url.hash && scrollToHash(url.hash, false)) history.replaceState(history.state, "", url.hash);
        else if (!url.hash) scrollToY(0);
        return;
      }
      void go(url, a);
    };

    // Back and forward: the browser has already swapped the page. Next may
    // do it inside its own popstate handler, before this one runs, or just
    // after; either order lets the restored page rise in once.
    let popped = false;
    let arrivedAt = -Infinity;
    const rise = () =>
      requestAnimationFrame(() => {
        lenis()?.resize();
        ScrollTrigger.refresh();
        const page = shownPage();
        if (!page) return;
        if (reduced()) gsap.fromTo(page, { opacity: 0 }, { opacity: 1, duration: 0.25, clearProps: "opacity" });
        else gsap.fromTo(page, { opacity: 0, y: 28 }, { opacity: 1, y: 0, duration: 0.7, ease: EASE.enter, clearProps: "opacity,transform" });
      });
    const onPop = () => {
      if (busy) return;
      if (performance.now() - arrivedAt < 120) rise();
      else popped = true;
    };
    const onArrive = () => {
      arrivedAt = performance.now();
      if (!popped || busy) return;
      popped = false;
      rise();
    };

    // Capture, so this runs before any link's own handler.
    window.addEventListener("click", onClick, true);
    window.addEventListener("popstate", onPop);
    window.addEventListener(ARRIVE, onArrive);
    return () => {
      window.removeEventListener("click", onClick, true);
      window.removeEventListener("popstate", onPop);
      window.removeEventListener(ARRIVE, onArrive);
    };
  }, [router]);

  return null;
}
