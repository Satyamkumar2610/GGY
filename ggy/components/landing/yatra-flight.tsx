"use client";

import { useCallback, useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import { scrollToElement } from "@/lib/scroll";
import { atlas, atLeast, fit, lerpCamera, project, stateByIso, unionBox, type Box, type Camera } from "@/lib/atlas";
import { gsap, ScrollTrigger, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { journeyPlaces } from "@/content/ggy27";
import { upcoming } from "@/content/ggy";
import { ArrowRight, Moon } from "lucide-react";
import { STATE_TEXTURE } from "@/components/atlas/atlas-map";

import { hops, type Pt } from "@/lib/route";

const ORDER = ["IN-GJ", "IN-MH", "IN-GA"] as const;
type Iso = (typeof ORDER)[number];
const STATE_NAME: Record<Iso, string> = { "IN-GJ": "Gujarat", "IN-MH": "Maharashtra", "IN-GA": "Goa" };

/** The tentative places, in order of travel, numbered within their state. */
const PLACES = journeyPlaces.map((p, i) => {
  const si = ORDER.indexOf(p.iso);
  const n = journeyPlaces.slice(0, i).filter((q) => q.iso === p.iso).length + 1;
  return { ...p, i, n, si, pt: project(p.lon, p.lat) as Pt };
});

/** Each state's name in its own script (content/ggy.ts; to be reviewed by a native speaker before launch). */
const NATIVE = Object.fromEntries(upcoming.states.map((s) => [s.name, { text: s.native, lang: s.lang }]));

const STATES = ORDER.map((iso, si) => ({
  iso,
  si,
  name: STATE_NAME[iso],
  native: NATIVE[STATE_NAME[iso]],
  geo: stateByIso(iso)!,
  places: PLACES.filter((p) => p.iso === iso),
  indicative: PLACES.some((p) => p.iso === iso && p.indicative),
}));

/** The steps of the reading: each state, then the whole route. */
const STEPS = [...STATES.map((s) => s.name), "All three"];
const ALL = STATES.length;

const HOPS = hops(PLACES.map((p) => p.pt)).map((d, k) => ({ d, k, si: PLACES[k].si === PLACES[k + 1].si ? PLACES[k].si : -1 }));

const grow = (b: Box | number[], f: number): Box => {
  const cx = (b[0] + b[2]) / 2;
  const cy = (b[1] + b[3]) / 2;
  const w = ((b[2] - b[0]) * f) / 2;
  const h = ((b[3] - b[1]) * f) / 2;
  return [cx - w, cy - h, cx + w, cy + h];
};

/** Atlas units in one degree of latitude, here on the western coast. */
const DEG = Math.abs(project(73, 16)[1] - project(73, 17)[1]);
const OVERVIEW = grow(unionBox(ORDER), 1.08);
/** Each state's frame: its places, with room beside them for the labels. */
const STATE_BOX = STATES.map(({ places }) => {
  const xs = places.map((p) => p.pt[0]);
  const ys = places.map((p) => p.pt[1]);
  const b: Box = [Math.min(...xs) - DEG * 0.95, Math.min(...ys) - DEG * 0.35, Math.max(...xs) + DEG * 0.95, Math.max(...ys) + DEG * 0.35];
  return atLeast(b, DEG * 0.8);
});

const context = atlas.states.filter((s) => !ORDER.includes(s.iso as Iso));
const VIEWBOX = OVERVIEW.map((v, i) => (i < 2 ? v : v - OVERVIEW[i - 2])).join(" ");

/** Screen offsets for the state names in the whole-route view. */
const NAME_SHIFT: [number, number][] = [
  [-44, -14],
  [24, 0],
  [26, 0],
];

/**
 * The journey, read as a walk down the coast. The map is pinned beside the
 * text; the states follow one another in the reading column (each headed by
 * its name in its own script, its places and stops listed under it), and as
 * each reaches the middle of the screen the map flies in to it and lights
 * its stretch of the route. The walk ends on the whole route. Nothing is
 * hidden behind a tab: everything is on the page, in order of travel.
 */
export function YatraFlight() {
  const root = useRef<HTMLElement>(null);
  const mapRef = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);
  const [hot, setHot] = useState<number | null>(null);
  const activeRef = useRef(active);
  const cam = useRef<Camera | null>(null);
  const frames = useRef<{ C0: Camera; CS: Camera[] } | null>(null);

  /** Writes a camera to the map and moves the pins with it. No layout reads. */
  const apply = useCallback((c: Camera) => {
    cam.current = c;
    const el = mapRef.current;
    if (!el) return;
    el.querySelector<SVGGElement>("[data-cam]")?.setAttribute("transform", `translate(${c.x.toFixed(2)} ${c.y.toFixed(2)}) scale(${c.k.toFixed(5)})`);
    el.querySelectorAll<HTMLElement>("[data-pin]").forEach((pin) => {
      const p = PLACES[Number(pin.dataset.pin)].pt;
      pin.style.transform = `translate3d(${(p[0] * c.k + c.x).toFixed(1)}px, ${(p[1] * c.k + c.y).toFixed(1)}px, 0)`;
    });
    // State names sit on their photographs, clear of the route; Goa's is
    // set beside its small state, on the open ground.
    el.querySelectorAll<HTMLElement>("[data-name]").forEach((n) => {
      const i = Number(n.dataset.name);
      const g = STATES[i].geo;
      const [dx, dy] = NAME_SHIFT[i];
      n.style.transform = `translate3d(${(g.cx * c.k + c.x + dx).toFixed(1)}px, ${(g.cy * c.k + c.y + dy).toFixed(1)}px, 0)`;
    });
  }, []);

  const target = (i: number) => {
    const f = frames.current!;
    return i === ALL ? f.C0 : f.CS[i];
  };

  // Frames are measured from the map box, on mount and on resize.
  useLayoutEffect(() => {
    const el = mapRef.current!;
    const svg = el.querySelector("svg")!;
    svg.removeAttribute("viewBox");
    const measure = () => {
      const W = el.clientWidth;
      const H = el.clientHeight;
      const small = W < 640;
      const f: Box = small ? [W * 0.08, H * 0.08, W * 0.92, H * 0.92] : [W * 0.06, H * 0.09, W * 0.94, H * 0.91];
      frames.current = { C0: fit(OVERVIEW, f), CS: STATE_BOX.map((b) => fit(b, f)) };
    };
    measure();
    apply(target(active));
    const ro = new ResizeObserver(() => {
      measure();
      apply(target(activeRef.current));
    });
    ro.observe(el);
    return () => ro.disconnect();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [apply]);

  // On a change of tab the camera flies from wherever it is to the new frame.
  useEffect(() => {
    activeRef.current = active;
    if (!frames.current || !cam.current) return;
    const from = { ...cam.current };
    const to = target(active);
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still) {
      apply(to);
      return;
    }
    const el = mapRef.current!;
    const W = el.clientWidth;
    const H = el.clientHeight;
    const p = { t: 0 };
    const tw = gsap.to(p, { t: 1, duration: 1.15, ease: EASE.move, onUpdate: () => apply(lerpCamera(from, to, p.t, W / 2, H / 2)) });
    return () => {
      tw.kill();
    };
  }, [active, apply]);

  // Each step takes the map as it crosses the middle of the screen. Only a
  // change of step sets state; the scroll itself writes nothing.
  useGSAP(
    () => {
      const steps = gsap.utils.toArray<HTMLElement>("[data-step]");
      steps.forEach((el) => {
        const i = Number(el.dataset.step);
        ScrollTrigger.create({
          trigger: el,
          start: "top 55%",
          end: "bottom 55%",
          onToggle: (self) => self.isActive && setActive(i),
        });
      });
    },
    { scope: root },
  );

  const go = (i: number) => {
    const el = root.current?.querySelector<HTMLElement>(`[data-step="${i}"]`);
    if (el) scrollToElement(el);
  };


  return (
    <section ref={root} id="journey" className="lp-route" data-nav="dark" data-j-station="journey" data-view={active === ALL ? "all" : "state"} aria-labelledby="lp-route-title">
      <div className="lp-route__wrap">
        <header className="lp-route__head">
          <h2 id="lp-route-title" className="lp-h2">
            Three states, <em>one</em> journey
          </h2>
          <p>The tentative places, as planned so far. Dates, stops and the order of travel are still to be confirmed.</p>
        </header>

        <div className="lp-route__grid">
          <div className="lp-route__stick">
            <div ref={mapRef} className="lp-route__map">
              <svg viewBox={VIEWBOX} preserveAspectRatio="xMidYMid meet" aria-hidden="true">
                <defs>
                  {STATES.map((s) => (
                    <clipPath key={s.iso} id={`lp-clip-${s.iso}`} clipPathUnits="userSpaceOnUse">
                      <path d={s.geo.d} />
                    </clipPath>
                  ))}
                </defs>
                <g data-cam>
                  <g className="lp-map__neighbours">
                    {atlas.neighbours.map((n) => (
                      <path key={n.id} d={n.d} vectorEffect="non-scaling-stroke" />
                    ))}
                  </g>
                  <g className="lp-map__states">
                    {context.map((s) => (
                      <path key={s.iso} d={s.d} vectorEffect="non-scaling-stroke" />
                    ))}
                  </g>
                  <path className="lp-map__nation" d={atlas.outline} vectorEffect="non-scaling-stroke" />
                  {STATES.map((s) => {
                    const [x0, y0, x1, y1] = s.geo.bounds;
                    const on = active === ALL || active === s.si;
                    return (
                      <g key={s.iso} className={`lp-map__focus${on ? " is-on" : ""}`}>
                        <path className="lp-map__base" d={s.geo.d} vectorEffect="non-scaling-stroke" />
                        {/* Only the state in hand carries its photograph, in true colour. */}
                        {on ? (
                          <g className="lp-map__lit" clipPath={`url(#lp-clip-${s.iso})`}>
                            <image href={STATE_TEXTURE[s.iso]} x={x0} y={y0} width={x1 - x0} height={y1 - y0} preserveAspectRatio="xMidYMid slice" />
                          </g>
                        ) : null}
                        <path className="lp-map__edge" d={s.geo.d} vectorEffect="non-scaling-stroke" />
                      </g>
                    );
                  })}
                  {HOPS.map((h) => (
                    <path key={`c${h.k}`} className="lp-route__case" d={h.d} vectorEffect="non-scaling-stroke" />
                  ))}
                  {/* The route lights up to the state in hand, and stays lit behind it. */}
                  {HOPS.map((h) => (
                    <path key={`h${h.k}`} className={`lp-route__hop${active === ALL || (h.si === -1 ? PLACES[h.k].si < active : h.si <= active) ? " is-on" : ""}`} d={h.d} vectorEffect="non-scaling-stroke" />
                  ))}
                </g>
              </svg>

              <div className="lp-route__overlay" aria-hidden="true">
                {STATES.map((s) => (
                  <div key={s.iso} data-name={s.si} className={`lp-route__state${s.iso === "IN-GA" ? " is-outside" : ""}`}>
                    <span>{s.name}</span>
                  </div>
                ))}
                {PLACES.map((pl) => {
                  const on = active === pl.si;
                  return (
                    <div
                      key={pl.name}
                      data-pin={pl.i}
                      className={`lp-route__pin is-${pl.side}${on ? " is-on" : ""}${hot === pl.i ? " is-hot" : ""}`}
                      style={{ "--d": `${0.35 + pl.n * 0.08}s` } as CSSProperties}
                    >
                      <i>{on ? pl.n : null}</i>
                      <span>{pl.name}</span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Where the reader is: the steps, each a link to its place in the column. */}
            <nav className="lp-route__steps" aria-label="The route, state by state">
              <ol>
                {STEPS.map((t, i) => (
                  <li key={t}>
                    <button type="button" aria-current={active === i ? "step" : undefined} onClick={() => go(i)}>
                      {t}
                    </button>
                  </li>
                ))}
              </ol>
            </nav>
          </div>

          <div className="lp-route__read">
            {STATES.map((view) => (
              <section key={view.iso} className="lp-route__block" data-step={view.si} aria-labelledby={`lp-route-${view.iso}`}>
                <header className="lp-route__plate">
                  {view.native ? (
                    <p className="lp-route__native" lang={view.native.lang} aria-hidden="true">
                      {view.native.text}
                    </p>
                  ) : null}
                  <h3 id={`lp-route-${view.iso}`} className="lp-route__name">
                    {view.name}
                  </h3>
                  <p className="lp-route__kicker">
                    {view.indicative ? <b>Indicative stops, to be confirmed</b> : view.si === 1 ? "Proposed plan, dates tentative" : "Stops given by the GGY team"}
                  </p>
                </header>
                <ol className="lp-route__places">
                  {view.places.map((pl) => (
                    <li key={pl.name} onPointerEnter={() => setHot(pl.i)} onPointerLeave={() => setHot(null)} style={{ "--k": pl.n } as CSSProperties}>
                      <span className="lp-route__n" aria-hidden="true">
                        {pl.n}
                      </span>
                      <div>
                        <h4>{pl.name}</h4>
                        <ul>
                          {pl.stops.map((st) => (
                            <li key={st.name}>
                              {st.name}
                              {st.note ? <small>{st.note}</small> : null}
                              {st.night ? (
                                <em>
                                  <Moon aria-hidden="true" strokeWidth={1.8} />
                                  Night stay
                                </em>
                              ) : null}
                            </li>
                          ))}
                        </ul>
                      </div>
                    </li>
                  ))}
                </ol>
              </section>
            ))}

            <section className="lp-route__block is-all" data-step={ALL} aria-labelledby="lp-route-all">
              <header className="lp-route__plate">
                <p className="lp-route__native is-three" aria-hidden="true">
                  {STATES.map((s) =>
                    s.native ? (
                      <span key={s.iso} lang={s.native.lang}>
                        {s.native.text}
                      </span>
                    ) : null,
                  )}
                </p>
                <h3 id="lp-route-all" className="lp-route__name">
                  One coast, three states
                </h3>
                <p className="lp-route__kicker">1000+ km, in order of travel</p>
              </header>
              <ol className="lp-route__summary">
                {STATES.map((s) => (
                  <li key={s.iso} style={{ "--k": s.si + 1 } as CSSProperties}>
                    <button type="button" onClick={() => go(s.si)}>
                      <b>{s.name}</b>
                      <span>{s.places.map((p) => p.name).join(" · ")}</span>
                      {s.indicative ? <small>Indicative</small> : null}
                    </button>
                  </li>
                ))}
              </ol>
              <a href="/admissions#connect" className="lp-route__cta">
                Ask the GGY team about the route
                <ArrowRight aria-hidden="true" strokeWidth={1.8} />
              </a>
            </section>
          </div>
        </div>
      </div>
    </section>
  );
}
