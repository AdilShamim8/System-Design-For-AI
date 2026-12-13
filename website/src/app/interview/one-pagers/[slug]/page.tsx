import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "One-Pager" };

export default async function OnePagerDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="one-pagers" slug={slug} title="One-Pager" blurb="Back to one-pagers" />;
}
