"use client";

import Image from "next/image";
import { AnimatePresence, motion } from "motion/react";
import { useEffect, useRef, useState } from "react";
import { ArrowDown } from "lucide-react";
import { interactLearn } from "@/content/ggy27";
import { Head } from "./head";

const EASE = [0.22, 1, 0.36, 1] as const;

/**
 * Interact & Learn: the people side of the Yatra, where Field Visits &
 * Project Experience is the doing side. Who delegates learn from, one
 * group at a time: on wide screens a photograph held beside the list,
 * changing to the one for whichever group is being read (as it crosses the
 * middle of the screen, or under the pointer), with the group named on it.
 * On narrow screens each group carries its own photograph.
 */
export function InteractLearn() {
  const [active, setActive] = useState(0);
  const list = useRef<HTMLOListElement>(null);

  useEffect(() => {
    const items = Array.from(list.current?.querySelectorAll<HTMLElement>("[data-take]") ?? []);
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) if (e.isIntersecting) setActive(Number((e.target as HTMLElement).dataset.take));
      },
      { rootMargin: "-48% 0px -48% 0px" },
    );
    items.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, []);

  const at = interactLearn[active];

  return (
    <section id="interact" className="j-sec j-cream x-take" data-nav="dark" data-j-station="interact" data-arch aria-labelledby="interact-title">
      <div className="j-wrap">
        <Head id="interact-title" title="Interact" em="& learn">
          <p>Much of the Yatra is conversation: with the people who make policy, the people who carry it out, and the delegates travelling beside you.</p>
        </Head>

        <div className="x-take__grid">
          <div className="x-take__stage" aria-hidden="true">
            <div className="x-take__frame">
              <AnimatePresence initial={false}>
                <motion.div key={at.photo.src} className="x-take__img" initial={{ opacity: 0, scale: 1.04 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }} transition={{ duration: 0.7, ease: EASE }}>
                  <Image src={at.photo.src} alt="" fill sizes="(min-width: 64rem) 44vw, 90vw" quality={80} className="object-cover" />
                </motion.div>
              </AnimatePresence>
              <span className="x-take__shade" />
              <AnimatePresence mode="wait" initial={false}>
                <motion.p key={at.name} className="x-take__tag" initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -8 }} transition={{ duration: 0.4, ease: EASE }}>
                  <small>In conversation with</small>
                  {at.who}
                </motion.p>
              </AnimatePresence>
              <span className="x-take__count">
                {String(active + 1).padStart(2, "0")} / {String(interactLearn.length).padStart(2, "0")}
              </span>
            </div>
          </div>

          <div className="x-take__col">
            <ol ref={list} className="x-take__list">
              {interactLearn.map((t, i) => (
                <li key={t.name} data-take={i} className="x-take__item" data-on={i === active ? "" : undefined} onPointerEnter={(e) => e.pointerType === "mouse" && setActive(i)} onFocus={() => setActive(i)} tabIndex={-1}>
                  <div className="x-take__thumb">
                    <Image src={t.photo.src} alt={t.photo.alt} fill sizes="90vw" quality={75} className="object-cover" />
                  </div>
                  <span className="x-take__n" aria-hidden="true">
                    {String(i + 1).padStart(2, "0")}
                  </span>
                  <h3 className="x-take__name">{t.name}</h3>
                  <p className="x-take__text">{t.text}</p>
                  <p className="x-take__src">{t.src}</p>
                </li>
              ))}
            </ol>
            <a href="/voices#people" className="x-prog__more x-take__more">
              The people past delegates have met
              <ArrowDown aria-hidden="true" strokeWidth={1.6} />
            </a>
          </div>
        </div>
      </div>
    </section>
  );
}
