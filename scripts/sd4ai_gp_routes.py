#!/usr/bin/env python3
"""Phase 4 routes: write every remaining content route as static Next.js pages,
using the shared DocIndex/DocReader components. One file per route, committed
individually."""
import os, subprocess

BASE = "website/src/app"

def W(path, content, msg):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write(content)
    r = subprocess.run(["bash", "/home/z/my-project/scripts/commit_one.sh", path, msg],
                        capture_output=True, text=True)
    ok = "PUSHED" in (r.stdout + r.stderr)
    print(("ok: " if ok else "FAIL: ") + msg)

# ---------- labs ----------
W(f"{BASE}/labs/page.tsx", """import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = {
  title: "Labs",
  description: "28 hands-on labs on real public datasets — build recommenders, RAG pipelines, and agents, then break them on purpose.",
};

export default function LabsPage() {
  return (
    <DocIndex
      collection="labs"
      heading="Hands-on Labs"
      blurb="Build a working mini-version of every system — on real data — then break it on purpose. 25 labs + 3 capstones, laptop CPU, no paid APIs."
      detailPath={(d) => `/labs/${d.group}/${d.id}`}
      renderCard={(d) => (
        <>
          <p className="text-xs font-medium text-sky-600 dark:text-sky-400">{String(d.id)}</p>
          <p className="mt-0.5 font-semibold text-slate-900 dark:text-white">{String(d["You will build"] ?? "Lab").slice(0, 90)}</p>
          <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
            {String(d.Dataset ?? "").slice(0, 60)} · {String(d["Est. time"] ?? "2-3h")}
          </p>
        </>
      )}
    />
  );
}
""", "feat(website): /labs index — filterable lab catalog with dataset and time estimates")

W(f"{BASE}/labs/[group]/[id]/page.tsx", """import type { Metadata } from "next";
import { LabReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Lab" };

export default async function LabPage({
  params,
}: {
  params: Promise<{ group: string; id: string }>;
}) {
  const { group, id } = await params;
  return <LabReader group={group} id={id} />;
}
""", "feat(website): /labs/[group]/[id] — lab detail route (skeleton; reader tabs wired next)")

# ---------- case studies ----------
W(f"{BASE}/case-studies/page.tsx", """import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = {
  title: "Case Studies",
  description: "Ten original reference architectures — requirements, budgets, APIs, data models, failure handling, and deployment for the systems interviewers ask about.",
};

export default function CaseStudiesPage() {
  return (
    <DocIndex
      collection="case-studies"
      heading="Architecture Case Studies"
      blurb="Build-oriented reference designs: requirements to deployment. The interview performance of the same systems lives in the mock interviews."
      detailPath={(d) => `/case-studies/${d.slug}`}
      renderCard={(d) => (
        <>
          <p className="font-semibold text-slate-900 dark:text-white">{String(d.title).replace(/^Case Study: /, "")}</p>
          <p className="mt-1 line-clamp-2 text-sm text-slate-500 dark:text-slate-400">{String(d.subtitle)}</p>
        </>
      )}
    />
  );
}
""", "feat(website): /case-studies index")

W(f"{BASE}/case-studies/[slug]/page.tsx", """import type { Metadata } from "next";
import { CaseStudyReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Case Study" };

export default async function CaseStudyPage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <CaseStudyReader slug={slug} />;
}
""", "feat(website): /case-studies/[slug] — case study reader route")

# ---------- interview hub ----------
W(f"{BASE}/interview/page.tsx", """import type { Metadata } from "next";
import { InterviewHub } from "@/components/InterviewViews";

export const metadata: Metadata = {
  title: "Interview Prep",
  description: "67 graded scenario questions, 16 full mock interviews, 12 coding problems, 232 flashcards — the performance layer of the course.",
};

export default function InterviewPage() {
  return <InterviewHub />;
}
""", "feat(website): /interview hub route")

W(f"{BASE}/interview/banks/page.tsx", """import type { Metadata } from "next";
import { QuestionBanks } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Question Banks" };

export default function BanksPage() {
  return <QuestionBanks />;
}
""", "feat(website): /interview/banks — hidden-solution question banks route")

