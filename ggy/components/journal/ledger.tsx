"use client";

import { useEffect, useRef, useState } from "react";
import { NotebookPen } from "lucide-react";
import { CONCEPT_NOTE, itinerary8, previousEdition } from "@/content/ggy";
import { project } from "@/lib/atlas";
import { gsap, MOTION_QUERIES, ScrollTrigger, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { NoteRef } from "../primitives";
import { Head } from "./head";
import { RouteMap } from "./route-map";

/** Where each day's city lies (public coordinates), for the route map. */
const AT: Record<string, [number, number, "r" | "l" | "t" | "b"]> = {
  Sonipat: [77.02, 28.99, "r"],
  Delhi: [77.21, 28.61, "r"],
  Lucknow: [80.95, 26.85, "l"],
  Prayagraj: [81.85, 25.44, "l"],
  Varanasi: [82.97, 25.32, "b"],
  Ayodhya: [82.2, 26.8, "t"],
  Deoria: [83.78, 26.5, "r"],
};
const PLACES = itinerary8.map((d) => ({ name: d.city, lon: AT[d.city][0], lat: AT[d.city][1], side: AT[d.city][2] }));

/** How far along the drawn route each day's city lies (0 to 1), by the hops between them. */
const ALONG = (() => {
  const p = PLACES.map((x) => project(x.lon, x.lat));
  const hops = p.slice(1).map((q, i) => Math.hypot(q[0] - p[i][0], q[1] - p[i][1]));
  const total = hops.reduce((a, b) => a + b, 0) || 1;
  let run = 0;
  return [0, ...hops.map((h) => (run += h) / total)];
})();

/**
 * The 8th edition, day by day, from the concept note: a route map pinned
 * beside the reading column, and the nine days set as an itinerary under it.
 * As each day reaches the middle of the screen its city is marked and the
 * line is drawn on to it, along the real road, never a straight rail.
 */
export function Ledger() {
  const root = useRef<HTMLElement>(null);
  const [active, setActive] = useState(0);
  const facts: [string, string][] = [
    ["Route", previousEdition.route],
    ["Delegates", previousEdition.delegates],
    ["Distance", previousEdition.distance],
    ["Yatra leader", previousEdition.yatraLeader],
  ];

  // Only a change of day sets state; the scroll itself writes nothing.
  useGSAP(
    () => {
      gsap.utils.toArray<HTMLElement>("[data-day]").forEach((el) => {
        const i = Number(el.dataset.day);
        ScrollTrigger.create({ trigger: el, start: "top 55%", end: "bottom 55%", onToggle: (self) => self.isActive && setActive(i) });
      });
    },
    { scope: root },
  );

  // The line is drawn on to the day in hand (set, not drawn, the first time).
  const first = useRef(true);
  useEffect(() => {
    const line = root.current?.querySelector("[data-route-line]");
    if (!line) return;
    const to = `0% ${(ALONG[active] * 100).toFixed(2)}%`;
    if (first.current || !window.matchMedia(MOTION_QUERIES.any).matches) {
      first.current = false;
      gsap.set(line, { drawSVG: to });
      return;
    }
    const tw = gsap.to(line, { drawSVG: to, duration: 0.9, ease: EASE.move, overwrite: true });
    return () => {
      tw.kill();
    };
  }, [active]);

  return (
    <section ref={root} id="itinerary" className="j-sec j-paper x-trip" data-nav="dark" data-j-station="itinerary" data-arch aria-labelledby="itinerary-title">
      <div className="j-wrap">
        <Head id="itinerary-title" title="Nine days" em="on the road">
          <p>
            The itinerary of the 8th edition, 23 to 31 March, as printed in the {CONCEPT_NOTE}.
            <NoteRef id="dates8" />
          </p>
        </Head>

        <dl className="x-trip__facts">
          {facts.map(([t, v]) => (
            <div key={t}>
              <dt>{t}</dt>
              <dd>{v}</dd>
            </div>
          ))}
        </dl>
      </div>

      <div className="j-wrap x-trip__grid">
        <div className="x-trip__map">
          <RouteMap isos={["IN-HR", "IN-DL", "IN-UP"]} places={PLACES} active={active} label="The route of the 8th edition: Sonipat, Delhi, Lucknow, Prayagraj, Varanasi, Ayodhya, Deoria and back to Lucknow." />
          <p className="x-trip__now" aria-live="polite">
            Day {itinerary8[active].day} · {itinerary8[active].city}
          </p>
        </div>

        <ol className="x-trip__days">
          {itinerary8.map((d, i) => (
            <li key={d.day} className={`x-day${i === active ? " is-on" : ""}`} data-day={i}>
              <p className="x-day__n" aria-hidden="true">
                {d.day}
              </p>
              <div className="x-day__text">
                <p className="x-day__date">
                  Day {d.day} · {d.date}
                </p>
                <h3 className="x-day__city">{d.city}</h3>
                <ul className="x-day__agenda">
                  {d.agenda.map((a) => (
                    <li key={a}>{a}</li>
                  ))}
                </ul>
                {d.field ? (
                  <aside className="x-day__field">
                    <p className="x-day__field-k">
                      <NotebookPen aria-hidden="true" strokeWidth={1.6} /> Field note
                    </p>
                    <h4>{d.field.title}</h4>
                    <p>{d.field.text}</p>
                  </aside>
                ) : null}
              </div>
            </li>
          ))}
        </ol>
      </div>
    </section>
  );
}
