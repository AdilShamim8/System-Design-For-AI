import type { Metadata } from "next";
import { FieldNotesIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Field Notes",
  description: "12 documented real-world AI failures — Amazon's biased hiring tool, the chatbot that lost in court — and the lessons each teaches.",
};

export default function FieldNotesPage() {
  return <FieldNotesIndex />;
}
