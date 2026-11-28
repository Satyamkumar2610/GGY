"use client";

import { useRef } from "react";
import { ArrowRight, Clock } from "lucide-react";
import { admissionSteps } from "@/content/ggy";
import { gsap, MOTION_QUERIES, useGSAP } from "@/lib/gsap";
import { EASE } from "@/lib/motion/tokens";
import { NoteRef } from "../primitives";
import { Head } from "./head";

const N = admissionSteps.length;

/**
 * How admission works: five cards, from the application to the Yatra.
 *
 * Each step is a card on the paper: a large Garamond numeral, the step's
 * name and its text, and, at its foot, the deadline the brochure gives for
 * reaching it. Small arrows between the cards carry the eye along in order;
 * the last card, the Yatra itself, is set in crimson as the destination.
 *
 * The cards are dealt in when the row comes into view (rising, each turned a
 * little and set straight), then the arrows follow. Played once. On hover a
 * card lifts (the shared .x-card). Without motion, the cards are in place.
 */
export function AdmissionPath() {
  const root = useRef<HTMLElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add(MOTION_QUERIES.any, () => {
        const cards = gsap.utils.toArray<HTMLElement>("[data-step-card]");
        const arrows = gsap.utils.toArray<HTMLElement>("[data-step-arrow]");
        const tl = gsap.timeline({ scrollTrigger: { trigger: "[data-steps]", start: "top 80%", once: true } });
        tl.from(cards, {
          y: 70,
          rotation: (i: number) => (i % 2 ? 2.5 : -2.5),
          autoAlpha: 0,
          duration: 0.95,
          ease: EASE.enter,
          stagger: 0.11,
          clearProps: "transform",
        }).from(arrows, { scale: 0, autoAlpha: 0, duration: 0.45, ease: EASE.settle, stagger: 0.09 }, 0.55);
      });
      return () => mm.revert();
    },
    { scope: root },
  );

  return (
    <section ref={root} id="process" className="j-sec j-paper x-steps" data-nav="dark" data-j-station="process" aria-labelledby="process-title">
      <div className="j-wrap">
        <Head id="process-title" title="How admission" em="works">
          <p>
            Five steps, from your application to the road.
            <NoteRef id="process" />
          </p>
        </Head>

        <ol className="x-steps__row" data-steps>
          {admissionSteps.map((step, i) => {
            const end = i === N - 1;
            return (
              <li key={step.name} className={`x-card x-steps__card${end ? " is-end" : ""}`} data-step-card>
                <span className="x-steps__n" aria-hidden="true">
                  {i + 1}
                </span>
                <h3 className="x-steps__name">{step.name}</h3>
                <p className="x-steps__text">
                  {step.text}
                  {step.note ? <NoteRef id={step.note} /> : null}
                </p>
                {step.within ? (
                  <p className="x-steps__when">
                    <Clock aria-hidden="true" strokeWidth={1.6} />
                    {step.within.replace(/^within/, "Within")}
                  </p>
                ) : null}
                {!end ? (
                  <span className="x-steps__arrow" data-step-arrow aria-hidden="true">
                    <ArrowRight strokeWidth={1.8} />
                  </span>
                ) : null}
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}
