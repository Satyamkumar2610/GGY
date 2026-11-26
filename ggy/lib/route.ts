import { project } from "@/lib/atlas";
import { journeyPlaces } from "@/content/ggy27";

export type Pt = [number, number];

/**
 * One cubic Bézier per hop, Catmull-Rom through the places. Each control arm
 * is held to a share of its own hop, so a short hop beside a long one cannot
 * loop.
 */
export function hops(p: Pt[]): string[] {
  const arm = (from: Pt, v: Pt, len: number): Pt => {
    const m = Math.hypot(v[0], v[1]);
    const k = m > len * 0.38 ? (len * 0.38) / m : 1;
    return [from[0] + v[0] * k, from[1] + v[1] * k];
  };
  return p.slice(0, -1).map((b, i) => {
    const a = p[Math.max(i - 1, 0)];
    const c = p[i + 1];
    const e = p[Math.min(i + 2, p.length - 1)];
    const len = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const c1 = arm(b, [(c[0] - a[0]) / 6, (c[1] - a[1]) / 6], len);
    const c2 = arm(c, [-(e[0] - b[0]) / 6, -(e[1] - b[1]) / 6], len);
    return `M${b[0]},${b[1]} C${c1[0].toFixed(2)},${c1[1].toFixed(2)} ${c2[0].toFixed(2)},${c2[1].toFixed(2)} ${c[0]},${c[1]}`;
  });
}

/** The same hops joined into one continuous path, for a single drawn line. */
export const joined = (p: Pt[]) => hops(p).map((d, i) => (i ? d.replace(/^M[^C]+/, "") : d)).join(" ");

/** The 9th edition's tentative places, in order of travel, on the atlas. */
export const ROUTE27 = journeyPlaces.map((p) => ({ name: p.name, iso: p.iso, pt: project(p.lon, p.lat) as Pt }));

/** The 9th edition's route as one path in atlas units. */
export const ROUTE27_D = joined(ROUTE27.map((p) => p.pt));
