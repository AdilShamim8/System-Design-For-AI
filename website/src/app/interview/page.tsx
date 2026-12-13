import type { Metadata } from "next";
import { InterviewHub } from "@/components/InterviewViews";

export const metadata: Metadata = {
  title: "Interview Prep",
  description: "67 graded scenario questions, 16 full mock interviews, 12 coding problems, 232 flashcards — the performance layer of the course.",
};

export default function InterviewPage() {
  return <InterviewHub />;
}
