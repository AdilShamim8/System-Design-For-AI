import type { Metadata } from "next";
import { QuestionBanks } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Question Banks" };

export default function BanksPage() {
  return <QuestionBanks />;
}
