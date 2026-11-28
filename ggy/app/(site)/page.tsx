import { LandingHero } from "@/components/landing/landing-hero";
import { YatraFlight } from "@/components/landing/yatra-flight";
import { ComeAndSee } from "@/components/landing/landing-sections";
import { Departure } from "@/components/journal/opening";
import { KeyVisits } from "@/components/journal/key-visits";
import { Act } from "@/components/journal/act";
import { Stages } from "@/components/journal/stages";
import { Programme } from "@/components/journal/programme";
import { InteractLearn } from "@/components/journal/interact-learn";
import { Decade } from "@/components/journal/decade";
import { Ledger } from "@/components/journal/ledger";
import { People } from "@/components/journal/people";
import { Voices } from "@/components/journal/voices";
import { Questions } from "@/components/journal/questions";
import { Joining } from "@/components/journal/joining";
import { AdmissionPath } from "@/components/journal/admission-path";
import { FieldGallery } from "@/components/field-gallery";
import { PageShell } from "@/components/site/page-shell";

/**
 * Good Governance Yatra’ 27, on one scrolling page, in five acts strung on
 * one thread (lib/chapters.ts names them for the nav):
 *
 * Opening  India is a window cut in cream; the three states wipe through it,
 *          and the camera dives in. The Yatra at a glance; key visits.
 * I        Along the western coast: the route, state by state, on one map.
 * II       How the days are spent: stages, field visits, interact & learn.
 * III      The record so far: eight editions, nine days of 2025, photographs.
 * IV       Voices of GGY: the people delegates met, and alumni.
 * V        Joining the next edition: FAQs, come and see, admission, contact.
 */
export default function Home() {
  return (
    <PageShell>
      <LandingHero />
      <Departure />
      <KeyVisits />

      <Act id="act-where" n="I" opening="coast" photos={["highCourt"]} title="Along the western coast" dek="The 9th edition travels India’s western coast, to the places where governance happens, not only the rooms where it is discussed." route={{ stops: ["Gujarat", "Maharashtra", "Goa"], note: "One coast, three states, 1000+ km" }} />
      <YatraFlight />

      <div className="lp-chapters">
        <Act id="act-how" n="II" opening="strip" photos={["lectureHall", "openLandscape", "overhead", "legislatureSteps", "address"]} title="How the days are spent" dek="Four stages of learning; then the field visits and project work, and the conversations, that fill each day." />
        <Stages />
        <Programme />
        <InteractLearn />

        <Act id="act-proof" n="III" opening="deal" photos={["flagOff", "overhead", "openLandscape", "cohort", "legislatureSteps"]} title="The record so far" dek="Eight editions since 2015, the nine days of 2025, and the field in photographs." />
        <Decade />
        <Ledger />
        <FieldGallery />

        <Act id="act-voices" n="IV" opening="focus" photos={["lawn"]} title="Voices of GGY" dek="The people delegates met along the way, and delegates of past editions, in their own words." />
        <People />
        <Voices />

        <Act id="act-joining" n="V" opening="stamp" stamp={["9th edition", "Gujarat", "Maharashtra", "Goa"]} photos={["banyan"]} title="Joining the next edition" dek="How admission works, frequently asked questions, and a conversation with the team." />
        <AdmissionPath />
        <Questions />
      </div>
      <ComeAndSee />
      <div className="lp-chapters lp-chapters--deep">
        <Joining />
      </div>
    </PageShell>
  );
}
