import type { Metadata } from "next";
import { CONTENT_STATS } from "@/lib/content-stats";
import { ChapterIndex } from "@/components/ChapterViews";

export const metadata: Metadata = {
  title: "Chapters",
  description: `${CONTENT_STATS["chapters"]} story-driven chapters across six tracks — from first principles to production AI system design.`,
};

export default function LearnPage() {
  return <ChapterIndex />;
}
