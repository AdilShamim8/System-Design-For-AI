import type { Metadata } from "next";
import { CONTENT_STATS } from "@/lib/content-stats";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = {
  title: "Labs",
  description: `${CONTENT_STATS["labs"]} hands-on labs on real public datasets — build recommenders, RAG pipelines, and agents, then break them on purpose.`,
};

export default function LabsPage() {
  return (
    <DocIndex
      collection="labs"
      heading="Hands-on Labs"
      blurb="Build a working mini-version of every system — on real data — then break it on purpose. 25 labs + 3 capstones, laptop CPU, no paid APIs."
      variant="labs"
    />
  );
}
