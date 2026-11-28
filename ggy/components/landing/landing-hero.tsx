"use client";

import Image from "next/image";
import { useRef } from "react";
import { atlas, fit, INDIA_BOX, lerpCamera, project, stateByIso, type Camera } from "@/lib/atlas";
import { gsap, ScrollTrigger, useGSAP } from "@/lib/gsap";
import { ArrowDownToLine, ArrowRight } from "lucide-react";
import { APPLY_HREF } from "@/lib/chapters";
import { DUR, EASE, STAGGER } from "@/lib/motion/tokens";
import { useReel } from "./hero-reel";

/**
 * What plays inside the map: the three states of the 9th edition, one after
 * another, each wiped in behind a soft edge of cream mist (hero-reel.ts).
 * Stands in for the combined tourism film the brief asks for; swap in a
 * <video> here when it exists.
 */
const REEL = [
  { src: "/images/ggy27/hero/gujarat-dandi.jpg", iso: "IN-GJ", state: "Gujarat", place: "Dandi" },
  { src: "/images/ggy27/hero/maharashtra-gateway.jpg", iso: "IN-MH", state: "Maharashtra", place: "Gateway of India, Mumbai" },
  { src: "/images/ggy27/hero/goa-bom-jesus.jpg", iso: "IN-GA", state: "Goa", place: "Basilica of Bom Jesus, Old Goa" },
];
/** The three states, outlined on the photograph; the one on show is drawn bold. */
const HERO_STATES = REEL.map((r) => stateByIso(r.iso)!);

/** The brochure, as printed for the 2025 edition. */
const BROCHURE_HREF = "/docs/ggy-brochure.pdf";

/** A paper sheet the size of the world with India cut out of it. */
const SHEET = `M-100000,-100000H100000V100000H-100000Z${atlas.outline}`;

/** Where the camera dives: the interior of Maharashtra, far from any coast. */
const DIVE = project(76.2, 20.6);

