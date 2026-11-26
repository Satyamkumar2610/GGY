import { LandingHero } from "@/components/landing/landing-hero";
import { ComeAndSee } from "@/components/landing/landing-sections";
import { Departure } from "@/components/journal/opening";
import { KeyVisits } from "@/components/journal/key-visits";
import { ChapterIndex } from "@/components/site/chapter-index";
import { PageShell } from "@/components/site/page-shell";

/**
 * The Yatra: the opening (India as a window cut in cream, the three states
 * playing through it), the Yatra at a glance, the key visits and
 * interactions, and the five chapters of the site, each its own page.
 */
export default function Home() {
  return (
    <PageShell>
      <LandingHero />
      <Departure />
      <KeyVisits />
      <ChapterIndex />
      <ComeAndSee />
    </PageShell>
  );
}
