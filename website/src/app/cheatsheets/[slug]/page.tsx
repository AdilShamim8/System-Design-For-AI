import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Cheatsheet" };

export default async function CheatsheetDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="cheatsheets" slug={slug} title="Cheatsheet" blurb="Back to cheatsheets" />;
}
