import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Dataset" };

export default async function DatasetDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="datasets" slug={slug} title="Dataset card" blurb="Back to datasets" />;
}
