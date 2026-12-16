"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { loadContent, GITHUB_REPO } from "@/lib/content";
import { useProgress } from "@/lib/progress";
import type { Chapter, } from "@/components/ChapterViews";
import type { SimpleDoc } from "@/components/DocViews";

type Stats = Record<string, number>;
type CaseStudy = SimpleDoc & { subtitle?: string };

const TRACKS: { id: string; label: string; desc: string; color: string; bar: string }[] = [
  { id: "foundations", label: "Module 0 · Start Here", desc: "Latency, throughput, tradeoffs, boxes and arrows — the shared language.", color: "text-sky-600 dark:text-sky-400", bar: "bg-sky-500" },
  { id: "ml", label: "Track A · Classical ML", desc: "Recommenders, ranking, fraud, forecasting — and when they rot.", color: "text-emerald-600 dark:text-emerald-400", bar: "bg-emerald-500" },
  { id: "genai", label: "Track B · GenAI / LLM", desc: "RAG from scratch, honest evaluation, cost control.", color: "text-amber-600 dark:text-amber-400", bar: "bg-amber-500" },
  { id: "agentic", label: "Track C · Agentic AI", desc: "Loops, tool contracts, guardrails, memory, multi-agent.", color: "text-rose-600 dark:text-rose-400", bar: "bg-rose-500" },
  { id: "cross-cutting", label: "Cross-Cutting", desc: "Observability, cost, deployment, incident response.", color: "text-violet-600 dark:text-violet-400", bar: "bg-violet-500" },
  { id: "capstone", label: "Capstone Studio", desc: "Ship something real: support bot, platform, coding agent.", color: "text-cyan-600 dark:text-cyan-400", bar: "bg-cyan-500" },
  { id: "distributed", label: "Track D · Distributed Systems", desc: "Replication, quorums, hashing, 2PC, Raft, streams — the substrate.", color: "text-slate-600 dark:text-slate-300", bar: "bg-slate-500" },
];

const PATHS = [
  { name: "Beginner", detail: "New to AI systems", route: "/learn", cta: "Start at Module 0", time: "~4 months at 5 h/week" },
  { name: "Software engineer", detail: "Coming from backend/web", route: "/learn", cta: "Skim A.0, sprint B", time: "~6 weeks for Track B" },
  { name: "ML engineer", detail: "Knows models, needs systems", route: "/learn", cta: "Start at B.2 (RAG)", time: "~8 weeks for B + C" },
  { name: "AI engineer", detail: "Building LLM apps today", route: "/interview", cta: "Go straight to mocks", time: "2-4 weeks to sharpen" },
];

