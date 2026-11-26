import type { Metadata } from "next";
import { Act } from "@/components/journal/act";
import { Stages } from "@/components/journal/stages";
import { Programme } from "@/components/journal/programme";
import { InteractLearn } from "@/components/journal/interact-learn";
import { NextChapter } from "@/components/site/next-chapter";
import { PageShell } from "@/components/site/page-shell";

export const metadata: Metadata = {
  title: "Programme: How the days are spent · Good Governance Yatra",
  description: "Four stages of learning, the field visits and project experience, and the people delegates interact with and learn from.",
  alternates: { canonical: "/programme" },
};

/** Act II. Four stages; the field visits and project work; the conversations. */
export default function ProgrammePage() {
  return (
    <PageShell>
      <div className="lp-chapters">
        <Act id="act-how" n="II" opening="strip" photos={["lectureHall", "fieldGroup", "overhead", "legislatureSteps", "address"]} title="How the days are spent" dek="Four stages of learning; then the field visits and project work, and the conversations, that fill each day." />
        <Stages />
        <Programme />
        <InteractLearn />
        <NextChapter from="/programme" />
      </div>
    </PageShell>
  );
}
