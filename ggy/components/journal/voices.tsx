"use client";

import Image from "next/image";
import { useState, type CSSProperties } from "react";
import { Play, X } from "lucide-react";
import { CONCEPT_NOTE, saarthi } from "@/content/ggy";
import { alumniNetwork, alumniVideos, institutionLogos, starAlums } from "@/content/ggy27";
import { Marquee } from "./marquee";
import { Head, Title } from "./head";

/**
 * Voices of GGY: past delegates, in their own words and in person, as one
 * section on the deep ground. (It replaces "Where alumni went next", "Star
 * alumni" and "Hear from our GGY alumni".)
 *
 * 1. In their own words: nine short films on a belt that slides past on
 *    its own (the row is printed twice and moved by one CSS transform, so it
 *    costs nothing per frame). It slows under the pointer or keyboard focus,
 *    and stands still while a film plays. Pressing a card swaps in the
 *    player (youtube-nocookie.com), so nothing from YouTube loads until it
 *    is asked for.
 * 2. Star alumni: a hand of prints that opens when it is pointed at. Their
 *    roles were not supplied, so only names are shown.
 * 3. The organisations alumni have worked and studied at, on a paper strip.
 * 4. The Saarthi line from the concept note, and what the alumni network
 *    offers, as the close. No counts or destination figures anywhere.
 */
export function Voices() {
  const [playing, setPlaying] = useState<string | null>(null);

  return (
    <section id="alumni" className="j-sec j-deep j-sheet on-dark x-voices" data-nav="light" data-j-station="alumni" data-arch aria-labelledby="alumni-title">
      <div className="j-wrap">
        <Head id="alumni-title" title="Voices" em="of GGY">
          <p>Delegates of past editions on what the Yatra changed for them, in their own words. Press a film to hear one.</p>
        </Head>
      </div>

      <div className="x-voices__viewport" data-m-loop data-playing={playing ? "" : undefined}>
        <div className="x-voices__belt">
          {[0, 1].map((copy) => (
            <ul key={copy} className="x-voices__row" aria-hidden={copy === 1 ? true : undefined} aria-label={copy === 0 ? "Films from GGY alumni" : undefined}>
              {alumniVideos.map((v) => {
                const key = `${copy}-${v.id}`;
                const on = playing === key;
                return (
                  <li key={key} className="x-voices__card">
                    <div className="x-voices__media">
                      {on ? (
                        <>
                          <iframe
                            src={`https://www.youtube-nocookie.com/embed/${v.id}?autoplay=1&rel=0`}
                            title={v.title}
                            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                            allowFullScreen
                          />
                          <button type="button" className="x-voices__close" onClick={() => setPlaying(null)} aria-label="Close the film">
                            <X aria-hidden="true" strokeWidth={1.8} />
                          </button>
                        </>
                      ) : (
                        <button type="button" className="x-voices__play" onClick={() => setPlaying(key)} aria-label={`Play: ${v.title}`} tabIndex={copy === 1 ? -1 : undefined}>
                          {/* eslint-disable-next-line @next/next/no-img-element -- remote YouTube thumbnail, loaded lazily */}
                          <img src={`https://i.ytimg.com/vi/${v.id}/hqdefault.jpg`} alt="" loading="lazy" decoding="async" draggable={false} />
                          <span className="x-voices__icon" aria-hidden="true">
                            <Play strokeWidth={1.6} />
                          </span>
                        </button>
                      )}
                    </div>
                    <p className="x-voices__name">{v.name}</p>
                    <p className="x-voices__year">GGY {v.year} alum</p>
                  </li>
                );
              })}
            </ul>
          ))}
        </div>
      </div>

      <div className="j-wrap">
        <div className="x-stars">
          <Title as="h3" sub title="Some of our" em="star alumni" />
          <ul className="x-stars__hand" aria-label="GGY star alumni">
            {starAlums.map((a, i) => (
              <li key={a.name} className="x-stars__card" style={{ "--i": i - (starAlums.length - 1) / 2, "--a": Math.abs(i - (starAlums.length - 1) / 2) } as CSSProperties}>
                <figure tabIndex={0}>
                  <div className="x-stars__photo">
                    <Image src={a.photo.src} alt={a.photo.alt} fill sizes="(min-width: 64rem) 15rem, 40vw" quality={80} className="object-cover" />
                  </div>
                  <figcaption>{a.name}</figcaption>
                </figure>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="x-logos">
        <p className="x-logos__label">Where GGY alumni have worked and studied</p>
        <Marquee
          className="x-logos__belt"
          label="Institutions and organisations"
          items={institutionLogos.map((l) => (
            <Image key={l.name} src={l.src} alt={l.name} width={l.width} height={l.height} sizes="10rem" className="x-logos__img" data-invert={l.invert ? "" : undefined} />
          ))}
        />
      </div>

      <div className="j-wrap">
        <div className="x-voices__coda">
          <figure className="j-saarthi x-voices__saarthi">
            <blockquote data-ink>{saarthi.text}</blockquote>
            <figcaption className="j-meta">From the {CONCEPT_NOTE}.</figcaption>
          </figure>
          <p className="x-voices__network">
            <small>After the Yatra</small>
            The alumni network: {alumniNetwork.charAt(0).toLowerCase() + alumniNetwork.slice(1)}
          </p>
        </div>
      </div>
    </section>
  );
}
