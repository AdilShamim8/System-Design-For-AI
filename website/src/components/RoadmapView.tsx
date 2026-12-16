"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { loadContent } from "@/lib/content";
import { useProgress } from "@/lib/progress";
import type { Chapter } from "@/components/ChapterViews";

type Stage = {
  id: string;
  label: string;
  desc: string;
  color: string;
  dot: string;
  chapterPrefixes: string[]; // chapter track ids included
};

const STAGES: Stage[] = [
  { id: "foundations", label: "Foundations", desc: "Latency, throughput, tradeoffs, requests, the shared language", color: "border-sky-400 bg-sky-50 dark:bg-sky-950/40", dot: "bg-sky-500", chapterPrefixes: ["foundations"] },
  { id: "ml", label: "ML Systems", desc: "Recommenders, ranking, fraud, forecasting, drift", color: "border-emerald-400 bg-emerald-50 dark:bg-emerald-950/40", dot: "bg-emerald-500", chapterPrefixes: ["ml"] },
  { id: "genai", label: "Generative AI & RAG", desc: "LLMs, embeddings, retrieval, RAG, evaluation", color: "border-amber-400 bg-amber-50 dark:bg-amber-950/40", dot: "bg-amber-500", chapterPrefixes: ["genai"] },
  { id: "agentic", label: "Agentic AI", desc: "Loops, tools, memory, guardrails, multi-agent", color: "border-rose-400 bg-rose-50 dark:bg-rose-950/40", dot: "bg-rose-500", chapterPrefixes: ["agentic"] },
  { id: "cross", label: "AI Infrastructure", desc: "Observability, cost, serving, incident response", color: "border-violet-400 bg-violet-50 dark:bg-violet-950/40", dot: "bg-violet-500", chapterPrefixes: ["cross-cutting"] },
  { id: "distributed", label: "Distributed Systems", desc: "Replication, quorums, consistent hashing, 2PC/sagas, Raft, streams", color: "border-slate-400 bg-slate-50 dark:bg-slate-900", dot: "bg-slate-500", chapterPrefixes: ["distributed"] },
  { id: "studio", label: "Architecture Case Studies", desc: "Design-studio chapters: ship the capstones", color: "border-cyan-400 bg-cyan-50 dark:bg-cyan-950/40", dot: "bg-cyan-500", chapterPrefixes: ["capstone"] },
];

const INTERVIEW = { id: "interview", label: "Interview Preparation", desc: "67 questions · 16 mocks · 12 coding · 232 cards" };

const ROLE_PATHS: Record<string, { label: string; stages: string[]; note: string }> = {
  beginner: { label: "Beginner", stages: ["foundations", "ml", "genai", "agentic", "cross", "studio"], note: "All six stages, in order — ~4 months at 5 h/week" },
  swe: { label: "Software engineer", stages: ["foundations", "genai", "agentic", "cross", "studio"], note: "Skim the ML stage's lifecycle idea, sprint GenAI — ~6 weeks" },
  mle: { label: "ML engineer", stages: ["foundations", "genai", "agentic", "cross", "studio"], note: "You know models; learn the systems around them — ~8 weeks" },
  aie: { label: "AI engineer", stages: ["agentic", "cross", "studio"], note: "You ship LLM apps; deepen agents + production — 2-4 weeks" },
};

