"use client";

import Image from "next/image";
import { useRef } from "react";
import { photos, type PhotoKey } from "@/content/ggy";
import { stateByIso, unionBox } from "@/lib/atlas";
import { CHAPTERS } from "@/lib/chapters";
import { gsap, MOTION_QUERIES, SplitText, useGSAP } from "@/lib/gsap";
import { onSettled } from "@/lib/motion/kit";
import { DUR, EASE, SCRUB, STAGGER } from "@/lib/motion/tokens";
import { ROUTE27, ROUTE27_D } from "@/lib/route";

/**
 * How a chapter opens. Every opening ends the same way (the centre
 * photograph across the top of the screen, in true colour, the title on the
 * paper beneath it); only the move that gets there differs, so each chapter
 * is recognisably the same book and never the same page.
 *
 *   deal   prints are dealt onto the table, then the camera pushes through them
 *   route  the western coast is drawn, and the route along it, with the scroll
 *   strip  a contact strip of the days slides past as the photograph opens
 *   focus  a close crop on faces widens until the whole group is in frame
 *   stamp  a postcard on the table, franked with the edition's stamp
 */
export type Opening = "deal" | "route" | "strip" | "focus" | "stamp";

type ActProps = {
  id: string;
  /** Roman numeral shown on the act's folio. */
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

/* The route opening's map: the three states of the edition and the line
   through the tentative places, in atlas units. */
const COAST = ["IN-GJ", "IN-MH", "IN-GA"] as const;
const MAP_BOX = (() => {
  const [x0, y0, x1, y1] = unionBox(COAST);
  const p = (x1 - x0) * 0.06;
  return [x0 - p, y0 - p, x1 + p, y1 + p] as const;
})();
const MAP_VB = `${MAP_BOX[0]} ${MAP_BOX[1]} ${MAP_BOX[2] - MAP_BOX[0]} ${MAP_BOX[3] - MAP_BOX[1]}`;
/** The map is drawn about 30rem wide; strokes are given in its own units. */
const UNIT = (MAP_BOX[2] - MAP_BOX[0]) / 480;

export function Act({ id, n, title, dek, photos: keys, route, opening = "deal", stamp }: ActProps) {
  const root = useRef<HTMLElement>(null);
  const headingId = `${id}-title`;
  const main = photos[keys[0]];
  const label = CHAPTERS.find((c) => c.n === n)?.label;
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
        tl.fromTo(mainZoom, { scale: 0.25 }, { scale: 1, ease: EASE.move, duration: 1, force3D: true }, 0)
          .fromTo(q("[data-zoom-img]"), { scale: opening === "focus" ? 2.2 : 1.25 }, { scale: 1, duration: 1, ease: opening === "focus" ? EASE.move : EASE.none }, 0)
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
        if (opening === "route") {
          tl.fromTo(q("[data-act-line]"), { drawSVG: "0%" }, { drawSVG: "100%", duration: 0.45 }, 0)
            .from(q("[data-act-place]"), { scale: 0, transformOrigin: "50% 50%", duration: 0.04, stagger: 0.04, ease: EASE.settle }, 0.02)
            .to(q("[data-act-map]"), { autoAlpha: 0, duration: 0.12 }, 0.34);
        }
        if (opening === "stamp") {
          tl.fromTo(mainZoom, { rotation: -3 }, { rotation: 0, duration: 0.6, ease: EASE.enter }, 0).to(q("[data-act-stamp]"), { autoAlpha: 0, scale: 1.1, duration: 0.2 }, 0.12);
        }

        /* ---- The arrival: played once the page has settled ---------- */
        const intro = gsap.timeline({ paused: true, defaults: { ease: EASE.enter } });
        intro.from(q("[data-act-folio], .act__dek, .act__route"), { autoAlpha: 0, y: 16, duration: DUR.base, stagger: STAGGER }, 0.15);
        if (opening === "deal") {
          intro.from(outerInner, { yPercent: 60, xPercent: (i: number) => (i % 2 ? -30 : 30), rotation: (i: number) => (i % 2 ? -10 : 8), autoAlpha: 0, duration: DUR.slow, stagger: STAGGER, ease: EASE.settle }, 0);
        }
        if (opening === "strip") {
          intro.from(outerInner, { xPercent: 120, autoAlpha: 0, duration: DUR.slow, stagger: STAGGER }, 0);
        }
        if (opening === "route") {
          intro.from(q("[data-act-state]"), { drawSVG: "0%", duration: DUR.cinema, stagger: 0.2, ease: EASE.move }, 0);
        }
        if (opening === "focus") {
          const split = SplitText.create(q(".act__title"), { type: "words", aria: "auto" });
          intro.from(split.words, { autoAlpha: 0.12, y: 12, duration: DUR.base, stagger: STAGGER }, 0);
        }
        if (opening === "stamp") {
          intro.from(q("[data-act-stamp]"), { scale: 1.7, rotation: -28, autoAlpha: 0, duration: DUR.base, ease: EASE.settle }, 0.45);
        }
        const off = onSettled(() => intro.play());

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

        {opening === "route" ? (
          <svg className="act__map" data-act-map viewBox={MAP_VB} aria-hidden="true" focusable="false">
            {COAST.map((iso) => (
              <path key={iso} d={stateByIso(iso)!.d} className="act__map-state" data-act-state style={{ strokeWidth: UNIT * 1.1 }} />
            ))}
            <path d={ROUTE27_D} className="act__map-line" data-act-line style={{ strokeWidth: UNIT * 2.6 }} />
            {ROUTE27.map((p) => (
              <circle key={p.name} cx={p.pt[0]} cy={p.pt[1]} r={UNIT * 4.5} className="act__map-place" data-act-place style={{ strokeWidth: UNIT * 1.6 }} />
            ))}
          </svg>
        ) : null}

        <div className="act__zoom is-main">
          <div className="act__place">
            <div className="act__print" data-zoom-inner>
              <div className="act__img" data-zoom-img>
                <Image src={main.src} alt={main.alt} fill quality={82} sizes="100vw" priority className="object-cover" />
              </div>
            </div>
          </div>
        </div>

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
            <p className="act__folio" data-act-folio>
              <span>{n}</span>
              {label ? <span>{label}</span> : null}
            </p>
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
