import type { Metadata } from "next";
import { ChapterReader } from "@/components/ChapterViews";

interface Props {
  params: Promise<{ slug: string[] }>;
}

export async function generateStaticParams() {
  const fs = await import("node:fs");
  const path = await import("node:path");
  const ROOT = path.join(process.cwd(), "..");
  const tracks = ["00-start-here", "01-ml-system-design", "02-genai-system-design", "03-agentic-system-design", "04-cross-cutting", "05-design-studio", "06-distributed-systems"];
  const params: { slug: string[] }[] = [];
  for (const t of tracks) {
    const dir = path.join(ROOT, "chapters", t);
    if (!fs.existsSync(dir)) continue;
    for (const f of fs.readdirSync(dir)) {
      if (f.endsWith(".md")) {
        params.push({ slug: [t, f.replace(/\.md$/, "")] });
      }
    }
  }
  return params;
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const joined = slug.join("/");
  try {
    const fs = await import("node:fs");
    const path = await import("node:path");
    const ROOT = path.join(process.cwd(), "..");
    // slug arrives pre-encoded; decode for the filesystem
    const raw = fs.readFileSync(path.join(ROOT, "chapters", decodeURIComponent(joined) + ".md"), "utf8");
    const title = (raw.match(/^title:\s*"?(.+?)"?$/m) || [, joined])[1];
    const topic = (raw.match(/^topic:\s*"?(.+?)"?$/m) || [, ""])[1];
    return {
      title,
      description: topic || `Chapter ${joined}`,
      alternates: { canonical: `/learn/${joined}` },
    };
  } catch {
    return { title: "Chapter" };
  }
}

export default async function ChapterPage({ params }: Props) {
  const { slug } = await params;
  const joined = slug.map(decodeURIComponent).join("/");
  return <ChapterReader slug={joined} />;
}
