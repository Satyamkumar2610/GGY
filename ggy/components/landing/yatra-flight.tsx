"use client";

import { useCallback, useEffect, useLayoutEffect, useRef, useState, type CSSProperties } from "react";
import { scrollToElement } from "@/lib/scroll";
import { atlas, atLeast, fit, lerpCamera, project, stateByIso, unionBox, type Box, type Camera } from "@/lib/atlas";
import { gsap, MOTION_QUERIES, ScrollTrigger, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { journeyPlaces } from "@/content/ggy27";
import { upcoming } from "@/content/ggy";
import { ArrowRight } from "lucide-react";
import { STATE_TEXTURE } from "@/components/atlas/atlas-map";
import { hops, joined, type Pt } from "@/lib/route";

const ORDER = ["IN-GJ", "IN-MH", "IN-GA"] as const;
type Iso = (typeof ORDER)[number];
const STATE_NAME: Record<Iso, string> = { "IN-GJ": "Gujarat", "IN-MH": "Maharashtra", "IN-GA": "Goa" };

/** The tentative places, in order of travel. */
const PLACES = journeyPlaces.map((p, i) => ({ ...p, i, si: ORDER.indexOf(p.iso), pt: project(p.lon, p.lat) as Pt }));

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

const STEPS = [...STATES.map((s) => s.name), "All three"];
const ALL = STATES.length;

/** The whole route as one line, and each hop on its own (measured for the scroll). */
const ROUTE_D = joined(PLACES.map((p) => p.pt));
const HOPS = hops(PLACES.map((p) => p.pt));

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
const STATE_BOX = STATES.map(({ places }) => {
  const xs = places.map((p) => p.pt[0]);
  const ys = places.map((p) => p.pt[1]);
  const b: Box = [Math.min(...xs) - DEG * 1.1, Math.min(...ys) - DEG * 0.45, Math.max(...xs) + DEG * 1.1, Math.max(...ys) + DEG * 0.45];
  return atLeast(b, DEG * 1.2);
});
const context = atlas.states.filter((s) => !ORDER.includes(s.iso as Iso));
const VIEWBOX = OVERVIEW.map((v, i) => (i < 2 ? v : v - OVERVIEW[i - 2])).join(" ");

/** A state's photograph, cut to the state's own shape. */
function StatePrint({ s }: { s: (typeof STATES)[number] }) {
  const [x0, y0, x1, y1] = s.geo.bounds;
  const p = (x1 - x0) * 0.04;
  const id = `x-coast-clip-${s.iso}`;
  return (
    <svg className="x-coast__print" viewBox={`${x0 - p} ${y0 - p} ${x1 - x0 + 2 * p} ${y1 - y0 + 2 * p}`} aria-hidden="true" data-coast-print>
      <defs>
        <clipPath id={id}>
          <path d={s.geo.d} />
        </clipPath>
      </defs>
      <g clipPath={`url(#${id})`}>
        <image data-coast-img href={STATE_TEXTURE[s.iso]} x={x0 - p} y={y0 - p} width={x1 - x0 + 2 * p} height={y1 - y0 + 2 * p} preserveAspectRatio="xMidYMid slice" />
      </g>
      <path className="x-coast__print-edge" data-coast-edge d={s.geo.d} vectorEffect="non-scaling-stroke" />
    </svg>
  );
}

/**
 * The journey, read as a walk down the coast.
 *
 * The map is pinned beside the reading column and drawn only in line: the
 * three states on the paper, the planned route as a faint thread. As the
 * reader goes down the stops, the route is drawn in crimson behind them,
 * a marker riding its leading edge, and each place it reaches is filled
 * in; the map flies in to the state being read. Each state opens with its
 * photograph cut to the state's own shape, its name in its own script, and
 * the stops set as plain type.
 *
 * The scroll writes only the line's length and the marker's position, from
 * numbers measured when the page lays out: no layout reads per frame.
 */
export function YatraFlight() {
  const root = useRef<HTMLElement>(null);
  const mapRef = useRef<HTMLDivElement>(null);
  const [active, setActive] = useState(0);
  const activeRef = useRef(active);
  const cam = useRef<Camera | null>(null);
  const frames = useRef<{ C0: Camera; CS: Camera[] } | null>(null);
  /** How far along the route the reader is, in atlas units. */
  const along = useRef(0);

  /** Writes the camera and the route's progress to the map. No layout reads. */
  const apply = useCallback((c: Camera) => {
    cam.current = c;
    const el = mapRef.current;
    if (!el) return;
    el.querySelector<SVGGElement>("[data-cam]")?.setAttribute("transform", `translate(${c.x.toFixed(2)} ${c.y.toFixed(2)}) scale(${c.k.toFixed(5)})`);
    const line = el.querySelector<SVGPathElement>("[data-travelled]");
    if (line) line.setAttribute("stroke-width", (2.4 / c.k).toFixed(4));
    el.querySelectorAll<HTMLElement>("[data-pin]").forEach((pin) => {
      const p = PLACES[Number(pin.dataset.pin)].pt;
      pin.style.transform = `translate3d(${(p[0] * c.k + c.x).toFixed(1)}px, ${(p[1] * c.k + c.y).toFixed(1)}px, 0)`;
    });
    const head = el.querySelector<HTMLElement>("[data-head]");
    if (line && head) {
      const pt = line.getPointAtLength(along.current);
      head.style.transform = `translate3d(${(pt.x * c.k + c.x).toFixed(1)}px, ${(pt.y * c.k + c.y).toFixed(1)}px, 0)`;
    }
  }, []);

  const target = (i: number) => {
    const f = frames.current!;
    return i === ALL ? f.C0 : f.CS[i];
  };

  useLayoutEffect(() => {
    const el = mapRef.current!;
    const svg = el.querySelector("svg")!;
    svg.removeAttribute("viewBox");
    const measure = () => {
      const W = el.clientWidth;
      const H = el.clientHeight;
      const f: Box = W < 640 ? [W * 0.1, H * 0.1, W * 0.9, H * 0.9] : [W * 0.08, H * 0.08, W * 0.92, H * 0.92];
      frames.current = { C0: fit(OVERVIEW, f), CS: STATE_BOX.map((b) => fit(b, f)) };
    };
    measure();
    apply(target(activeRef.current));
    const ro = new ResizeObserver(() => {
      measure();
      apply(target(activeRef.current));
    });
    ro.observe(el);
    return () => ro.disconnect();
     
  }, [apply]);

  // On a change of state the camera flies from wherever it is to the new frame.
  useEffect(() => {
    activeRef.current = active;
    if (!frames.current || !cam.current) return;
    const from = { ...cam.current };
    const to = target(active);
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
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

  useGSAP(
    () => {
      const el = root.current!;
      // Each state takes the map as it crosses the middle of the screen.
      gsap.utils.toArray<HTMLElement>("[data-step]").forEach((s) => {
        const i = Number(s.dataset.step);
        ScrollTrigger.create({ trigger: s, start: "top 55%", end: "bottom 55%", onToggle: (self) => self.isActive && setActive(i) });
      });

      /* ---- The route is drawn as the stops are read ------------------ */
      const line = el.querySelector<SVGPathElement>("[data-travelled]")!;
      const total = line.getTotalLength();
      // Length of the route up to each place, from the hops measured on their own.
      const marks = [0];
      el.querySelectorAll<SVGPathElement>("[data-hop]").forEach((h, k) => marks.push(marks[k] + h.getTotalLength()));
      const rows = gsap.utils.toArray<HTMLElement>("[data-place-row]");
      const pins = gsap.utils.toArray<HTMLElement>("[data-pin]");
      let ys: number[] = [];
      let reached = -1;

      const draw = (len: number) => {
        along.current = len;
        line.style.strokeDasharray = `${len.toFixed(2)} ${(total + 1).toFixed(2)}`;
        let r = -1;
        marks.forEach((m, i) => len >= m - 0.5 && (r = i));
        if (r !== reached) {
          reached = r;
          pins.forEach((p, i) => p.classList.toggle("is-reached", i <= r));
        }
        if (cam.current) apply(cam.current);
      };
      const measure = () => {
        ys = rows.map((r) => r.getBoundingClientRect().top + window.scrollY + r.offsetHeight * 0.3);
      };
      const update = () => {
        const y = window.scrollY + window.innerHeight * 0.55;
        if (!ys.length || y <= ys[0]) return draw(0);
        if (y >= ys[ys.length - 1]) return draw(total);
        let i = 0;
        while (i < ys.length - 2 && y >= ys[i + 1]) i++;
        const f = (y - ys[i]) / (ys[i + 1] - ys[i]);
        draw(marks[i] + (marks[i + 1] - marks[i]) * gsap.utils.clamp(0, 1, f));
      };

      const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (still) {
        draw(total);
        return;
      }
      measure();
      update();
      const st = ScrollTrigger.create({
        trigger: el,
        start: "top bottom",
        end: "bottom top",
        onRefresh: () => {
          measure();
          update();
        },
        onUpdate: update,
      });

      // Each state's print: its outline draws, then the photograph settles in it.
      const mm = gsap.matchMedia();
      mm.add(MOTION_QUERIES.any, () => {
        gsap.utils.toArray<SVGSVGElement>("[data-coast-print]").forEach((p) => {
          const tl = gsap.timeline({ scrollTrigger: { trigger: p, start: "top 82%", once: true } });
          tl.from(p.querySelector("[data-coast-edge]"), { drawSVG: "0%", duration: 1.4, ease: EASE.move }).from(
            p.querySelector("[data-coast-img]"),
            { autoAlpha: 0, scale: 1.12, transformOrigin: "50% 50%", duration: 1.1, ease: EASE.enter },
            0.35,
          );
        });
      });
      return () => {
        st.kill();
        mm.revert();
      };
    },
    { scope: root },
  );

  const go = (i: number) => {
    const el = root.current?.querySelector<HTMLElement>(`[data-step="${i}"]`);
    if (el) scrollToElement(el);
  };

  return (
    <section ref={root} id="journey" className="lp-route x-coast" data-nav="dark" data-j-station="journey" data-view={active === ALL ? "all" : "state"} aria-labelledby="lp-route-title">
      <div className="lp-route__wrap">
        <header className="lp-route__head">
          <h2 id="lp-route-title" className="lp-h2">
            Three states, <em>one</em> journey
          </h2>
          <p>The tentative places, as planned so far. Dates, stops and the order of travel are still to be confirmed.</p>
        </header>

        <div className="lp-route__grid">
          <div className="lp-route__stick">
            <div ref={mapRef} className="lp-route__map x-coast__map">
              <svg viewBox={VIEWBOX} preserveAspectRatio="xMidYMid meet" aria-hidden="true">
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
                  {STATES.map((s) => (
                    <path key={s.iso} className={`x-coast__state${active === ALL || active === s.si ? " is-on" : ""}`} d={s.geo.d} vectorEffect="non-scaling-stroke" />
                  ))}
                  {/* The planned route, faint; the travelled part is drawn over it. */}
                  <path className="x-coast__thread" d={ROUTE_D} vectorEffect="non-scaling-stroke" />
                  <path className="x-coast__travelled" data-travelled d={ROUTE_D} />
                  {HOPS.map((d, k) => (
                    <path key={k} d={d} data-hop className="x-coast__measure" />
                  ))}
                </g>
              </svg>

              <div className="x-coast__overlay" aria-hidden="true">
                {PLACES.map((pl) => (
                  <div key={pl.name} data-pin={pl.i} className={`x-coast__pin is-${pl.side}${active === pl.si || active === ALL ? " is-shown" : ""}`}>
                    <i />
                    <span>{pl.name}</span>
                  </div>
                ))}
                <div className="x-coast__head" data-head>
                  <i />
                </div>
              </div>
            </div>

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
            {STATES.map((s) => (
              <section key={s.iso} className="lp-route__block x-coast__block" data-step={s.si} aria-labelledby={`lp-route-${s.iso}`}>
                <header className="x-coast__plate">
                  <StatePrint s={s} />
                  <div className="x-coast__names">
                    {s.native ? (
                      <p className="lp-route__native" lang={s.native.lang} aria-hidden="true">
                        {s.native.text}
                      </p>
                    ) : null}
                    <h3 id={`lp-route-${s.iso}`} className="lp-route__name">
                      {s.name}
                    </h3>
                    {s.indicative ? <p className="x-coast__note">Indicative, to be confirmed</p> : null}
                  </div>
                </header>
                <ol className="x-coast__places">
                  {s.places.map((pl) => (
                    <li key={pl.name} data-place-row style={{ "--k": pl.i } as CSSProperties}>
                      <h4>{pl.name}</h4>
                      <p>
                        {pl.stops.map((st, k) => (
                          <span key={st.name}>
                            {k > 0 ? <i aria-hidden="true"> · </i> : null}
                            {st.name}
                            {st.note ? <em> ({st.note})</em> : null}
                          </span>
                        ))}
                      </p>
                    </li>
                  ))}
                </ol>
              </section>
            ))}

            <section className="lp-route__block x-coast__block is-all" data-step={ALL} aria-labelledby="lp-route-all">
              <h3 id="lp-route-all" className="lp-route__name">
                One coast, three states
              </h3>
              <p className="x-coast__sum">
                {STATES.map((s) => (
                  <button key={s.iso} type="button" onClick={() => go(s.si)}>
                    <b>{s.name}</b>
                    <span>{s.places.map((p) => p.name).join(" · ")}</span>
                  </button>
                ))}
              </p>
              <a href="#connect" className="lp-route__cta">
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
