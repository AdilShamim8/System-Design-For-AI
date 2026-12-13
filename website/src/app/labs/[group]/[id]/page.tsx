import type { Metadata } from "next";
import { LabReader } from "@/components/DocViews";

export async function generateStaticParams() {
  const fs = (await import("node:fs")).default;
  const path = (await import("node:path")).default;
  const ROOT = path.join(process.cwd(), "..");
  const groups = ["track-a", "track-b", "track-c", "cross-cutting", "capstones"];
  const params: { group: string; id: string }[] = [];
  for (const g of groups) {
    const dir = path.join(ROOT, "labs", g);
    if (!fs.existsSync(dir)) continue;
    for (const d of fs.readdirSync(dir)) {
      if ((d.startsWith("lab-") || d.startsWith("cap")) && fs.statSync(path.join(dir, d)).isDirectory()) {
        params.push({ group: g, id: d });
      }
    }
  }
  return params;
}

export const metadata: Metadata = { title: "Lab" };

export default async function LabPage({
  params,
}: {
  params: Promise<{ group: string; id: string }>;
}) {
  const { group, id } = await params;
  return <LabReader group={group} id={id} />;
}