export function RoadmapView() {
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [role, setRole] = useState<string>("beginner");
  const [view, setView] = useState<"diagram" | "list">("diagram");
  const { isDone } = useProgress();

  useEffect(() => {
    loadContent<Chapter[]>("chapters-index").then(setChapters);
  }, []);

  const chaptersFor = (stage: Stage) =>
    chapters.filter((c) => stage.chapterPrefixes.includes(c.track));

  const stageDone = (stage: Stage) => {
    const list = chaptersFor(stage);
    return list.filter((c) => isDone(c.slug)).length;
  };

  const highlightedStages = useMemo(() => new Set(ROLE_PATHS[role]?.stages ?? []), [role]);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <header>
        <h1 className="text-3xl font-bold tracking-tight">The AI Systems Engineering Roadmap</h1>
        <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">
          Six stages, one deliberate order, every node linked to real content. Mark chapters complete as you go —
          progress lives on this device.
        </p>
      </header>

      {/* role switcher */}
      <div className="mt-6 flex flex-wrap items-center gap-2" role="group" aria-label="Learning path by role">
        {Object.entries(ROLE_PATHS).map(([key, p]) => (
          <button
            key={key}
            onClick={() => setRole(key)}
            aria-pressed={role === key}
            className={`rounded-full px-4 py-1.5 text-sm font-medium transition ${
              role === key
                ? "bg-sky-600 text-white"
                : "border border-slate-300 text-slate-600 hover:border-sky-400 hover:text-sky-700 dark:border-slate-700 dark:text-slate-300"
            }`}
          >
            {p.label}
          </button>
        ))}
        <span className="ml-2 text-xs text-slate-400">{ROLE_PATHS[role].note}</span>
      </div>

      {/* diagram/list toggle for accessibility */}
      <div className="mt-4 flex items-center gap-2 text-sm">
        <button onClick={() => setView("diagram")} aria-pressed={view === "diagram"}
          className={`rounded-md px-3 py-1 font-medium ${view === "diagram" ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900" : "text-slate-500"}`}>
          Diagram view
        </button>
        <button onClick={() => setView("list")} aria-pressed={view === "list"}
          className={`rounded-md px-3 py-1 font-medium ${view === "list" ? "bg-slate-900 text-white dark:bg-white dark:text-slate-900" : "text-slate-500"}`}>
          List view (keyboard-friendly)
        </button>
      </div>

      {view === "diagram" ? (
        <div className="mt-10">
          {/* the vertical spine — mobile-friendly by construction */}
          <ol className="relative mx-auto max-w-3xl space-y-6 border-l-2 border-dashed border-slate-300 pl-8 dark:border-slate-700">
            {STAGES.map((stage, i) => {
              const list = chaptersFor(stage);
              const doneN = stageDone(stage);
              const dim = !highlightedStages.has(stage.id);
              return (
                <li key={stage.id} className={`relative ${dim ? "opacity-45" : ""}`}>
                  <span className={`absolute -left-[38px] top-1 h-4 w-4 rounded-full border-2 border-white shadow ${stage.dot} dark:border-slate-950`} aria-hidden="true" />
                  <div className={`rounded-2xl border-2 p-5 ${stage.color}`}>
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <p className="font-bold text-slate-900 dark:text-white">
                        <span className="mr-2 text-sm font-semibold text-slate-400">Stage {i + 1}</span>
                        {stage.label}
                      </p>
                      {list.length > 0 && (
                        <span className="rounded-full bg-white/80 px-2.5 py-0.5 text-xs font-medium text-slate-600 dark:bg-slate-900/80 dark:text-slate-300">
                          {doneN}/{list.length} done
                        </span>
                      )}
                    </div>
                    <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{stage.desc}</p>
                    <div className="mt-3 flex flex-wrap gap-1.5">
                      {list.map((c) => (
                        <Link key={c.slug} href={`/learn/${c.slug}`}
                          title={`${c.chapter_id} — ${c.title}`}
                          className={`rounded-md px-2 py-1 text-xs font-medium transition hover:underline ${
                            isDone(c.slug)
                              ? "bg-emerald-600 text-white"
                              : "bg-white/80 text-slate-700 dark:bg-slate-900/80 dark:text-slate-200"
                          }`}>
                          {isDone(c.slug) ? "✓ " : ""}{c.chapter_id}
                        </Link>
                      ))}
                    </div>
                  </div>
                </li>
              );
            })}
            {/* interview as the capstone */}
            <li className="relative">
              <span className="absolute -left-[38px] top-1 h-4 w-4 rounded-full border-2 border-white bg-indigo-600 shadow dark:border-slate-950" aria-hidden="true" />
              <div className="rounded-2xl border-2 border-indigo-400 bg-indigo-50 p-5 dark:bg-indigo-950/40">
                <p className="font-bold text-slate-900 dark:text-white">
                  <span className="mr-2 text-sm font-semibold text-slate-400">Capstone</span>
                  {INTERVIEW.label}
                </p>
                <p className="mt-1 text-sm text-slate-600 dark:text-slate-300">{INTERVIEW.desc}</p>
                <Link href="/interview" className="mt-3 inline-block rounded-md bg-white/80 px-2 py-1 text-xs font-medium text-slate-700 hover:underline dark:bg-slate-900/80 dark:text-slate-200">
                  Open interview prep →
                </Link>
              </div>
            </li>
          </ol>
        </div>
      ) : (
        /* list view: a real outline, fully keyboard navigable */
        <div className="mt-10 max-w-3xl space-y-8">
          {STAGES.map((stage) => {
            const list = chaptersFor(stage);
            return (
              <section key={stage.id}>
                <h2 className={`text-lg font-bold ${highlightedStages.has(stage.id) ? "" : "opacity-45"}`}>
                  {stage.label} <span className="text-sm font-normal text-slate-400">({stageDone(stage)}/{list.length} done)</span>
                </h2>
                <ol className="mt-3 space-y-1.5">
                  {list.map((c) => (
                    <li key={c.slug}>
                      <Link href={`/learn/${c.slug}`} className="group flex items-baseline gap-2 text-sm">
                        <span className="font-mono text-xs text-slate-400">{c.chapter_id}</span>
                        <span className="text-slate-700 group-hover:text-sky-600 dark:text-slate-200">{c.title}</span>
                        {isDone(c.slug) && <span aria-label="completed" className="text-emerald-600">✓</span>}
                      </Link>
                    </li>
                  ))}
                </ol>
              </section>
            );
          })}
          <section>
            <h2 className="text-lg font-bold">{INTERVIEW.label}</h2>
            <Link href="/interview" className="mt-2 inline-block text-sm text-sky-600 hover:underline">Open interview prep →</Link>
          </section>
        </div>
      )}

      <p className="mt-12 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-500 dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
        Prerequisites follow the chapter frontmatter (validated by CI — no cycles). Dimmed stages are outside your
        selected path but remain open — the path is advice, not a wall.
      </p>
    </div>
  );
}
