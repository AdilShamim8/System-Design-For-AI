import type { Metadata } from "next";
import { CaseStudyReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Case Study" };

export default async function CaseStudyPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <CaseStudyReader slug={slug} />;
}