export function Home() {
  const [stats, setStats] = useState<Stats>({});
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [cases, setCases] = useState<CaseStudy[]>([]);
  const { done } = useProgress();

  useEffect(() => {
    loadContent<Stats>("stats").then(setStats);
    loadContent<Chapter[]>("chapters-index").then(setChapters);
    loadContent<CaseStudy[]>("case-studies").then(setCases);
  }, []);

  const trackCounts = TRACKS.map((t) => ({
    ...t,
    n: chapters.filter((c) => c.track === t.id).length,
  }));
  const doneCount = Object.keys(done).length;

  return (
    <div>
      {/* ============ 1-4: hero ============ */}
      <section className="relative overflow-hidden border-b border-slate-200 bg-gradient-to-b from-sky-50 via-white to-white dark:border-slate-800 dark:from-slate-900 dark:via-slate-950 dark:to-slate-950">
        <div aria-hidden="true" className="pointer-events-none absolute inset-0 opacity-[0.35] dark:opacity-20"
          style={{ backgroundImage: "radial-gradient(circle at 20% 30%, rgba(14,165,233,0.25) 0%, transparent 45%), radial-gradient(circle at 80% 10%, rgba(99,102,241,0.2) 0%, transparent 40%)" }} />
        <div className="relative mx-auto max-w-7xl px-4 pb-16 pt-20 text-center sm:px-6 sm:pb-20 sm:pt-28">
          <p className="mx-auto mb-5 inline-flex items-center gap-2 rounded-full border border-sky-200 bg-white/80 px-4 py-1.5 text-xs font-medium text-sky-700 shadow-sm dark:border-sky-800 dark:bg-slate-900/80 dark:text-sky-300">
            <span className="h-2 w-2 rounded-full bg-emerald-500" aria-hidden="true" />
            Free and open source · MIT · no GPU required
          </p>
          <h1 className="mx-auto max-w-3xl text-4xl font-bold tracking-tight text-slate-900 sm:text-6xl dark:text-white">
            Design AI systems by{" "}
            <span className="bg-gradient-to-r from-sky-500 to-indigo-600 bg-clip-text text-transparent">building them</span>
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-slate-600 dark:text-slate-300">
            {stats.chapters ?? 40} story-driven chapters, {stats.labs ?? 28} hands-on labs on real data, and{" "}
            {stats.mocks ?? 16} mock interviews — from your first tradeoff to a design you can defend with numbers.
          </p>
          <div className="mt-10 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Link href="/learn" className="w-full rounded-xl bg-sky-600 px-8 py-3.5 text-base font-semibold text-white shadow-lg shadow-sky-600/20 transition hover:bg-sky-700 sm:w-auto">
              Start Learning
            </Link>
            <Link href="/roadmap" className="w-full rounded-xl border border-slate-300 bg-white px-8 py-3.5 text-base font-semibold text-slate-700 shadow-sm transition hover:border-sky-400 hover:text-sky-700 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 sm:w-auto">
              Explore Roadmap
            </Link>
            <a href={GITHUB_REPO} target="_blank" rel="noopener noreferrer" className="inline-flex items-center gap-2 px-4 py-3.5 text-sm font-medium text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white">
              <svg className="h-5 w-5" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 .5C5.65.5.5 5.65.5 12c0 5.08 3.29 9.39 7.86 10.91.58.11.79-.25.79-.56v-2.17c-3.2.7-3.87-1.37-3.87-1.37-.52-1.33-1.28-1.68-1.28-1.68-1.05-.72.08-.7.08-.7 1.16.08 1.77 1.19 1.77 1.19 1.03 1.77 2.7 1.26 3.36.96.1-.75.4-1.26.73-1.55-2.55-.29-5.23-1.28-5.23-5.68 0-1.26.45-2.28 1.19-3.09-.12-.29-.52-1.46.11-3.05 0 0 .97-.31 3.18 1.18a11.1 11.1 0 0 1 5.79 0c2.2-1.49 3.17-1.18 3.17-1.18.63 1.59.23 2.76.11 3.05.74.81 1.19 1.83 1.19 3.09 0 4.41-2.69 5.38-5.25 5.66.41.36.78 1.06.78 2.14v3.17c0 .31.21.68.8.56A10.52 10.52 0 0 0 23.5 12C23.5 5.65 18.35.5 12 .5Z" /></svg>
              GitHub
            </a>
          </div>
          <p className="mt-8 text-xs text-slate-400 dark:text-slate-500">
            {doneCount > 0
              ? `You've completed ${doneCount} chapter${doneCount === 1 ? "" : "s"} on this device — keep going.`
              : "Progress is stored locally on your device. No accounts, no tracking."}
          </p>
        </div>
      </section>

      {/* ============ 6: stats ============ */}
      <section aria-label="Course statistics" className="border-b border-slate-200 bg-white py-10 dark:border-slate-800 dark:bg-slate-950">
        <div className="mx-auto grid max-w-7xl grid-cols-2 gap-6 px-4 sm:grid-cols-3 lg:grid-cols-6 sm:px-6">
          {[
            { v: stats.chapters ?? 40, l: "Chapters" },
            { v: stats.labs ?? 28, l: "Hands-on labs" },
            { v: stats.bank_questions ?? 67, l: "Practice questions" },
            { v: stats.mocks ?? 16, l: "Mock interviews" },
            { v: stats.flashcard_cards ?? 232, l: "Flashcards" },
            { v: "$0", l: "Forever" },
          ].map((s) => (
            <div key={s.l} className="text-center">
              <p className="text-3xl font-bold tracking-tight text-slate-900 dark:text-white">{s.v}</p>
              <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{s.l}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ============ 5 + 10: roadmap teaser + methodology ============ */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="grid gap-10 lg:grid-cols-2">
          <div>
            <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">The visual roadmap</h2>
            <p className="mt-3 text-slate-600 dark:text-slate-300">
              Six tracks in a deliberate order — each concept rests on the ones before it, and every node links to real content.
            </p>
            <ol className="mt-6 space-y-3">
              {trackCounts.map((t, i) => (
                <li key={t.id}>
                  <Link href="/roadmap" className="group flex items-center gap-4 rounded-xl border border-slate-200 bg-white p-3.5 transition hover:border-sky-300 hover:shadow-sm dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700">
                    <span className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-slate-100 text-sm font-bold dark:bg-slate-800 ${t.color}`}>{i + 1}</span>
                    <span className="min-w-0 flex-1">
                      <span className="block font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">{t.label}</span>
                      <span className="block text-sm text-slate-500 dark:text-slate-400">{t.desc}</span>
                    </span>
                    <span className="shrink-0 text-xs text-slate-400">{t.n} ch.</span>
                  </Link>
                </li>
              ))}
            </ol>
            <Link href="/roadmap" className="mt-4 inline-block text-sm font-medium text-sky-600 hover:underline dark:text-sky-400">
              Explore the full interactive roadmap →
            </Link>
          </div>

          <div>
            <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">One loop, five steps</h2>
            <p className="mt-3 text-slate-600 dark:text-slate-300">
              Every topic follows the same methodology — it&apos;s the whole course:
            </p>
            <ol className="mt-6 space-y-3">
              {[
                { n: "Read", d: "A short story-driven chapter that makes the concept click.", href: "/learn", accent: "border-l-sky-500" },
                { n: "Do", d: "Build it yourself on a real public dataset.", href: "/labs", accent: "border-l-emerald-500" },
                { n: "Break", d: "Study a real, documented AI failure and its lesson.", href: "/field-notes", accent: "border-l-rose-500" },
                { n: "Perform", d: "Answer scenario questions, run timed mocks, drill the screen.", href: "/interview", accent: "border-l-amber-500" },
                { n: "Review", d: "Cheatsheets and flashcards so it sticks.", href: "/cheatsheets", accent: "border-l-violet-500" },
              ].map((s, i) => (
                <li key={s.n}>
                  <Link href={s.href} className={`group flex items-center gap-4 rounded-r-xl border-l-4 ${s.accent} bg-slate-50 p-4 transition hover:bg-white hover:shadow-sm dark:bg-slate-900 dark:hover:bg-slate-800`}>
                    <span className="text-xs font-bold uppercase tracking-wide text-slate-400">{i + 1}</span>
                    <span>
                      <span className="block font-semibold text-slate-900 dark:text-white">{s.n}</span>
                      <span className="block text-sm text-slate-500 dark:text-slate-400">{s.d}</span>
                    </span>
                  </Link>
                </li>
              ))}
            </ol>
          </div>
        </div>
      </section>

      {/* ============ 7: role-based paths ============ */}
      <section className="border-y border-slate-200 bg-slate-50 py-16 dark:border-slate-800 dark:bg-slate-900/50">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">Pick your path</h2>
          <p className="mt-2 text-slate-500 dark:text-slate-400">You already have skills. Your path tells you what to skip and what to slow down on.</p>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            {PATHS.map((p) => (
              <div key={p.name} className="flex flex-col rounded-2xl border border-slate-200 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-950">
                <p className="font-semibold text-slate-900 dark:text-white">{p.name}</p>
                <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{p.detail}</p>
                <p className="mt-3 text-xs font-medium text-sky-600 dark:text-sky-400">{p.time}</p>
                <Link href={p.route} className="mt-auto pt-5 text-sm font-semibold text-sky-600 hover:underline dark:text-sky-400">
                  {p.cta} →
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ============ 8: featured case studies ============ */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="flex flex-wrap items-end justify-between gap-3">
          <div>
            <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">Featured case studies</h2>
            <p className="mt-2 text-slate-500 dark:text-slate-400">
              Reference architectures with requirements, budgets, APIs, data models, and failure handling.
            </p>
          </div>
          <Link href="/case-studies" className="text-sm font-medium text-sky-600 hover:underline dark:text-sky-400">
            All {cases.length || 10} case studies →
          </Link>
        </div>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {cases.slice(0, 3).map((c) => (
            <Link key={c.slug} href={`/case-studies/${c.slug}`}
              className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-violet-300 hover:shadow dark:border-slate-800 dark:bg-slate-900 dark:hover:border-violet-700">
              <p className="text-xs font-semibold uppercase tracking-wide text-violet-600 dark:text-violet-400">Reference architecture</p>
              <p className="mt-2 font-semibold text-slate-900 group-hover:text-violet-700 dark:text-white dark:group-hover:text-violet-300">
                {c.title.replace(/^Case Study: /, "")}
              </p>
              <p className="mt-2 line-clamp-2 text-sm text-slate-500 dark:text-slate-400">{c.subtitle}</p>
            </Link>
          ))}
        </div>
      </section>

      {/* ============ 9: featured hands-on projects ============ */}
      <section className="border-y border-slate-200 bg-slate-50 py-16 dark:border-slate-800 dark:bg-slate-900/50">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="flex flex-wrap items-end justify-between gap-3">
            <h2 className="text-2xl font-bold tracking-tight sm:text-3xl">Featured hands-on projects</h2>
            <Link href="/labs" className="text-sm font-medium text-sky-600 hover:underline dark:text-sky-400">
              All {stats.labs ?? 28} labs →
            </Link>
          </div>
          <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {[
              { id: "lab-a2", group: "track-a", name: "The recommender", d: "Item-item CF on real movie ratings — and the popularity spiral it must escape.", track: "Track A" },
              { id: "lab-b2", group: "track-b", name: "RAG from scratch", d: "Embed, index, retrieve, cite — build the whole librarian yourself.", track: "Track B" },
              { id: "lab-c1", group: "track-c", name: "The agent loop", d: "A bounded agent by hand, no framework — budgets outside the model.", track: "Track C" },
              { id: "lab-b3", group: "track-b", name: "Chunking on a 10-K", d: "Measure chunking strategies on the messiest real document there is.", track: "Track B" },
              { id: "lab-a3", group: "track-a", name: "The fraud system", d: "99.83% accuracy, 100% useless — measure with PR curves, decide with money.", track: "Track A" },
              { id: "lab-x3", group: "cross-cutting", name: "Load-test the server", d: "Watch queue depth become tail latency, then fix the ladder.", track: "Cross-cutting" },
            ].map((l) => (
              <Link key={l.id} href={`/labs/${l.group}/${l.id}`}
                className="group rounded-2xl border border-slate-200 bg-white p-6 shadow-sm transition hover:border-emerald-300 hover:shadow dark:border-slate-800 dark:bg-slate-950 dark:hover:border-emerald-700">
                <p className="text-xs font-semibold uppercase tracking-wide text-emerald-600 dark:text-emerald-400">{l.track}</p>
                <p className="mt-2 font-semibold text-slate-900 group-hover:text-emerald-700 dark:text-white dark:group-hover:text-emerald-300">{l.name}</p>
                <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">{l.d}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ============ 11: community ============ */}
      <section className="mx-auto max-w-7xl px-4 py-16 sm:px-6">
        <div className="overflow-hidden rounded-3xl border border-slate-200 bg-gradient-to-br from-slate-900 to-slate-800 p-10 text-center shadow-xl dark:border-slate-700 sm:p-14">
          <h2 className="text-2xl font-bold tracking-tight text-white sm:text-3xl">Built in the open. Improved by people like you.</h2>
          <p className="mx-auto mt-4 max-w-2xl text-slate-300">
            Every chapter, lab, and mock was reviewed, tested, and challenged by contributors. Spotted something wrong?
            That&apos;s a real contribution — the course&apos;s accuracy contract depends on readers who push back.
          </p>
          <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <a href={`${GITHUB_REPO}/blob/main/CONTRIBUTING.md`} target="_blank" rel="noopener noreferrer"
              className="rounded-xl bg-white px-6 py-3 text-sm font-semibold text-slate-900 transition hover:bg-slate-100">
              Read the contribution guide
            </a>
            <a href={`${GITHUB_REPO}/issues`} target="_blank" rel="noopener noreferrer"
              className="rounded-xl border border-slate-600 px-6 py-3 text-sm font-semibold text-white transition hover:border-slate-400">
              Open an issue
            </a>
          </div>
        </div>
      </section>

      {/* ============ 12: license + maintainer ============ */}
      <section className="border-t border-slate-200 py-10 dark:border-slate-800">
        <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 text-center text-sm text-slate-500 sm:flex-row sm:px-6 dark:text-slate-400">
          <p>
            <span className="font-semibold text-slate-900 dark:text-white">System Design for AI</span> — maintained by{" "}
            <a href="https://github.com/AdilShamim8" target="_blank" rel="noopener noreferrer" className="underline decoration-dotted hover:text-sky-600">Adil Shamim</a>.
          </p>
          <p>
            Released under the <a href={`${GITHUB_REPO}/blob/main/LICENSE`} target="_blank" rel="noopener noreferrer" className="underline decoration-dotted hover:text-sky-600">MIT License</a>.
            Content counts verified from canonical metadata.
          </p>
        </div>
      </section>
    </div>
  );
}
