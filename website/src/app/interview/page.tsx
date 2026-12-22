import type { Metadata } from "next";
import { CONTENT_STATS } from "@/lib/content-stats";
import { InterviewHub } from "@/components/InterviewViews";

export const metadata: Metadata = {
  title: "Interview Prep",
  description: `${CONTENT_STATS["bank_questions"]} graded scenario questions, ${CONTENT_STATS["mocks"]} full mock interviews, ${CONTENT_STATS["coding_problems"]} coding problems, ${CONTENT_STATS["flashcard_cards"]} flashcards — the performance layer of the course.`,
};

export default function InterviewPage() {
  return <InterviewHub />;
}
