import type { Metadata } from "next";
import { MockReader } from "@/components/InterviewViews";

export async function generateStaticParams() {
  const fs = (await import("node:fs")).default;
  const path = (await import("node:path")).default;
  const dir = path.join(process.cwd(), "..", "interview-prep/mock-interviews");
  if (!fs.existsSync(dir)) return [];
  const out: { slug: string }[] = [];
  for (const f of fs.readdirSync(dir)) {
    if (!f.endsWith(".md") || f === "README.md") continue;
    const full = path.join(dir, f);
    out.push({ slug: fs.statSync(full).isDirectory() ? f : f.replace(/\.md$/, "") });
  }
  return out;
}

export const metadata: Metadata = { title: "Mock Interview" };

export default async function MockDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <MockReader slug={slug} />;
}
