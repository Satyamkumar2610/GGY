import type { PhotoKey } from "@/content/ggy";

/**
 * The site's chapters, in reading order, on one scrolling page. One list
 * drives the nav (and its scroll-spy mark), the menu, the footer and the act
 * labels, so they cannot disagree.
 *
 * `href` is the anchor the chapter opens at; `n` is the act's numeral (the
 * opening has none); `title` is the act's own title, as its doorway sets it;
 * `photo` is the print that opens it.
 */
export type Chapter = {
  href: `#${string}`;
  label: string;
  n: string;
  title: string;
  photo: PhotoKey;
};

export const CHAPTERS: Chapter[] = [
  { href: "#top", label: "The Yatra", n: "", title: "Good Governance Yatra", photo: "cohort" },
  { href: "#act-where", label: "Journey", n: "I", title: "Along the western coast", photo: "highCourt" },
  { href: "#act-how", label: "Programme", n: "II", title: "How the days are spent", photo: "lectureHall" },
  { href: "#act-proof", label: "Past Editions", n: "III", title: "The record so far", photo: "flagOff" },
  { href: "#act-voices", label: "Voices", n: "IV", title: "Voices of GGY", photo: "lawn" },
  { href: "#act-joining", label: "Admissions", n: "V", title: "Joining the next edition", photo: "banyan" },
];

/** Where "Apply Now" leads until an application form is published. */
export const APPLY_HREF = "#connect";

/**
 * The old chapter pages, and the place on the one page each now opens at.
 * next.config.ts redirects them, so shared links keep working.
 */
export const OLD_PAGES: Record<string, string> = {
  "/journey": "act-where",
  "/programme": "act-how",
  "/past-editions": "act-proof",
  "/voices": "act-voices",
  "/admissions": "act-joining",
};
