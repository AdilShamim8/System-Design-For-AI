import type { Metadata } from "next";
import { DatasetsIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Datasets",
  description: "Dataset cards for every lab — sources, licenses, known quirks, and the honest limitations.",
};

export default function DatasetsPage() {
  return <DatasetsIndex />;
}
