import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Coding Problem" };

export default async function CodingDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return (
    <DocReader
      collection="coding"
      slug={slug}
      title="Coding Problem"
      blurb="Back to coding problems"
    />
  );
}
