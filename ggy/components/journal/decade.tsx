"use client";

import { useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import { Flag, GraduationCap, Landmark, MapPinned, TrainFront, type LucideIcon } from "lucide-react";

const FIG_ICONS: LucideIcon[] = [Flag, MapPinned, GraduationCap, Landmark];
import { AnimatePresence, motion } from "motion/react";
import { CONCEPT_NOTE, conceptFigures, pastEditions, previousEdition } from "@/content/ggy";
import { editionPhotos } from "@/content/ggy27";
import { atlas, ROUTE_ISO, stateByIso } from "@/lib/atlas";
import { gsap, MOTION_QUERIES, ScrollTrigger, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { NoteRef } from "../primitives";
import { Head } from "./head";

const [X0, Y0, X1, Y1] = atlas.outlineBounds;

/** A railway between two stations bows gently, alternating sides, as lines laid over land do. */
function track(pts: (readonly [number, number])[]) {
  if (!pts.length) return "";
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) {
    const [ax, ay] = pts[i - 1];
    const [bx, by] = pts[i];
    const dx = bx - ax;
    const dy = by - ay;
    const bow = (i % 2 ? 1 : -1) * 0.22;
    d += ` Q${(ax + dx / 2 - dy * bow).toFixed(1)},${(ay + dy / 2 + dx * bow).toFixed(1)} ${bx},${by}`;
  }
  return d;
}

/** Each edition's states, and the track joining them in the order the brochure prints the route. */
const editions = pastEditions.map((e) => {
  const names = e.route.split(" – ");
  const isos = names.map((n) => ROUTE_ISO[n]).filter(Boolean);
  const pts = isos.map((iso) => stateByIso(iso)).filter((s): s is NonNullable<typeof s> => Boolean(s));
  const ends = pts.map((s) => [s.cx, s.cy] as const);
  // A photograph of a famous place on the route, keyed "2016 Summer" where a year ran twice.
  const photo = editionPhotos[e.season && /Summer|Winter/.test(e.season) ? `${e.year} ${e.season}` : e.year];
  return { ...e, names, isos, d: track(ends), ends, photo };
});
const LAST = editions.length - 1;

/* The map's frames. The whole of India, and for each edition a closer
   frame on its states, in the same proportions, so the map can glide from
   one to the next without changing shape. */
const FULL = [X0 - 20, Y0 - 20, X1 - X0 + 40, Y1 - Y0 + 40] as const;
const ASPECT = FULL[2] / FULL[3];
const frameOf = (isos: string[]) => {
  const bs = isos.map((iso) => stateByIso(iso)!.bounds);
  const [bx0, by0, bx1, by1] = [Math.min(...bs.map((b) => b[0])), Math.min(...bs.map((b) => b[1])), Math.max(...bs.map((b) => b[2])), Math.max(...bs.map((b) => b[3]))];
  const cx = (bx0 + bx1) / 2;
  const cy = (by0 + by1) / 2;
  let w = Math.max((bx1 - bx0) * 1.75, FULL[2] * 0.46);
  let h = Math.max((by1 - by0) * 1.75, FULL[3] * 0.46);
  if (w / h > ASPECT) h = w / ASPECT;
  else w = h * ASPECT;
  w = Math.min(w, FULL[2]);
  h = Math.min(h, FULL[3]);
  // Centred on the edition's states, a little below centre so the year
  // card at the top left stays clear of them.
  return { box: [cx - w / 2, cy - h * 0.44, w, h] as const, s: w / FULL[2] };
};
const FRAMES = editions.map((e) => frameOf(e.isos));
/** Each edition's states, joined: the extent its photograph is laid over. */
const photoBox = (isos: string[]) => {
  const bs = isos.map((iso) => stateByIso(iso)!.bounds);
  const x0 = Math.min(...bs.map((b) => b[0]));
  const y0 = Math.min(...bs.map((b) => b[1]));
  return [x0, y0, Math.max(...bs.map((b) => b[2])) - x0, Math.max(...bs.map((b) => b[3])) - y0] as const;
};

/**
 * A decade on the road. The eight past routes are listed down the left as
 * tickets; the map of India stays beside them. As each year reaches the
 * reader (or is chosen) the map glides in to that edition's states, which
 * fill with a photograph from the route; its route is drawn in and its
 * stations are numbered, keyed to a card that names them.
 * States crossed in earlier editions stay tinted. Historical only: the
 * upcoming edition is never marked here.
 */
export function Decade() {
  const root = useRef<HTMLElement>(null);
  // Without scroll motion (phones, reduced motion) the finished map is shown.
  const [active, setActive] = useState(LAST);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      // The four figures count up once as they arrive.
      mm.add(MOTION_QUERIES.any, () => {
        root.current!.querySelectorAll<HTMLElement>("[data-count]").forEach((el) => {
          // The printed figure is kept on the element, so a second pass
          // never reads a half-counted value back as the target.
          const full = el.dataset.count ?? "";
          const to = parseInt(full, 10);
          const tail = full.replace(/^\d+/, "");
          if (!to) return;
          const n = { v: 0 };
          gsap.to(n, {
            v: to,
            duration: 1.6,
            ease: EASE.enter,
            snap: { v: 1 },
            onUpdate: () => (el.textContent = `${n.v}${tail}`),
            scrollTrigger: { trigger: el, start: "top 88%", once: true },
          });
        });
        return () => root.current?.querySelectorAll<HTMLElement>("[data-count]").forEach((el) => (el.textContent = el.dataset.count ?? ""));
      });
      mm.add(MOTION_QUERIES.desktop, () => {
        setActive(0);
        const rows = gsap.utils.toArray<HTMLElement>("[data-year]");
        const sts = rows.map((row, i) =>
          ScrollTrigger.create({
            trigger: row,
            start: "top 58%",
            end: "bottom 58%",
            onToggle: (self) => self.isActive && setActive(i),
          }),
        );
        return () => {
          sts.forEach((s) => s.kill());
          setActive(LAST);
        };
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  // The map glides to the active edition's frame.
  const svgRef = useRef<SVGSVGElement>(null);
  const first = useRef(true);
  useLayoutEffect(() => {
    const svg = svgRef.current;
    if (!svg) return;
    const vb = FRAMES[active].box.map((v) => v.toFixed(1)).join(" ");
    if (first.current || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      first.current = false;
      svg.setAttribute("viewBox", vb);
      return;
    }
    const tw = gsap.to(svg, { attr: { viewBox: vb }, duration: 1.1, ease: EASE.move });
    return () => {
      tw.kill();
    };
  }, [active]);

  // The active route is drawn in, once, when its year comes up.
  useEffect(() => {
    const el = root.current;
    if (!el || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const rails = el.querySelectorAll(`[data-route="${active}"]`);
    if (!rails.length) return;
    // The year's route is drawn in once; no vehicle runs it.
    const tl = gsap.timeline();
    tl.fromTo(rails, { drawSVG: "0%" }, { drawSVG: "100%", duration: 1.1, ease: "swing" });
    return () => {
      tl.kill();
    };
  }, [active]);

  const visited = new Set(editions.slice(0, active + 1).flatMap((e) => e.isos));
  const now = new Set(editions[active].isos);

  return (
    <section ref={root} id="archive" className="j-sec j-cream" data-nav="dark" data-j-station="archive" data-arch aria-labelledby="archive-title">
      <div className="j-wrap">
        <Head id="archive-title" title="Past editions," em="a decade on the road">
          <p>Every route and figure here belongs to a past edition, not the upcoming one. Routes are reproduced from the 2025 brochure.</p>
        </Head>

        <dl className="x-figs">
          {conceptFigures.map((f, i) => {
            const Icon = FIG_ICONS[i] ?? Flag;
            return (
              <div key={f.label} className="x-figs__card" data-row>
                <span className="x-figs__icon" aria-hidden="true">
                  <Icon strokeWidth={1.5} />
                </span>
                <dd>
                  <span data-count={f.value}>{f.value}</span>
                  {f.note ? <NoteRef id={f.note} /> : null}
                </dd>
                <dt>{f.label}</dt>
              </div>
            );
          })}
        </dl>
        <p className="j-meta j-figs__src">Figures from the {CONCEPT_NOTE}, ahead of the next edition.</p>

        <div className="j-decade x-decade">
          <ol className="j-years x-years">
            {editions.map((e, i) => (
              <li key={e.year + e.route} className="j-year x-year" data-year data-on={i === active ? "" : undefined} data-past={i < active ? "" : undefined}>
                <button type="button" className="x-year__btn" aria-pressed={i === active} onClick={() => setActive(i)}>
                  <span className="x-year__n">{e.year}</span>
                  <span className="x-year__body">
                    <span className="x-year__stops">
                      {e.names.map((n, k) => (
                        <span key={n} className="x-year__stop">
                          {k ? <i aria-hidden="true" /> : null}
                          {n}
                        </span>
                      ))}
                    </span>
                    {e.season ? <span className="x-year__season">{e.season}</span> : null}
                  </span>
                  <TrainFront className="x-year__icon" aria-hidden="true" strokeWidth={1.6} />
                </button>
                {e.year === "2025" ? (
                  <p className="j-meta j-year__facts">
                    {previousEdition.dates}
                    <NoteRef id="dates8" />; {previousEdition.days}
                    <NoteRef id="duration" />; {previousEdition.delegates}; {previousEdition.distance}.
                  </p>
                ) : null}
              </li>
            ))}
          </ol>

          <figure className="j-map x-map">
            <div className="x-map__plate">
              <AnimatePresence initial={false} mode="wait">
                <motion.div
                  key={editions[active].year + active}
                  className="x-map__card"
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -6 }}
                  transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
                >
                  <p className="x-map__card-year">
                    {editions[active].year}
                    {editions[active].season ? <small>{editions[active].season}</small> : null}
                  </p>
                  <ol>
                    {editions[active].names.map((n, i) => (
                      <li key={n}>
                        <i>{i + 1}</i>
                        {n}
                      </li>
                    ))}
                  </ol>
                </motion.div>
              </AnimatePresence>
              <svg
                ref={svgRef}
                viewBox={FULL.join(" ")}
                style={{ "--s": FRAMES[active].s } as CSSProperties}
                role="img"
                aria-label={`Map of India showing the route of the ${editions[active].year} edition: ${editions[active].route}.`}
              >
                <defs>
                  <clipPath id="x-map-clip" clipPathUnits="userSpaceOnUse">
                    {editions[active].isos.map((iso) => (
                      <path key={iso} d={stateByIso(iso)!.d} />
                    ))}
                  </clipPath>
                </defs>
                <g>
                  {atlas.states.map((s) => (
                    <path key={s.iso} d={s.d} vectorEffect="non-scaling-stroke" className={`j-map__state${now.has(s.iso) ? " is-now" : visited.has(s.iso) ? " is-seen" : ""}`} />
                  ))}
                </g>
                {editions[active].photo ? (
                  <g key={`photo-${active}`} className="x-map__fill" clipPath="url(#x-map-clip)">
                    {(() => {
                      const [x, y, w, h] = photoBox(editions[active].isos);
                      return (
                        <>
                          <image href={editions[active].photo.src} x={x} y={y} width={w} height={h} preserveAspectRatio="xMidYMid slice" />
                          <rect x={x} y={y} width={w} height={h} className="x-map__tint" />
                        </>
                      );
                    })()}
                  </g>
                ) : null}
                {editions[active].isos.map((iso) => (
                  <path key={`edge-${iso}`} d={stateByIso(iso)!.d} className="x-map__edge" vectorEffect="non-scaling-stroke" />
                ))}
                <path d={atlas.outline} className="j-map__outline" vectorEffect="non-scaling-stroke" />
                {editions[active].d ? (
                  <g className="x-map__line">
                    <path d={editions[active].d} className="x-map__bed" data-route={active} vectorEffect="non-scaling-stroke" />
                    <path d={editions[active].d} className="x-map__rail" data-route={active} vectorEffect="non-scaling-stroke" />
                  </g>
                ) : null}
                {editions[active].ends.map((p, i) => (
                  <g key={`${active}-${i}`} transform={`translate(${p[0]} ${p[1]})`}>
                    <g className="x-map__station">
                      <circle r="26" className="x-map__pulse" style={{ animationDelay: `${i * 0.35}s` }} />
                      <circle r="16" className="x-map__dot" />
                      <text y="5.5" className="x-map__num">
                        {i + 1}
                      </text>
                    </g>
                  </g>
                ))}
              </svg>
              <ul className="x-map__legend" aria-hidden="true">
                <li>
                  <i className="is-now" /> Route of {editions[active].year}
                </li>
                <li>
                  <i className="is-fill" /> Its states
                </li>
                <li>
                  <i className="is-seen" /> Crossed in earlier editions
                </li>
              </ul>
            </div>
            <figcaption className="j-meta">
              Tracks join the states in the order the brochure prints each route; they are not the roads taken. Photographs: a famous place on each route. Boundaries: Natural Earth, India point of view.
            </figcaption>
          </figure>
        </div>
      </div>
    </section>
  );
}
