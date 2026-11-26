import type { Metadata } from "next";
import { Act } from "@/components/journal/act";
import { People } from "@/components/journal/people";
import { Voices } from "@/components/journal/voices";
import { NextChapter } from "@/components/site/next-chapter";
import { PageShell } from "@/components/site/page-shell";

export const metadata: Metadata = {
  title: "Voices of GGY · Good Governance Yatra",
  description: "The people delegates have met on the Yatra, and delegates of past editions in their own words.",
  alternates: { canonical: "/voices" },
};

/** Act IV. The people delegates met; past delegates, in their own words. */
export default function VoicesPage() {
  return (
    <PageShell>
      <div className="lp-chapters">
        <Act id="act-voices" n="IV" opening="focus" photos={["fieldGroup", "address", "cohort", "lectureHall", "municipalCorporation"]} title="Voices of GGY" dek="The people delegates met along the way, and delegates of past editions, in their own words." />
        <People />
        <Voices />
        <NextChapter from="/voices" />
      </div>
    </PageShell>
  );
}
