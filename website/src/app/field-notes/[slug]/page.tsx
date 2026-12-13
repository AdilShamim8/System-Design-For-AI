import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Field Note" };

export default async function FieldNoteDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="field-notes" slug={slug} title="Field Note" blurb="Back to field notes" />;
}
