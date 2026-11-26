"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { APPLY_HREF, CHAPTERS, chapterOf } from "@/lib/chapters";
import { gsap } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { lenis } from "@/lib/scroll";
import { LEAVE } from "@/lib/page-events";

const LINKS = CHAPTERS;

/** "dark" (crimson text) over light grounds, "light" (cream text) over dark grounds and photographs. */
function toneOf(start: Element): "dark" | "light" {
  for (let n: Element | null = start; n && n !== document.body; n = n.parentElement) {
    if (n instanceof HTMLImageElement || n instanceof HTMLVideoElement || n instanceof HTMLCanvasElement) return "light";
    const m = getComputedStyle(n).backgroundColor.match(/[\d.]+/g);
    if (!m) continue;
    const [r, g, b, a = "1"] = m;
    if (Number(a) < 0.5) continue;
    const lum = (0.2126 * Number(r) + 0.7152 * Number(g) + 0.0722 * Number(b)) / 255;
    return lum > 0.5 ? "dark" : "light";
  }
  return "dark";
}

/**
 * Floating nav: the Rashtram School of Public Leadership logo on the left,
 * the pages of the site in the centre (the one being read is marked), "Apply Now" on the right. Its tone follows whatever sits under it: any element with
 * data-nav="dark" (crimson text, for paper grounds) or data-nav="light"
 * (cream text, for photographs and crimson grounds).
 */