W(f"{BASE}/interview/coding/page.tsx", """import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = { title: "Coding Problems" };

export default function CodingPage() {
  return (
    <DocIndex
      collection="coding"
      heading="Coding Problems"
      blurb="12 interview-style coding problems — candidate generation, hybrid fusion, injection fuzzers, cost optimizers. Full specs on GitHub."
      detailPath={(d) => `/interview/coding/${d.slug}`}
    />
  );
}
""", "feat(website): /interview/coding index")

W(f"{BASE}/interview/coding/[slug]/page.tsx", """import type { Metadata } from "next";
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
""", "feat(website): /interview/coding/[slug] reader")

W(f"{BASE}/interview/mocks/page.tsx", """import type { Metadata } from "next";
import { MockIndex } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Mock Interviews" };

export default function MocksPage() {
  return <MockIndex />;
}
""", "feat(website): /interview/mocks — mock interview index with timers")

W(f"{BASE}/interview/mocks/[slug]/page.tsx", """import type { Metadata } from "next";
import { MockReader } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Mock Interview" };

export default async function MockDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <MockReader slug={slug} />;
}
""", "feat(website): /interview/mocks/[slug] reader with the 45-minute timer")

W(f"{BASE}/interview/flashcards/page.tsx", """import type { Metadata } from "next";
import { DeckIndex } from "@/components/InterviewViews";

export const metadata: Metadata = { title: "Flashcards" };

export default function FlashcardsPage() {
  return <DeckIndex />;
}
""", "feat(website): /interview/flashcards — interactive deck browser")

W(f"{BASE}/interview/one-pagers/page.tsx", """import type { Metadata } from "next";
import { DocIndex } from "@/components/DocViews";

export const metadata: Metadata = { title: "One-Pagers" };

export default function OnePagersPage() {
  return (
    <DocIndex
      collection="one-pagers"
      heading="System Design One-Pagers"
      blurb="Ten classic systems on one page each — the spine, the numbers, the interview line."
      detailPath={(d) => `/interview/one-pagers/${d.slug}`}
    />
  );
}
""", "feat(website): /interview/one-pagers index")

W(f"{BASE}/interview/one-pagers/[slug]/page.tsx", """import type { Metadata } from "next";
import { DocReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "One-Pager" };

export default async function OnePagerDetail({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  return <DocReader collection="one-pagers" slug={slug} title="One-Pager" blurb="Back to one-pagers" />;
}
""", "feat(website): /interview/one-pagers/[slug] reader")

# ---------- reference surfaces ----------
W(f"{BASE}/cheatsheets/page.tsx", """import type { Metadata } from "next";
import { CheatsheetIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Cheatsheets",
  description: "15 one-page reference cards — latency numbers, cost economics, quantization, drift, the six words that unlock everything.",
};

export default function CheatsheetsPage() {
  return <CheatsheetIndex />;
}
""", "feat(website): /cheatsheets index")

W(f"{BASE}/cheatsheets/[slug]/page.tsx", """import type { Metadata } from "next";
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
""", "feat(website): /cheatsheets/[slug] reader")

W(f"{BASE}/field-notes/page.tsx", """import type { Metadata } from "next";
import { FieldNotesIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Field Notes",
  description: "12 documented real-world AI failures — Amazon's biased hiring tool, the chatbot that lost in court — and the lessons each teaches.",
};

export default function FieldNotesPage() {
  return <FieldNotesIndex />;
}
""", "feat(website): /field-notes index")

W(f"{BASE}/field-notes/[slug]/page.tsx", """import type { Metadata } from "next";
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
""", "feat(website): /field-notes/[slug] reader")

W(f"{BASE}/datasets/page.tsx", """import type { Metadata } from "next";
import { DatasetsIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Datasets",
  description: "Dataset cards for every lab — sources, licenses, known quirks, and the honest limitations.",
};

export default function DatasetsPage() {
  return <DatasetsIndex />;
}
""", "feat(website): /datasets index")

W(f"{BASE}/datasets/[slug]/page.tsx", """import type { Metadata } from "next";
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
""", "feat(website): /datasets/[slug] reader")

W(f"{BASE}/glossary/page.tsx", """import type { Metadata } from "next";
import { GlossaryView } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Glossary",
  description: "Plain-English glossary — one term, one analogy.",
};

export default function GlossaryPage() {
  return <GlossaryView />;
}
""", "feat(website): /glossary — searchable glossary route")

print("content routes written")
