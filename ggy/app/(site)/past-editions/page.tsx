import type { Metadata } from "next";
import { Act } from "@/components/journal/act";
import { Decade } from "@/components/journal/decade";
import { Ledger } from "@/components/journal/ledger";
import { FieldGallery } from "@/components/field-gallery";
import { NextChapter } from "@/components/site/next-chapter";
import { PageShell } from "@/components/site/page-shell";

export const metadata: Metadata = {
  title: "Past editions: The record so far · Good Governance Yatra",
  description: "Eight editions since 2015 on one map, the nine days of the 2025 edition, and the field in photographs.",
  alternates: { canonical: "/past-editions" },
};

/** Act III. Every edition on one map; nine days of 2025; the photographs. */
export default function PastEditionsPage() {
  return (
    <PageShell>
      <div className="lp-chapters">
        <Act id="act-proof" n="III" opening="deal" photos={["flagOff", "overhead", "openLandscape", "fieldGroup", "legislatureSteps"]} title="The record so far" dek="Eight editions since 2015, the nine days of 2025, and the field in photographs." />
        <Decade />
        <Ledger />
        <FieldGallery />
        <NextChapter from="/past-editions" />
      </div>
    </PageShell>
  );
}
