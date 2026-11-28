"use client";

import { useEffect } from "react";
import { ScrollTrigger } from "@/lib/gsap";
import { OLD_PAGES } from "@/lib/chapters";
import { LEAVE } from "@/lib/page-events";
import { lenis, scrollToElement, scrollToY } from "@/lib/scroll";

const clean = (p: string) => p.replace(/\/+$/, "") || "/";

/**
 * Go to a place on the page. An act is a full-screen opening, so it lands
 * flush with the top of the window, under the glass bar; anything else
 * lands clear of the bar (scroll-padding-top).
 */
function goTo(el: HTMLElement, immediate: boolean) {
  if (el.matches("[data-act]")) {
    const y = el.getBoundingClientRect().top + window.scrollY;
    if (immediate) {
      lenis()?.scrollTo(y, { immediate: true, force: true });
      window.scrollTo(0, y);
    } else scrollToY(y);
  } else scrollToElement(el, immediate);
}

/** The element a link's hash names, if it is on screen in the layout. */
function targetOf(hash: string) {
  const id = decodeURIComponent(hash.replace(/^#/, ""));
  const el = id ? document.getElementById(id) : null;
  return el && el.getClientRects().length ? el : null;
}

/**
 * The site is one page: every link inside it is a place on that page.
 *
 * A link to "#somewhere" (or to one of the old chapter pages, which now
 * open at their act) glides there through Lenis with the house curve,
 * closes the menu, and writes the hash into the address bar without adding
 * a history entry per click. "#top" glides home. Arriving with a hash (a
 * shared link, or a redirect from an old page) waits for the scroll motion
 * to lay itself out, then jumps there at once.
 */
export function AnchorScroll() {
  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      const a = (e.target as Element | null)?.closest?.("a[href]") as HTMLAnchorElement | null;
      if (!a || (a.target && a.target !== "_self") || a.hasAttribute("download")) return;
      const url = new URL(a.href, window.location.href);
      if (url.origin !== window.location.origin) return;
      const path = clean(url.pathname);
      const hash = url.hash || (OLD_PAGES[path] ? `#${OLD_PAGES[path]}` : "");
      if (path !== "/" && !OLD_PAGES[path]) return;
      e.preventDefault();
      // The open menu holds the page still; it lets go as it closes, and
      // restarting the scroller would cut a glide short, so the glide
      // starts once it has (two frames).
      const menuOpen = !!document.querySelector("[data-site-header][data-open]");
      window.dispatchEvent(new Event(LEAVE));
      const glideTo = () => {
        if (!hash || hash === "#top") {
          scrollToY(0);
          history.replaceState(history.state, "", "/");
          return;
        }
        const el = targetOf(hash);
        if (!el) return;
        goTo(el, false);
        if (el.hasAttribute("tabindex")) el.focus({ preventScroll: true });
        history.replaceState(history.state, "", hash);
      };
      if (menuOpen) requestAnimationFrame(() => requestAnimationFrame(glideTo));
      else glideTo();
    };
    window.addEventListener("click", onClick, true);

    // Arriving with a hash: the acts and pinned sections change the page's
    // height as they lay out, so jump only once ScrollTrigger has settled.
    let t = 0;
    if (window.location.hash && window.location.hash !== "#top") {
      const jump = () => {
        const el = targetOf(window.location.hash);
        if (el) goTo(el, true);
      };
      t = window.setTimeout(() => {
        ScrollTrigger.refresh();
        jump();
        // Images above the target may still be settling; correct once more.
        window.setTimeout(jump, 600);
      }, 350);
    }
    return () => {
      window.removeEventListener("click", onClick, true);
      window.clearTimeout(t);
    };
  }, []);

  return null;
}
