import type { Metadata } from "next";
import { CaseStudyReader } from "@/components/DocViews";

export async function generateStaticParams() {
  const fs = (await import("node:fs")).default;
  const path = (await import("node:path")).default;
  const dir = path.join(process.cwd(), "..", "case-studies");
  if (!fs.existsSync(dir)) return [];
  return fs.readdirSync(dir).filter((f) => f.endsWith(".md") && f !== "README.md").map((f) => ({ slug: f.replace(/\.md$/, "") }));
}

export const metadata: Metadata = { title: "Case Study" };

export default async function CaseStudyPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <CaseStudyReader slug={slug} />;
}
