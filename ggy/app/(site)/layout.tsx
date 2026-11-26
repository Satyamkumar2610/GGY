import "../landing.css";
import "../journal.css";
import "../cinema.css";
import "../sections.css";
import "../metal.css";
import "../site.css";
import { LandingNav } from "@/components/landing/landing-nav";
import { LandingFooter } from "@/components/landing/landing-sections";
import { Interactions } from "@/components/motion/interactions";
import { PageTransition } from "@/components/site/page-transition";

/**
 * The chrome every page of the site shares: the floating nav, the footer,
 * the pointer interactions and the curtain that carries the reader from one
 * page to the next. They persist while the pages change beneath them.
 *
 * The pages, in reading order (lib/chapters.ts):
 *   /               The Yatra: the opening, at a glance, key visits, the chapters
 *   /journey        I    Along the western coast: the route, state by state
 *   /programme      II   How the days are spent: stages, field visits, interact & learn
 *   /past-editions  III  The record so far: eight editions, nine days of 2025, photographs
 *   /voices         IV   Voices of GGY: the people delegates met, and alumni
 *   /admissions     V    Joining the next edition: FAQs, admission, contact
 */
export default function SiteLayout({ children }: LayoutProps<"/">) {
  return (
    <div className="lp">
      <LandingNav />
      <main id="main" tabIndex={-1} className="outline-none">
        {children}
      </main>
      <LandingFooter />
      <PageTransition />
      <Interactions />
    </div>
  );
}
