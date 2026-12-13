import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export async function generateStaticParams() {
  const fs = (await import("node:fs")).default;
  const path = (await import("node:path")).default;
  const dir = path.join(process.cwd(), "..", "interview-prep/one-pagers");
  if (!fs.existsSync(dir)) return [];
  const out: { slug: string }[] = [];
  for (const f of fs.readdirSync(dir)) {
    if (!f.endsWith(".md") || f === "README.md") continue;
    const full = path.join(dir, f);
    out.push({ slug: fs.statSync(full).isDirectory() ? f : f.replace(/\.md$/, "") });
  }
  return out;
}

export const metadata: Metadata = { title: "One-Pager" };

export default async function OnePagerDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="one-pagers" slug={slug} title="One-Pager" blurb="Back to one-pagers" />;
}
