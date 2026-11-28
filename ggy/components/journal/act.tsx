"use client";

import Image from "next/image";
import { useRef } from "react";
import { photos, type PhotoKey } from "@/content/ggy";
import { fit, lerpCamera, project, stateByIso, unionBox, type Camera } from "@/lib/atlas";
import { gsap, MOTION_QUERIES, ScrollTrigger, SplitText, useGSAP } from "@/lib/gsap";
import { onSettled } from "@/lib/motion/kit";
import { DUR, EASE, SCRUB, STAGGER } from "@/lib/motion/tokens";

/**
 * How a chapter opens. Every opening ends the same way (the centre
 * photograph across the top of the screen, in true colour, the title on the
 * paper beneath it); only the move that gets there differs, so each chapter
 * is recognisably the same book and never the same page.
 *
 *   deal   prints are dealt onto the table, then the camera pushes through them
 *   coast  the photograph is seen through a window cut in the shape of the
 *          three coastal states; the camera flies into it until it fills the frame
 *   strip  a contact strip of the days slides past as the photograph opens
 *   focus  a close crop on faces widens until the whole group is in frame
 *   stamp  a postcard on the table, franked with the edition's stamp
 */
export type Opening = "deal" | "coast" | "strip" | "focus" | "stamp";

type ActProps = {
  id: string;
  /** The act's numeral (lib/chapters.ts). No longer printed: the section tags were taken off the page. */
  n: string;
  title: string;
  dek: string;
  /** The first photograph is the one that opens; "deal" and "strip" lay out four more. */
  photos: [PhotoKey, ...PhotoKey[]];
  /** Optional: places strung on a line under the dek, and a note after them. */
  route?: { stops: string[]; note?: string };
  opening?: Opening;
  /** The words on the stamp, for the "stamp" opening. Facts only. */
  stamp?: string[];
};

/** The places of an act, joined by a drawn line, as one sentence for a screen reader. */
function Route({ stops, note }: NonNullable<ActProps["route"]>) {
  return (
    <p className="act__route" aria-label={`${stops.join(", ")}${note ? `. ${note}` : ""}`}>
      {stops.map((s, i) => (
        <span key={s} className="act__stop" aria-hidden="true">
          {i > 0 ? <i className="act__leg" /> : null}
          {s}
        </span>
      ))}
      {note ? (
        <small className="act__route-note" aria-hidden="true">
          {note}
        </small>
      ) : null}
    </p>
  );
}

/* Where each outer print rests (vw/vh from the centre of the screen), its
   size, and the scale it flies to. All of them keep to the upper part of the
   table, clear of the bar and of the paper foot where the title is set. */
type Frame = { x: number; y: number; w: number; h: number; to: number };
const TABLE: Frame[] = [
  { x: -30, y: -24, w: 15, h: 20, to: 6 },
  { x: -8, y: -22, w: 20, h: 17, to: 5.2 },
  { x: 17, y: -26, w: 14, h: 22, to: 5.6 },
  { x: 34, y: -6, w: 16, h: 24, to: 6.4 },
];
const STRIP: Frame[] = [
  { x: -33, y: -25, w: 17, h: 20, to: 1 },
  { x: -11, y: -25, w: 17, h: 20, to: 1 },
  { x: 11, y: -25, w: 17, h: 20, to: 1 },
  { x: 33, y: -25, w: 17, h: 20, to: 1 },
];

/* The coast opening: the photograph clipped to the three states of the
   edition, in atlas units (lib/atlas.ts), as the hero cuts India. */