export function LandingNav() {
  const ref = useRef<HTMLElement>(null);
  const menu = useRef<HTMLDivElement>(null);
  const [open, setOpen] = useState(false);
  // The page being read is the one marked: the nav names pages, not sections.
  const current = chapterOf(usePathname() ?? "/").href;

  // A page change closes the menu (the curtain asks, as it rises).
  useEffect(() => {
    const close = () => setOpen(false);
    window.addEventListener(LEAVE, close);
    return () => window.removeEventListener(LEAVE, close);
  }, []);

  // The menu opens as the React Bits StaggeredMenu does: two grounds slide
  // in one after the other, then the panel, and its links rise and turn
  // upright in sequence. Closing slides it all back at once.
  // The page stays still under the open menu. (While a page changes, the
  // transition owns scrolling and restarts it itself.)
  useEffect(() => {
    if (open) lenis()?.stop();
    else if (!("pt" in document.documentElement.dataset)) lenis()?.start();
  }, [open]);

  useEffect(() => {
    const el = menu.current;
    if (!el) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const layers = el.querySelectorAll("[data-sm-layer]");
    const panel = el.querySelector("[data-sm-panel]");
    const items = el.querySelectorAll("[data-sm-item]");
    const foot = el.querySelectorAll("[data-sm-foot]");
    const tl = gsap.timeline();
    if (open) {
      tl.fromTo(layers, { xPercent: 100 }, { xPercent: 0, duration: 0.5, ease: EASE.enter, stagger: 0.07 })
        .fromTo(panel, { xPercent: 100 }, { xPercent: 0, duration: 0.65, ease: EASE.enter }, 0.15)
        .fromTo(items, { yPercent: 140, rotate: 8 }, { yPercent: 0, rotate: 0, duration: 1, ease: EASE.enter, stagger: 0.08 }, 0.25)
        .fromTo(foot, { y: 20, opacity: 0 }, { y: 0, opacity: 1, duration: 0.55, ease: EASE.enter, stagger: 0.06 }, 0.45);
    }
    return () => {
      tl.kill();
    };
  }, [open]);

  // Re-read the ground under the bar whenever a new page is shown.
  useEffect(() => {
    window.dispatchEvent(new Event("lp:tone"));
  }, [current]);

  useEffect(() => {
    const nav = ref.current;
    if (!nav) return;
    let raf = 0;
    let barH = nav.offsetHeight;
    const probe = () => {
      raf = 0;
      // Past the top of the page the bar is always a solid sheet of paper
      // with crimson type, whatever is under it: no layout read per frame.
      if (window.scrollY > barH) {
        nav.dataset.tone = "dark";
        nav.dataset.glass = "dark";
        return;
      }
      const y = Math.min(nav.offsetHeight / 2, 40);
      const hits = document.elementsFromPoint(window.innerWidth / 2, y);
      let tone = nav.dataset.tone ?? "dark";
      let glass = "";
      for (const el of hits) {
        if (nav.contains(el)) continue;
        const host = el.closest<HTMLElement>("[data-nav]");
        // An act sets its own data-nav as its centre print opens to full
        // bleed (act.tsx): its prints cannot be hit-tested, so the ground
        // under the bar is never read from the elements themselves.
        const act = el.closest<HTMLElement>(".act");
        if (act) {
          tone = act.dataset.nav ?? "dark";
          glass = tone;
          break;
        }
        const chapter = el.closest<HTMLElement>(".lp-chapters");
        if (chapter && (!host || chapter.contains(host))) {
          // The journal chapters carry no hints: read the ground under the nav.
          tone = toneOf(el);
          glass = tone;
          break;
        }
        if (host) {
          tone = host.dataset.nav ?? tone;
          // The backdrop is the default: a bare nav over a photograph or over
          // body copy scrolling under it is unreadable, and only one section
          // used to opt in. Sections that want the nav to float free of any
          // band — the hero's opening composition — set data-nav-bare.
          glass = host.hasAttribute("data-nav-bare") ? "" : tone;
          break;
        }
      }
      nav.dataset.tone = tone;
      if (glass) nav.dataset.glass = glass;
      else delete nav.dataset.glass;
    };
    const onScroll = () => {
      if (!raf) raf = requestAnimationFrame(probe);
    };
    probe();
    window.addEventListener("scroll", onScroll, { passive: true });
    const onResize = () => {
      barH = nav.offsetHeight;
      onScroll();
    };
    window.addEventListener("resize", onResize);
    // The hero changes its own tone as it zooms, without the page scrolling past it.
    window.addEventListener("lp:tone", onScroll);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onResize);
      window.removeEventListener("lp:tone", onScroll);
    };
  }, []);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header ref={ref} className="lp-nav" data-site-header data-tone="dark" data-open={open || undefined}>
      <Link href="/" className="lp-nav__brand" aria-label="Rashtram School of Public Leadership, Rishihood University: the Yatra’s home page">
        {/* eslint-disable-next-line @next/next/no-img-element -- two pre-sized logo variants swapped by tone */}
        <img src="/images/ggy27/brand/rashtram-color.png" alt="" width={900} height={271} className="lp-nav__logo lp-nav__logo--dark" />
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/images/ggy27/brand/rashtram-white.png" alt="" width={900} height={271} className="lp-nav__logo lp-nav__logo--light" />
      </Link>
      <nav className="lp-nav__links" aria-label="Pages">
        {LINKS.map((l) => (
          <Link key={l.href} href={l.href} className="lp-nav__link" aria-current={l.href === current ? "page" : undefined}>
            {l.label}
            {/* One mark, on the page being read: it slides to the next page's
                name as the page changes (app/site.css, "Page change"). */}
            {l.href === current ? <i className="lp-nav__mark" aria-hidden="true" /> : null}
          </Link>
        ))}
      </nav>
      <div className="lp-nav__end">
        <a href={APPLY_HREF} className="lp-pill lp-pill--apply">
          Apply Now
        </a>
        <button
          type="button"
          className="lp-nav__burger"
          aria-expanded={open}
          aria-controls="lp-menu"
          aria-label={open ? "Close menu" : "Open menu"}
          onClick={() => setOpen((o) => !o)}
        >
          <i />
          <i />
        </button>
      </div>
      <div ref={menu} id="lp-menu" className="lp-menu" hidden={!open} onClick={(e) => e.target === e.currentTarget && setOpen(false)}>
        <i className="lp-menu__layer" data-sm-layer aria-hidden="true" />
        <i className="lp-menu__layer" data-sm-layer aria-hidden="true" />
        <div className="lp-menu__panel" data-sm-panel>
          <ol className="lp-menu__list">
            {LINKS.map((l) => (
              <li key={l.href}>
                <Link href={l.href} aria-current={l.href === current ? "page" : undefined}>
                  <small>{l.n ? `Act ${l.n}` : "Home"}</small>
                  <span data-sm-item>{l.label}</span>
                </Link>
              </li>
            ))}
          </ol>
          <a href={APPLY_HREF} className="lp-pill lp-pill--solid lp-menu__apply" data-sm-foot>
            Apply Now
          </a>
        </div>
      </div>
    </header>
  );
}
