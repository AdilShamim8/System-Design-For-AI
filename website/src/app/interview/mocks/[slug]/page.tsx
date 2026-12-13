import type { Metadata } from "next";
import { MockReader } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Mock Interview" };

export default async function MockDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <MockReader slug={slug} />;
}
