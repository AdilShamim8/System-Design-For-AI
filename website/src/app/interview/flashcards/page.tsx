import type { Metadata } from "next";
import { DeckIndex } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Flashcards" };

export default function FlashcardsPage() {
  return <DeckIndex />;
}
