import type { Metadata } from "next";
import { Act } from "@/components/journal/act";
import { Questions } from "@/components/journal/questions";
import { Joining } from "@/components/journal/joining";
import { PageShell } from "@/components/site/page-shell";

export const metadata: Metadata = {
  title: "Admissions: Joining the next edition · Good Governance Yatra",
  description: "Frequently asked questions, how admission works, and how to reach the GGY team.",
  alternates: { canonical: "/admissions" },
};

/** Act V. Questions, admission and contact. */
export default function AdmissionsPage() {
  return (
    <PageShell>
      <div className="lp-chapters">
        <Act id="act-joining" n="V" opening="stamp" stamp={["9th edition", "Gujarat", "Maharashtra", "Goa"]} photos={["oldSecretariat", "address", "lectureHall", "flagOff", "overhead"]} title="Joining the next edition" dek="Frequently asked questions, a conversation with the team, and how admission works." />
        <Questions />
      </div>
      <div className="lp-chapters lp-chapters--deep">
        <Joining />
      </div>
    </PageShell>
  );
}