const COAST = ["IN-GJ", "IN-MH", "IN-GA"] as const;
const COAST_STATES = COAST.map((iso) => stateByIso(iso)!);
const COAST_BOX = unionBox(COAST);
const COAST_D = COAST_STATES.map((st) => st.d).join("");
const COAST_NAMES: Record<string, string> = { "IN-GJ": "Gujarat", "IN-MH": "Maharashtra", "IN-GA": "Goa" };
/** Where the camera flies in: the interior of Maharashtra, well clear of any edge. */
const COAST_DIVE = project(76.0, 19.5);
/** Distance from the dive point to the nearest edge of any of the three states. */
const COAST_CLEAR = (() => {
  let min = Infinity;
  const re = /(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g;
  for (const st of COAST_STATES) {
    let m: RegExpExecArray | null;
    while ((m = re.exec(st.d))) min = Math.min(min, Math.hypot(+m[1] - COAST_DIVE[0], +m[2] - COAST_DIVE[1]));
  }
  return min;
})();
const camTf = (c: Camera) => `translate(${c.x.toFixed(2)} ${c.y.toFixed(2)}) scale(${c.k.toFixed(5)})`;

export function Act({ id, title, dek, photos: keys, route, opening = "deal", stamp }: ActProps) {
  const root = useRef<HTMLElement>(null);
  const headingId = `${id}-title`;
  const main = photos[keys[0]];
  const frames = opening === "deal" ? TABLE : opening === "strip" ? STRIP : [];
  const outer = frames.map((f, i) => ({ f, key: keys[i + 1] })).filter((o): o is { f: Frame; key: PhotoKey } => !!o.key);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_QUERIES.any, () => {
        const el = root.current!;
        const q = gsap.utils.selector(el);
        const mainZoom = q(".act__zoom.is-main");
        const outerZoom = q(".act__zoom:not(.is-main)");
        const outerInner = q(".act__zoom:not(.is-main) [data-zoom-inner]");

        /* ---- The scroll: the same camera for every opening ---------- */
        const tl = gsap.timeline({
          defaults: { ease: "none" },
          scrollTrigger: { trigger: el, start: "top top", end: "bottom bottom", scrub: SCRUB.locked },
        });
        // The coast opening's photograph is full size from the start: the
        // window cut in the sheet over it is what opens.
        if (opening !== "coast") tl.fromTo(mainZoom, { scale: 0.25 }, { scale: 1, ease: EASE.move, duration: 1, force3D: true }, 0);
        tl.fromTo(q("[data-zoom-img]"), { scale: opening === "focus" ? 2.2 : 1.25 }, { scale: 1, duration: 1, ease: opening === "focus" ? EASE.move : EASE.none }, 0)
          .to(q("[data-act-cue]"), { autoAlpha: 0, duration: 0.1 }, 0)
          .fromTo(q("[data-act-credit]"), { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.15 }, 0.82);

        if (opening === "deal") {
          // The camera moves through the prints one after another: each gets
          // its own stretch of the scroll to grow and fly past.
          outerZoom.forEach((z, i) => tl.fromTo(z, { scale: 1 }, { scale: frames[i].to, ease: EASE.exit, duration: 0.62, force3D: true }, 0.04 + i * 0.09));
        }
        if (opening === "strip") {
          // The strip runs on, day after day, and is gone before the photograph has opened.
          tl.fromTo(outerZoom, { xPercent: 0 }, { xPercent: -70, duration: 0.7, ease: EASE.exit }, 0).to(outerZoom, { autoAlpha: 0, duration: 0.25, stagger: 0.05 }, 0.38);
        }
        let coastOff = () => {};
        if (opening === "coast") coastOff = coastCamera(el);
        if (opening === "stamp") {
          tl.fromTo(mainZoom, { rotation: -3 }, { rotation: 0, duration: 0.6, ease: EASE.enter }, 0).to(q("[data-act-stamp]"), { autoAlpha: 0, scale: 1.1, duration: 0.2 }, 0.12);
        }

        /* ---- The arrival: played once the page has settled ---------- */
        const intro = gsap.timeline({ paused: true, defaults: { ease: EASE.enter } });
        intro.from(q(".act__dek, .act__route"), { autoAlpha: 0, y: 16, duration: DUR.base, stagger: STAGGER }, 0.15);
        if (opening === "deal") {
          intro.from(outerInner, { yPercent: 60, xPercent: (i: number) => (i % 2 ? -30 : 30), rotation: (i: number) => (i % 2 ? -10 : 8), autoAlpha: 0, duration: DUR.slow, stagger: STAGGER, ease: EASE.settle }, 0);
        }
        if (opening === "strip") {
          intro.from(outerInner, { xPercent: 120, autoAlpha: 0, duration: DUR.slow, stagger: STAGGER }, 0);
        }
        if (opening === "coast") {
          intro.from(q("[data-coast-edge]"), { drawSVG: "0%", duration: DUR.cinema, stagger: 0.2, ease: EASE.move }, 0).from(q("[data-coast-name]"), { autoAlpha: 0, x: -12, duration: DUR.base, stagger: STAGGER }, 0.5);
        }
        if (opening === "focus") {
          const split = SplitText.create(q(".act__title"), { type: "words", aria: "auto" });
          intro.from(split.words, { autoAlpha: 0.12, y: 12, duration: DUR.base, stagger: STAGGER }, 0);
        }
        if (opening === "stamp") {
          intro.from(q("[data-act-stamp]"), { scale: 1.7, rotation: -28, autoAlpha: 0, duration: DUR.base, ease: EASE.settle }, 0.45);
        }
        const settled = onSettled(() => intro.play());
        const off = () => {
          settled();
          coastOff();
        };

        // Depth under a fine pointer: the outer prints drift more than the centre.
        if (!window.matchMedia("(pointer: fine)").matches) return off;
        const movers = q("[data-zoom-inner]").map((inner, i) => ({
          x: gsap.quickTo(inner, "x", { duration: DUR.slow, ease: EASE.follow }),
          y: gsap.quickTo(inner, "y", { duration: DUR.slow, ease: EASE.follow }),
          k: i === 0 ? 24 : 14 + i * 4,
        }));
        const stage = q("[data-act-stage]")[0] as HTMLElement;
        const onMove = (e: PointerEvent) => {
          const nx = e.clientX / window.innerWidth - 0.5;
          const ny = e.clientY / window.innerHeight - 0.5;
          movers.forEach((m) => {
            m.x(-nx * m.k);
            m.y(-ny * m.k);
          });
        };
        stage.addEventListener("pointermove", onMove);
        return () => {
          off();
          stage.removeEventListener("pointermove", onMove);
        };
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} id={id} className={`act act--${opening}`} data-act data-j-station={id} data-nav="dark" aria-labelledby={headingId}>
      <div className="act__stage" data-act-stage>
        {outer.map(({ f, key }, i) => {
          const p = photos[key];
          return (
            <div key={key + i} className="act__zoom" aria-hidden="true">
              {/* The resting place is on its own element: GSAP writes the
                  pointer drift to the print's transform, which would
                  otherwise wipe the offset and pile every print in the centre. */}
              <div className="act__place" style={{ transform: `translate(${f.x}vw, ${f.y}vh)` }}>
                <div className="act__print" data-zoom-inner style={{ width: `${f.w}vw`, height: `${f.h}vh` }}>
                  <div className="act__img">
                    <Image src={p.src} alt="" fill quality={78} sizes="30vw" className="object-cover" />
                  </div>
                </div>
              </div>
            </div>
          );
        })}

        <div className="act__zoom is-main">
          <div className="act__place">
            <div className="act__print" data-zoom-inner>
              <div className="act__img" data-zoom-img>
                <Image src={main.src} alt={main.alt} fill quality={82} sizes="100vw" priority className="object-cover" />
              </div>
            </div>
          </div>
        </div>

        {opening === "coast" ? (
          <svg className="act__sheet" data-act-sheet aria-hidden="true" focusable="false">
            <defs>
              {/* Applied to the photograph by coastCamera, so without script the photograph is whole. */}
              <clipPath id={`${id}-coast`} clipPathUnits="userSpaceOnUse">
                <path data-clip d={COAST_D} />
              </clipPath>
            </defs>
            <g data-cam>
              {COAST_STATES.map((st) => (
                <path key={st.iso} d={st.d} className="act__sheet-edge" data-coast-edge data-coast-fade vectorEffect="non-scaling-stroke" />
              ))}
              {COAST_STATES.map((st) => (
                <text key={st.iso} x={st.bounds[0]} y={st.cy} className="act__sheet-name" data-coast-name data-coast-fade textAnchor="end" dominantBaseline="middle">
                  {COAST_NAMES[st.iso]}
                </text>
              ))}
            </g>
          </svg>
        ) : null}

        {opening === "stamp" && stamp?.length ? (
          <p className="act__stamp" data-act-stamp aria-hidden="true">
            {stamp.map((s) => (
              <span key={s}>{s}</span>
            ))}
          </p>
        ) : null}

        <p className="act__credit" data-act-credit>
          {main.caption.replace(/\.$/, "")}. {main.credit}
        </p>

        <div className="act__foot">
          <div className="act__head">
            <h1 id={headingId} className="act__title">
              {title}
            </h1>
          </div>
          <div className="act__aside">
            <p className="act__dek">{dek}</p>
            {route ? <Route {...route} /> : null}
            <p className="act__cue" data-act-cue aria-hidden="true">
              Scroll to step in
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

/**
 * The coast opening's camera. The photograph is clipped to Gujarat,
 * Maharashtra and Goa, framed in its band; scrolling flies the camera into
 * the interior of Maharashtra until the shape is larger than the band and
 * the clip is let go, as the hero flies into India. The paper around it is
 * the act's own ground, grain and all. Pure geometry: measured on refresh,
 * written straight to the clip's and the linework's transforms per frame.
 */
function coastCamera(el: HTMLElement) {
  const svg = el.querySelector<SVGSVGElement>("[data-act-sheet]");
  const print = el.querySelector<HTMLElement>(".act__zoom.is-main .act__print");
  if (!svg || !print) return () => {};
  const cam = svg.querySelector<SVGGElement>("[data-cam]")!;
  const clip = svg.querySelector<SVGPathElement>("[data-clip]")!;
  const clipUrl = `url(#${svg.querySelector("clipPath")!.id})`;
  const fades = svg.querySelectorAll<SVGElement>("[data-coast-fade]");
  const names = svg.querySelectorAll<SVGTextElement>("[data-coast-name]");
  let A: Camera = { k: 1, x: 0, y: 0 };
  let B: Camera = { k: 1, x: 0, y: 0 };
  let W = 0;
  let MH = 0;

  const layout = () => {
    W = el.clientWidth;
    MH = print.offsetHeight;
    const H = window.innerHeight;
    const top = Math.min(96, H * 0.11);
    const narrow = W < 768;
    A = fit(COAST_BOX, narrow ? [W * 0.3, top, W * 0.92, MH - 16] : [W * 0.36, top, W * 0.78, MH - H * 0.035]);
    const R = Math.hypot(W / 2, MH / 2);
    const k = (R / COAST_CLEAR) * 1.06;
    B = { k, x: W / 2 - COAST_DIVE[0] * k, y: MH / 2 - COAST_DIVE[1] * k };
    // The state names, set on the sea beside each state: 1.1rem at rest.
    const fs = (narrow ? 15 : 19) / A.k;
    names.forEach((n) => {
      n.setAttribute("font-size", fs.toFixed(4));
      n.setAttribute("dx", (-fs * 0.7).toFixed(4));
    });
  };
  const render = (t: number) => {
    const e = gsap.parseEase("sine.in")(t);
    const tf = camTf(lerpCamera(A, B, e, W / 2, MH / 2));
    cam.setAttribute("transform", tf);
    clip.setAttribute("transform", tf);
    const fade = String(gsap.utils.clamp(0, 1, 1 - t / 0.3));
    fades.forEach((f) => (f.style.opacity = fade));
    const c = t >= 0.995 ? "" : clipUrl;
    if (print.style.clipPath !== c) print.style.clipPath = c;
  };

  layout();
  render(0);
  const st = ScrollTrigger.create({
    trigger: el,
    start: "top top",
    end: () => `+=${window.innerHeight * 0.8}`,
    invalidateOnRefresh: true,
    onRefresh: (self) => {
      layout();
      render(self.progress);
    },
    onUpdate: (self) => render(self.progress),
  });
  return () => {
    st.kill();
    print.style.clipPath = "";
  };
}
