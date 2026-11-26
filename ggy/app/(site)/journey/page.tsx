import type { Metadata } from "next";
import { Act } from "@/components/journal/act";
import { YatraFlight } from "@/components/landing/yatra-flight";
import { NextChapter } from "@/components/site/next-chapter";
import { PageShell } from "@/components/site/page-shell";

export const metadata: Metadata = {
  title: "Journey: Along the western coast · Good Governance Yatra",
  description: "The route of the 9th edition: Gujarat, Maharashtra and Goa, and the tentative places in each.",
  alternates: { canonical: "/journey" },
};

/** Act I. The route, state by state, on one map. */
export default function JourneyPage() {
  return (
    <PageShell>
      <Act id="act-where" n="I" opening="route" photos={["highCourt", "sabarmati", "bomJesus", "municipalCorporation", "oldSecretariat"]} title="Along the western coast" dek="The 9th edition travels India’s western coast, to the places where governance happens, not only the rooms where it is discussed." route={{ stops: ["Gujarat", "Maharashtra", "Goa"], note: "One coast, three states, 1000+ km" }} />
      <YatraFlight />
      <NextChapter from="/journey" />
    </PageShell>
  );
}
