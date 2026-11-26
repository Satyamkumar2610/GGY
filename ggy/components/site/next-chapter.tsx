import Image from "next/image";
import { ArrowRight } from "lucide-react";
import ScrollFloat from "@/components/ScrollFloat";
import "@/components/ScrollFloat.css";
import { photos } from "@/content/ggy";
import { nextChapter } from "@/lib/chapters";

/**
 * The close of a chapter page: the next chapter, announced the way the
 * page curtain will set it (its title, its doorway photograph as a
 * print), so pressing it reads as one movement. The title
 * floats in word by word with the scroll (ScrollFloat, React Bits).
 */
export function NextChapter({ from }: { from: string }) {
  const next = nextChapter(from);
  if (!next) return null;
  const photo = photos[next.photo];

  return (
    <section className="x-next on-dark" data-nav="light" data-arch aria-label={`Next chapter: Act ${next.n}, ${next.title}`}>
      <a href={next.href} className="x-next__link" data-cursor="Open">
        <ScrollFloat
          as="p"
          containerClassName="x-next__title"
          textClassName="x-next__title-text"
          effect="float"
          splitBy="words"
          ease="expo.out"
          stagger={0.08}
          scrollStart="top bottom-=8%"
          scrollEnd="bottom center+=10%"
        >
          {next.title}
        </ScrollFloat>
        <span className="x-next__go">
          Continue to {next.label}
          <ArrowRight aria-hidden="true" strokeWidth={1.6} />
        </span>
        <span className="x-next__print" aria-hidden="true" data-vt-print>
          <Image src={photo.src} alt="" fill sizes="(min-width: 64rem) 22rem, 60vw" quality={75} className="object-cover" />
        </span>
      </a>
    </section>
  );
}