/** Distance from the dive point to the nearest point on the national outline. */
const DIVE_CLEARANCE = (() => {
  let min = Infinity;
  const re = /(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g;
  let m: RegExpExecArray | null;
  while ((m = re.exec(atlas.outline))) {
    const d = Math.hypot(+m[1] - DIVE[0], +m[2] - DIVE[1]);
    if (d < min) min = d;
  }
  return min;
})();

const tf = (c: Camera) => `translate(${c.x.toFixed(2)} ${c.y.toFixed(2)}) scale(${c.k.toFixed(5)})`;

/** Where the nav reads its ground: the same point landing-nav.tsx probes. */
const NAV_PROBE_Y = 34;

/**
 * The opening. India is a window cut in a cream sheet; through it, the three
 * states of the upcoming edition in turn. Scrolling dives the camera into Maharashtra until the
 * window is larger than the screen and the photograph is all that is left.
 */
export function LandingHero() {
  const root = useRef<HTMLElement>(null);
  const photo = useRef<HTMLDivElement>(null);
  useReel(root);

  useGSAP(
    () => {
      const el = root.current!;
      const stage = el.querySelector<HTMLElement>("[data-stage]")!;
      const sheet = el.querySelectorAll<SVGPathElement>("[data-sheet]");
      const coast = el.querySelector<SVGPathElement>("[data-coast]")!;
      const route = el.querySelector<SVGGElement>("[data-states]")!;
      const lift = el.querySelectorAll<HTMLElement>("[data-lift]");
            const cue = el.querySelector<HTMLElement>("[data-cue]")!;
      const img = photo.current!;
      const zoom = el.querySelector<HTMLElement>(".lp-hero__zoom")!;

      let A: Camera = { k: 1, x: 0, y: 0 };
      let B: Camera = { k: 1, x: 0, y: 0 };
      // The photograph is framed to the map, not to the screen, so the
      // subject fills India rather than the sky above it.
      let fit0 = 1;
      let W = 0;
      let H = 0;
      let t = 0;
      let tone = "dark";

      const layout = () => {
        W = stage.clientWidth;
        H = stage.clientHeight;
        const narrow = W < 1024;
        // Wide screens: the map on the right, the title on the paper to its
        // left. Narrow ones: the map above, the title beneath it.
        A = narrow ? fit(INDIA_BOX, [16, 84, W - 16, H * 0.5]) : fit(INDIA_BOX, [W * 0.42, 84, W - 40, H - 40]);
        const k = (Math.hypot(W, H) / 2 / DIVE_CLEARANCE) * 1.08;
        B = { k, x: W / 2 - DIVE[0] * k, y: H / 2 - DIVE[1] * k };
        fit0 = Math.max(((INDIA_BOX[2] - INDIA_BOX[0]) * A.k) / W, ((INDIA_BOX[3] - INDIA_BOX[1]) * A.k) / H) * 1.4;
      };

      const render = () => {
        const e = gsap.parseEase("sine.in")(t);
        const cam = lerpCamera(A, B, e, W / 2, H / 2);
        const s = tf(cam);
        sheet.forEach((p) => p.setAttribute("transform", s));
        coast.setAttribute("transform", s);
        route.setAttribute("transform", s);
        const fade = String(gsap.utils.clamp(0, 1, 1 - t / 0.55));
        coast.style.opacity = fade;
        route.style.opacity = fade;
        cue.style.opacity = String(gsap.utils.clamp(0, 1, 1 - t / 0.15));
        const lt = Math.min(t / 0.4, 1);
        lift.forEach((g) => {
          g.style.transform = `translateY(${(-lt * H * 0.22).toFixed(1)}px)`;
          g.style.opacity = String(1 - lt);
        });
        // The sheet stays opaque, so its edge leaves the frame cleanly, as if
        // the camera flew through a window; it is only put away at the end.
        // (Fading it left a ghost of the coast over the photograph.)
        const sheetO = t >= 0.995 ? "0" : "1";
        sheet.forEach((p) => {
          if (p.style.opacity !== sheetO) p.style.opacity = sheetO;
        });
        // The photographs stop changing once the dive begins: the subject
        // must not swap under the camera.
        const diving = t > 0.01;
        if (stage.hasAttribute("data-diving") !== diving) stage.toggleAttribute("data-diving", diving);
        // The photograph: from framed on the map to filling the screen.
        // Written straight to its transform: no inherited variables per frame.
        const m = Math.sqrt(e);
        const cx = ((INDIA_BOX[0] + INDIA_BOX[2]) / 2) * A.k + A.x;
        const cy = ((INDIA_BOX[1] + INDIA_BOX[3]) / 2) * A.k + A.y;
        const zs = fit0 + (1.06 - fit0) * e;
        zoom.style.transform = `translate3d(${((cx - W / 2) * (1 - m)).toFixed(1)}px, ${((cy - H / 2) * (1 - m) - H * 0.08 * (1 - m)).toFixed(1)}px, 0) scale(${zs.toFixed(4)})`;
        // What is behind the nav? Map the probe point back into the sheet's
        // own coordinates and ask the outline whether it lies inside India.
        // Pure geometry: the old elementsFromPoint() call forced a full
        // layout on every scroll frame and was the main cause of stutter.
        const px = (W / 2 - cam.x) / cam.k;
        const py = (NAV_PROBE_Y - cam.y) / cam.k;
        const onPaper = !coast.isPointInFill(new DOMPoint(px, py));
        const next = onPaper ? "dark" : "light";
        if (next !== tone) {
          tone = next;
          stage.dataset.nav = tone;
          stage.toggleAttribute("data-nav-bare", onPaper);
          window.dispatchEvent(new Event("lp:tone"));
        }
      };

      layout();
      render();

      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        // Intro. The title is there from the first frame (it is the hook, and
        // it is never animated); around it the photograph opens inside India,
        // the coast is drawn, the invitation rises, and last the 9th
        // edition's route runs down the western coast.
        const len = coast.getTotalLength();
        const intro = gsap.timeline({ defaults: { ease: EASE.enter } });
        intro
          .fromTo(img, { opacity: 0 }, { opacity: 1, duration: DUR.slow }, 0)
          .fromTo(coast, { strokeDasharray: len, strokeDashoffset: len }, { strokeDashoffset: 0, duration: DUR.cinema, ease: EASE.move, clearProps: "strokeDasharray,strokeDashoffset" }, 0)
          .fromTo(el.querySelectorAll("[data-intro]"), { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: DUR.base, stagger: STAGGER }, 0.25)
          .fromTo(route.querySelectorAll("path"), { drawSVG: "0%" }, { drawSVG: "100%", duration: DUR.cinema, ease: EASE.move, stagger: 0.18 }, 0.9);

        const st = ScrollTrigger.create({
          trigger: el,
          start: "top top",
          end: () => `+=${window.innerHeight * 0.65}`,
          scrub: true,
          invalidateOnRefresh: true,
          onRefresh: () => {
            layout();
            render();
          },
          onUpdate: (self) => {
            t = self.progress;
            render();
          },
        });

        // The photograph leans toward the pointer.
        const fine = window.matchMedia("(pointer: fine)").matches;
        const rx = gsap.quickTo(img, "rotationX", { duration: DUR.slow, ease: EASE.follow });
        const ry = gsap.quickTo(img, "rotationY", { duration: DUR.slow, ease: EASE.follow });
        const onMove = (ev: PointerEvent) => {
          rx(((ev.clientY / H) - 0.5) * -3);
          ry(((ev.clientX / W) - 0.5) * 4);
        };
        if (fine) stage.addEventListener("pointermove", onMove);
        return () => {
          st.kill();
          stage.removeEventListener("pointermove", onMove);
        };
      });

      const onResize = () => {
        layout();
        render();
      };
      window.addEventListener("resize", onResize);
      return () => {
        mm.revert();
        window.removeEventListener("resize", onResize);
      };
    },
    { scope: root },
  );

  return (
    <section ref={root} id="top" className="lp-hero" aria-labelledby="lp-hero-title">
      <div className="lp-hero__stage" data-stage data-m-loop data-nav="dark" data-nav-bare data-state-on={REEL[0].iso}>
        <div className="lp-hero__lens">
          <div ref={photo} className="lp-hero__photo">
            <div className="lp-hero__zoom lp-hero__reel">
              {REEL.map((r, i) => (
                <div key={r.src} className="lp-hero__frame" data-reel-frame data-iso={r.iso} data-state={r.state} data-place={r.place}>
                  <Image src={r.src} alt="" fill sizes="100vw" quality={82} loading={i === 0 ? "eager" : "lazy"} fetchPriority={i === 0 ? "high" : "auto"} className="object-cover" />
                </div>
              ))}
              <i className="lp-hero__mist" data-reel-mist aria-hidden="true" />
            </div>
          </div>
        </div>

        <svg className="lp-hero__svg" aria-hidden="true">

          <path data-sheet d={SHEET} fillRule="evenodd" className="lp-hero__sheet" />

          <path data-coast d={atlas.outline} className="lp-hero__coast" vectorEffect="non-scaling-stroke" />
          <g data-states className="lp-hero__states">
            {HERO_STATES.map((st) => (
              <path key={st.iso} d={st.d} data-iso={st.iso} vectorEffect="non-scaling-stroke" />
            ))}
          </g>
        </svg>

        <div className="lp-hero__title" data-lift>
          <h1 id="lp-hero-title" className="lp-hero__name">
            Good Governance <em>Yatra’ 27</em>
          </h1>
          <p className="lp-hero__sub">India’s oldest immersive yatra into governance and leadership.</p>
          <p data-intro className="lp-hero__meta">
            <span>9th edition</span>
            <span>Three states</span>
            <span>1000+ km</span>
          </p>
          <div data-intro className="lp-reel">
            <div className="lp-reel__thumbs" role="group" aria-label="The route, Gujarat to Maharashtra to Goa: the three states, shown in turn">
              {REEL.map((r, i) => (
                <button key={r.src} type="button" className="lp-reel__thumb" data-reel-go={i} aria-pressed={i === 0} aria-label={`Show ${r.state}: ${r.place}`}>
                  <Image src={r.src} alt="" fill sizes="80px" quality={75} className="object-cover" />
                </button>
              ))}
            </div>
            <p className="lp-reel__cap" data-reel-cap aria-live="polite">
              <b data-reel-name>{REEL[0].state}</b>
              <span data-reel-place>{REEL[0].place}</span>
            </p>
          </div>
          <div data-intro className="lp-hero__go">
            <a href={APPLY_HREF} className="lp-pill lp-pill--crimson lp-hero__apply">
              Apply Now
              <ArrowRight aria-hidden="true" strokeWidth={1.8} />
            </a>
            <a href="#act-where" className="lp-hero__link">
              See the route
            </a>
          </div>
        </div>

        <p className="lp-hero__cue" data-cue aria-hidden="true">
          Scroll to enter
        </p>
      </div>

      <div className="lp-hero__over">
        <div className="lp-hero__spacer" />
        <div id="yatra" className="lp-hero__second" data-nav="dark">
          <div className="lp-hero__foot">
            <h2 className="lp-hero__statement">
              Learn governance and public policy while <em>travelling</em>
            </h2>
            <div className="lp-hero__intro">
              <p className="lp-hero__lede">
                Good Governance Yatra (GGY) is a premier ~10-day immersive travel program designed for aspiring public leaders, policymakers, changemakers, and social entrepreneurs. This unique journey offers selected delegates the opportunity to witness transformative governance projects firsthand and engage with visionary policymakers shaping India’s future.
              </p>
              <div className="lp-hero__actions">
                <a href={APPLY_HREF} className="lp-pill lp-pill--crimson">
                  Apply Now
                  <ArrowRight aria-hidden="true" strokeWidth={1.8} />
                </a>
                <a href={BROCHURE_HREF} className="lp-pill lp-pill--ghost" download="Good-Governance-Yatra-Brochure.pdf">
                  Download Brochure
                  <ArrowDownToLine aria-hidden="true" strokeWidth={1.8} />
                </a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
