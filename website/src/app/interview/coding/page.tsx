import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = { title: "Coding Problems" };

export default function CodingPage() {
  return (
    <DocIndex
      collection="coding"
      heading="Coding Problems"
      blurb="12 interview-style coding problems — candidate generation, hybrid fusion, injection fuzzers, cost optimizers. Full specs on GitHub."
      detailPath={(d) => `/interview/coding/${d.slug}`}
    />
  );
}
