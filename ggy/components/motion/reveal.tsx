import type { ElementType, ComponentPropsWithoutRef, ReactNode } from "react";
import type { Variant } from "@/lib/motion/kit";

type RevealProps<T extends ElementType> = {
  as?: T;
  /** The movement, from the kit's registry (lib/motion/kit.ts). */
  m: Variant;
  /** Where in the window it starts, e.g. "80%". */
  at?: string;
  /** Tie it to the scroll, with this much smoothing, instead of playing once. */
  scrub?: number;
  delay?: number;
  /** On screen when the page arrives: played once the page change settles. */
  intro?: boolean;
  children?: ReactNode;
} & Omit<ComponentPropsWithoutRef<T>, "as" | "children">;

/**
 * Asks the motion kit for a movement. It renders only attributes, so it
 * works inside server components; the page's KitMotion does the work, and
 * without motion the content is simply there.
 */
export function Reveal<T extends ElementType = "div">({ as, m, at, scrub, delay, intro, children, ...rest }: RevealProps<T>) {
  const Tag = (as ?? "div") as ElementType;
  return (
    <Tag {...rest} data-m={m} data-m-at={at} data-m-scrub={scrub} data-m-delay={delay} data-m-intro={intro ? "" : undefined}>
      {children}
    </Tag>
  );
}
