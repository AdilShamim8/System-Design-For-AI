import type { Metadata } from "next";
import { ChapterIndex } from "@/components/ChapterViews";

export const metadata: Metadata = {
  title: "Chapters",
  description: "40 story-driven chapters across six tracks — from first principles to production AI system design.",
};

export default function LearnPage() {
  return <ChapterIndex />;
}
