import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export async function generateStaticParams() {
  const fs = (await import("node:fs")).default;
  const path = (await import("node:path")).default;
  const dir = path.join(process.cwd(), "..", "interview-prep/coding");
  if (!fs.existsSync(dir)) return [];
  const out: { slug: string }[] = [];
  for (const f of fs.readdirSync(dir)) {
    if (f === "README.md") continue;
    const full = path.join(dir, f);
    if (fs.statSync(full).isDirectory()) {
      out.push({ slug: f }); // coding problems are dirs (coding-1-churn-time-split)
    } else if (f.endsWith(".md")) {
      out.push({ slug: f.replace(/\.md$/, "") });
    }
  }
  return out;
}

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
