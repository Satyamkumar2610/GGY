import type { PhotoKey } from "@/content/ggy";

/**
 * The site's pages, in reading order. One list drives the nav, the menu, the
 * footer, the home page's chapter index, the "next chapter" close of each
 * page and the curtain shown while a page changes, so they cannot disagree.
 *
 * `n` is the act's numeral (the home page has none); `title` is the act's
 * own title, as its doorway sets it; `photo` is the print that opens it.
 */
export type Chapter = {
  href: string;
  label: string;
  n: string;
  title: string;
  photo: PhotoKey;
};

export const CHAPTERS: Chapter[] = [
  { href: "/", label: "The Yatra", n: "", title: "Good Governance Yatra", photo: "cohort" },
  { href: "/journey", label: "Journey", n: "I", title: "Along the western coast", photo: "highCourt" },
  { href: "/programme", label: "Programme", n: "II", title: "How the days are spent", photo: "lectureHall" },
  { href: "/past-editions", label: "Past Editions", n: "III", title: "The record so far", photo: "flagOff" },
  { href: "/voices", label: "Voices", n: "IV", title: "Voices of GGY", photo: "fieldGroup" },
  { href: "/admissions", label: "Admissions", n: "V", title: "Joining the next edition", photo: "oldSecretariat" },
];

/** Where "Apply Now" leads until an application form is published. */
export const APPLY_HREF = "/admissions#connect";

/** The chapter a path belongs to (the home page for anything unknown). */
export function chapterOf(path: string): Chapter {
  const clean = path.split(/[?#]/)[0].replace(/\/+$/, "") || "/";
  return CHAPTERS.find((c) => c.href === clean) ?? CHAPTERS[0];
}

/** The chapter after this one, or none after the last. */
export function nextChapter(href: string): Chapter | undefined {
  const i = CHAPTERS.findIndex((c) => c.href === href);
  return i >= 0 ? CHAPTERS[i + 1] : undefined;
}
