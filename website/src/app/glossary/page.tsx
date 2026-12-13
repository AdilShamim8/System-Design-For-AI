import type { Metadata } from "next";
import { GlossaryView } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Glossary",
  description: "Plain-English glossary — one term, one analogy.",
};

export default function GlossaryPage() {
  return <GlossaryView />;
}
