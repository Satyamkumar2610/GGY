"use client";

import type { RefObject } from "react";
import { gsap, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";

/** How long each state holds before the next wipes in (s). */
const HOLD = 6;
/** The wipe itself (s), on a cubic in-out. */
const WIPE = 1.25;
/** How wide the soft edge of the wipe is, as a share of the frame (%). */
const EDGE = 35;
/** The cream mist band that rides the edge, as a share of the frame (%). */
const MIST_W = 34;

/**
 * The reel inside India: the three states of the 9th edition, one after
 * another. A state does not fade in; it is wiped in from the right behind
 * a soft, wide edge, with a band of cream mist riding that edge, so the
 * change reads as weather passing over the coast. The incoming photograph
 * settles (scale 1.12 to 1.04, sliding in 2%) while the outgoing one is
 * pushed on a little; once landed, the live photograph drifts slowly in.
 *
 * The rail beside the title names the state being shown: round prints of
 * all three, the live one swollen and ringed, with its caption clipping in
 * from the left. Pressing a print wipes to it.
 *
 * Paused while the hero dives (the subject must not change under the
 * camera), while it is off screen (data-m-paused, from the motion kit) and
 * while the tab is hidden. With reduced motion the states change at once
 * and only when asked.
 *
 * Masks and transforms are written straight to the frames, not through
 * inherited CSS variables, so a wipe repaints only the frame it moves.
 */
export function useReel(root: RefObject<HTMLElement | null>) {
  useGSAP(
    () => {
      const el = root.current;
      if (!el) return;
      const stage = el.querySelector<HTMLElement>("[data-stage]");
      const frames = gsap.utils.toArray<HTMLElement>("[data-reel-frame]", el);
      const mist = el.querySelector<HTMLElement>("[data-reel-mist]");
      const thumbs = gsap.utils.toArray<HTMLButtonElement>("[data-reel-go]", el);
      const cap = el.querySelector<HTMLElement>("[data-reel-cap]");
      const capName = el.querySelector<HTMLElement>("[data-reel-name]");
      const capPlace = el.querySelector<HTMLElement>("[data-reel-place]");
      if (!stage || !mist || frames.length < 2) return;

      const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      let live = 0;
      let wiping: gsap.core.Tween | null = null;
      let timer: gsap.core.Tween | null = null;
      let drift: gsap.core.Tween | null = null;

      const imgOf = (f: HTMLElement) => f.querySelector("img");
      const setMask = (f: HTMLElement, v: string) => {
        f.style.maskImage = v;
        f.style.webkitMaskImage = v;
      };

      frames.forEach((f, i) => {
        f.style.opacity = i === 0 ? "1" : "0";
        f.style.zIndex = i === 0 ? "1" : "0";
        if (!reduced) f.style.transform = "scale(1.04)";
      });

      /** The live photograph drifts in, very slowly, until the next wipe. */
      const settle = (f: HTMLElement) => {
        drift?.kill();
        const img = imgOf(f);
        if (!reduced && img) drift = gsap.fromTo(img, { scale: 1 }, { scale: 1.045, duration: 12, ease: "none" });
      };

      const caption = (i: number, animate: boolean) => {
        thumbs.forEach((t, k) => t.setAttribute("aria-pressed", String(k === i)));
        const f = frames[i];
        // The state on show is outlined bold on the map (app/landing.css).
        if (f.dataset.iso) stage.dataset.stateOn = f.dataset.iso;
        if (capName) capName.textContent = f.dataset.state ?? "";
        if (capPlace) capPlace.textContent = f.dataset.place ?? "";
        if (cap && animate) {
          gsap.fromTo(cap, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.9, ease: EASE.enter, delay: 0.5, overwrite: true });
        }
      };

      const schedule = () => {
        timer?.kill();
        if (reduced) return;
        timer = gsap.delayedCall(HOLD, () => {
          const held = stage.hasAttribute("data-diving") || stage.closest("[data-m-paused]") || document.hidden;
          if (held) schedule();
          else show((live + 1) % frames.length);
        });
      };

      const show = (i: number) => {
        if (i === live || wiping) return;
        const inc = frames[i];
        const out = frames[live];
        live = i;
        caption(i, !reduced);

        if (reduced) {
          frames.forEach((f, k) => (f.style.opacity = k === i ? "1" : "0"));
          return;
        }

        drift?.kill();
        frames.forEach((f) => {
          if (f !== inc && f !== out) {
            f.style.opacity = "0";
            f.style.zIndex = "0";
          }
        });
        out.style.zIndex = "1";
        inc.style.zIndex = "2";
        inc.style.opacity = "1";
        setMask(inc, "linear-gradient(to left, transparent 0%, transparent 100%)");

        const s = { p: 0 };
        wiping = gsap.to(s, {
          p: 1,
          duration: WIPE,
          ease: "power2.inOut",
          onUpdate: () => {
            const p = s.p;
            // Opaque from the right edge up to `a`, 60% at the middle of
            // the soft edge, clear by `b`: the edge travels right to left.
            const b = p * (100 + EDGE);
            const a = b - EDGE;
            const m = (a + b) / 2;
            setMask(inc, `linear-gradient(to left, #000 ${a.toFixed(2)}%, rgb(0 0 0 / 0.6) ${m.toFixed(2)}%, transparent ${b.toFixed(2)}%)`);
            inc.style.transform = `translate3d(${(2 * (1 - p)).toFixed(3)}%, 0, 0) scale(${(1.12 - 0.08 * p).toFixed(4)})`;
            out.style.transform = `translate3d(${(-2 * p).toFixed(3)}%, 0, 0) scale(${(1.04 + 0.05 * p).toFixed(4)})`;
            // The mist sits centred on the middle of the edge.
            const centre = 100 - m;
            mist.style.transform = `translate3d(${((centre / MIST_W) * 100 - 50).toFixed(2)}%, 0, 0)`;
            mist.style.opacity = (Math.sin(Math.PI * p) * 0.95).toFixed(3);
          },
          onComplete: () => {
            setMask(inc, "");
            inc.style.zIndex = "1";
            out.style.opacity = "0";
            out.style.zIndex = "0";
            out.style.transform = "scale(1.04)";
            mist.style.opacity = "0";
            wiping = null;
            settle(inc);
            schedule();
          },
        });
      };

      const onPick = (e: Event) => {
        const i = Number((e.currentTarget as HTMLElement).dataset.reelGo);
        if (Number.isNaN(i) || i === live) return;
        show(i);
      };
      thumbs.forEach((t) => t.addEventListener("click", onPick));

      caption(0, false);
      settle(frames[0]);
      schedule();

      // The rail arrives after the title: prints pop up one by one, then
      // the caption clips in.
      if (!reduced) {
        gsap.from(thumbs, { scale: 0, duration: 0.8, ease: EASE.settle, stagger: 0.14, delay: 0.35 });
        if (cap) gsap.fromTo(cap, { clipPath: "inset(0% 100% 0% 0%)" }, { clipPath: "inset(0% 0% 0% 0%)", duration: 0.9, ease: EASE.enter, delay: 0.9 });
      }

      return () => {
        thumbs.forEach((t) => t.removeEventListener("click", onPick));
        timer?.kill();
        wiping?.kill();
        drift?.kill();
      };
    },
    { scope: root },
  );
}
