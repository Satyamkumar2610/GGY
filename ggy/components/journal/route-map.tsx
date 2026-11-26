import { project, stateByIso, unionBox } from "@/lib/atlas";
import { joined, type Pt } from "@/lib/route";

type Side = "r" | "l" | "t" | "b";
type Place = { name: string; lon: number; lat: number; side?: Side };

/**
 * A small map for a route read beside text: the states it crosses, the line
 * through its places (`data-route-line`, for a parent to draw with the
 * scroll) and a stop at each place, the one in hand marked. One drawing,
 * used wherever a route is told day by day or stop by stop.
 *
 * Strokes are set in the map's own units (it is drawn about 30rem wide), so
 * a drawn line's length and its dash agree.
 */
export function RouteMap({ isos, places, active, label }: { isos: readonly string[]; places: Place[]; active: number; label: string }) {
  const [x0, y0, x1, y1] = unionBox(isos);
  const pad = (x1 - x0) * 0.06;
  const vb = [x0 - pad, y0 - pad, x1 - x0 + pad * 2, y1 - y0 + pad * 2];
  const unit = vb[2] / 480;
  const pts = places.map((p) => project(p.lon, p.lat) as Pt);
  // A place visited twice (Lucknow) is drawn once.
  const seen = new Map<string, { pt: Pt; side: Side }>();
  places.forEach((p, i) => seen.set(p.name, { pt: pts[i], side: p.side ?? "r" }));
  const current = places[active]?.name;

  return (
    <svg className="x-routemap" viewBox={vb.join(" ")} role="img" aria-label={label}>
      {isos.map((iso) => (
        <path key={iso} d={stateByIso(iso)!.d} className="x-routemap__state" style={{ strokeWidth: unit * 1.1 }} />
      ))}
      <path d={joined(pts)} className="x-routemap__line" data-route-line style={{ strokeWidth: unit * 2.6 }} />
      {[...seen].map(([name, { pt: [cx, cy], side }]) => {
        // The label sits on its side of the stop, clear of its neighbours.
        const at = { r: [11, 4.5, "start"], l: [-11, 4.5, "end"], t: [0, -11, "middle"], b: [0, 20, "middle"] }[side] as [number, number, "start" | "end" | "middle"];
        return (
          <g key={name} className={`x-routemap__place${name === current ? " is-on" : ""}`}>
            <circle cx={cx} cy={cy} r={unit * (name === current ? 7 : 4.5)} style={{ strokeWidth: unit * 1.6 }} />
            <text x={cx + unit * at[0]} y={cy + unit * at[1]} textAnchor={at[2]} style={{ fontSize: unit * 14 }}>
              {name}
            </text>
          </g>
        );
      })}
    </svg>
  );
}
