import type { Metadata } from "next";
import { MockIndex } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Mock Interviews" };

export default function MocksPage() {
  return <MockIndex />;
}
