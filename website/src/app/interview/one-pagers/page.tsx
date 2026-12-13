import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = { title: "One-Pagers" };

export default function OnePagersPage() {
  return (
    <DocIndex
      collection="one-pagers"
      heading="System Design One-Pagers"
      blurb="Ten classic systems on one page each — the spine, the numbers, the interview line."
      detailPath={(d) => `/interview/one-pagers/${d.slug}`}
    />
  );
}
