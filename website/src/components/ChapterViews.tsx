"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { loadContent } from "@/lib/content";
import { useProgress } from "@/lib/progress";
import { MarkdownDoc } from "@/components/MarkdownDoc";

export type Chapter = {
  chapter_id: string; title: string; topic: string; track: string; trackLabel: string;
  est_read_minutes: number; prerequisites: string[]; teaching_goal: string; status: string;
  slug: string; file: string; github: string;
  toc: { level: number; title: string; slug: string }[];
  body: string; wordCount: number;
};
type Track = { dir: string; id: string; label: string; color: string };

const TRACK_ORDER = ["foundations", "ml", "genai", "agentic", "cross-cutting", "capstone", "distributed"];

export function ChapterIndex() {
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [tracks, setTracks] = useState<Track[]>([]);
  const [q, setQ] = useState("");
  const [trackFilter, setTrackFilter] = useState("all");
  const { isDone } = useProgress();

  useEffect(() => {
    loadContent<Chapter[]>("chapters").then(setChapters);
    loadContent<Track[]>("tracks").then(setTracks);
  }, []);

  const doneCount = useMemo(
    () => chapters.filter((c) => isDone(c.slug)).length,
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [chapters, isDone]
  );

  const filtered = chapters.filter(
    (c) =>
      (trackFilter === "all" || c.track === trackFilter) &&
      (!q ||
        c.title.toLowerCase().includes(q.toLowerCase()) ||
        c.topic.toLowerCase().includes(q.toLowerCase()) ||
        c.chapter_id.toLowerCase().includes(q.toLowerCase()))
  );

  const byTrack = TRACK_ORDER.map((t) => ({
    label: tracks.find((x) => x.id === t)?.label || t,
    chapters: filtered.filter((c) => c.track === t),
  })).filter((g) => g.chapters.length);

  if (!chapters.length)
    return <p className="p-8 text-slate-500">Loading curriculum…</p>;

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">Chapters</h1>
        <p className="mt-2 text-slate-500 dark:text-slate-400">
          {chapters.length} story-driven chapters across six tracks · {doneCount} completed on this device
        </p>
        <div className="mt-6 flex flex-col gap-3 sm:flex-row">
          <input
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="Search chapters…"
            aria-label="Search chapters"
            className="w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20 dark:border-slate-700 dark:bg-slate-900"
          />
          <select
            value={trackFilter}
            onChange={(e) => setTrackFilter(e.target.value)}
            aria-label="Filter by track"
            className="rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm shadow-sm dark:border-slate-700 dark:bg-slate-900"
          >
            <option value="all">All tracks</option>
            {tracks.map((t) => (
              <option key={t.id} value={t.id}>{t.label}</option>
            ))}
          </select>
        </div>
      </header>

      {byTrack.map((group) => (
        <section key={group.label} className="mb-10">
          <h2 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-500 dark:text-slate-400">
            {group.label}
          </h2>
          <div className="grid gap-3">
            {group.chapters.map((c) => (
              <Link
                key={c.slug}
                href={`/learn/${c.slug}`}
                className="group flex items-start justify-between gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-sky-300 hover:shadow dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700"
              >
                <div className="min-w-0">
                  <p className="text-xs font-medium text-sky-600 dark:text-sky-400">
                    {c.chapter_id} · {c.est_read_minutes} min read
                  </p>
                  <p className="mt-0.5 font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">
                    {c.title}
                  </p>
                  <p className="mt-1 line-clamp-1 text-sm text-slate-500 dark:text-slate-400">{c.topic}</p>
                </div>
                {isDone(c.slug) && (
                  <span className="mt-1 shrink-0 rounded-full bg-emerald-100 px-2.5 py-0.5 text-xs font-medium text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300">
                    ✓ Done
                  </span>
                )}
              </Link>
            ))}
          </div>
        </section>
      ))}
      {!filtered.length && (
        <p className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-slate-500 dark:border-slate-700">
          No chapters match your filter.
        </p>
      )}
    </div>
  );
}

const TRACK_BADGE: Record<string, string> = {
  foundations: "bg-sky-100 text-sky-700 dark:bg-sky-950 dark:text-sky-300",
  ml: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300",
  genai: "bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-300",
  agentic: "bg-rose-100 text-rose-700 dark:bg-rose-950 dark:text-rose-300",
  "cross-cutting": "bg-violet-100 text-violet-700 dark:bg-violet-950 dark:text-violet-300",
  capstone: "bg-cyan-100 text-cyan-700 dark:bg-cyan-950 dark:text-cyan-300",
  distributed: "bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300",
};

export function ChapterReader({ slug }: { slug: string }) {
  const [chapters, setChapters] = useState<Chapter[]>([]);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const { toggle, isDone } = useProgress();
  const [dark, setDark] = useState(false);

  useEffect(() => {
    loadContent<Chapter[]>("chapters").then(setChapters);
    setDark(document.documentElement.classList.contains("dark"));
  }, []);

  const idx = chapters.findIndex((c) => c.slug === slug);
  const chapter = idx >= 0 ? chapters[idx] : null;
  const prev = idx > 0 ? chapters[idx - 1] : null;
  const next = idx >= 0 && idx < chapters.length - 1 ? chapters[idx + 1] : null;

  if (!chapters.length)
    return <p className="p-8 text-slate-500">Loading chapter…</p>;
  if (!chapter)
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Chapter not found</h1>
        <p className="mt-2 text-slate-500">The chapter <code>{slug}</code> doesn&apos;t exist.</p>
        <Link href="/learn" className="mt-4 inline-block text-sky-600 hover:underline">← All chapters</Link>
      </div>
    );

  const sidebarChapters = chapters;

  return (
    <div className="mx-auto flex max-w-7xl gap-8 px-4 py-8 sm:px-6">
      {/* curriculum sidebar */}
      <aside className={`${sidebarOpen ? "block" : "hidden"} fixed inset-x-0 top-16 z-40 max-h-[70vh] overflow-y-auto border-b border-slate-200 bg-white p-4 shadow-lg dark:border-slate-800 dark:bg-slate-950 md:sticky md:top-24 md:z-0 md:block md:max-h-[calc(100vh-8rem)] md:w-64 md:shrink-0 md:border-0 md:bg-transparent md:p-0 md:shadow-none"}`}>
        <p className="mb-2 text-xs font-semibold uppercase tracking-wide text-slate-500">Curriculum</p>
        <nav aria-label="Curriculum" className="space-y-0.5">
          {sidebarChapters.map((c) => (
            <Link
              key={c.slug}
              href={`/learn/${c.slug}`}
              onClick={() => setSidebarOpen(false)}
              className={`block truncate rounded-md px-2.5 py-1.5 text-sm ${
                c.slug === slug
                  ? "bg-sky-50 font-medium text-sky-700 dark:bg-sky-950/60 dark:text-sky-300"
                  : "text-slate-600 hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"
              }`}
            >
              {isDone(c.slug) ? "✓ " : ""}{c.chapter_id} — {c.title}
            </Link>
          ))}
        </nav>
      </aside>

      <div className="min-w-0 flex-1">
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="mb-4 rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium dark:border-slate-700 md:hidden"
          aria-expanded={sidebarOpen}
        >
          {sidebarOpen ? "Hide curriculum" : "Show curriculum"}
        </button>

        {/* breadcrumb */}
        <nav aria-label="Breadcrumb" className="mb-4 text-sm text-slate-500 dark:text-slate-400">
          <ol className="flex flex-wrap items-center gap-1.5">
            <li><Link href="/learn" className="hover:text-sky-600">Chapters</Link></li>
            <li aria-hidden="true">/</li>
            <li>{chapter.trackLabel}</li>
            <li aria-hidden="true">/</li>
            <li className="text-slate-900 dark:text-white">{chapter.chapter_id}</li>
          </ol>
        </nav>

        <article>
          <header className="mb-8 border-b border-slate-200 pb-6 dark:border-slate-800">
            <div className="flex flex-wrap items-center gap-2">
              <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${TRACK_BADGE[chapter.track] || ""}`}>
                {chapter.chapter_id}
              </span>
              <span className="text-xs text-slate-500">{chapter.est_read_minutes} min read · {chapter.status}</span>
            </div>
            <h1 className="mt-3 text-3xl font-bold tracking-tight sm:text-4xl">{chapter.title}</h1>
            {chapter.teaching_goal && (
              <div className="mt-4 rounded-xl border border-sky-200 bg-sky-50 p-4 text-sm dark:border-sky-900 dark:bg-sky-950/40">
                <p className="font-semibold text-sky-800 dark:text-sky-200">Learning objective</p>
                <p className="mt-1 text-slate-700 dark:text-slate-300">{chapter.teaching_goal}</p>
              </div>
            )}
            <div className="mt-4 flex flex-wrap items-center gap-3">
              <button
                onClick={() => toggle(chapter.slug)}
                aria-pressed={isDone(chapter.slug)}
                className={`rounded-lg px-4 py-2 text-sm font-medium transition ${
                  isDone(chapter.slug)
                    ? "bg-emerald-600 text-white hover:bg-emerald-700"
                    : "border border-slate-300 text-slate-700 hover:border-emerald-400 hover:text-emerald-700 dark:border-slate-700 dark:text-slate-200"
                }`}
              >
                {isDone(chapter.slug) ? "✓ Completed" : "Mark as complete"}
              </button>
              <a href={chapter.github} target="_blank" rel="noopener noreferrer" className="text-sm text-slate-500 underline decoration-dotted hover:text-sky-600 dark:text-slate-400">
                Edit on GitHub
              </a>
              <a
                href={`https://github.com/AdilShamim8/System-Design-For-AI/issues/new?title=${encodeURIComponent(`[chapter ${chapter.chapter_id}] report an issue`)}`}
                target="_blank" rel="noopener noreferrer"
                className="text-sm text-slate-500 underline decoration-dotted hover:text-sky-600 dark:text-slate-400"
              >
                Report an issue
              </a>
              {chapter.prerequisites.length > 0 && (
                <span className="text-xs text-slate-400">
                  Prerequisites: {chapter.prerequisites.join(", ")}
                </span>
              )}
            </div>
          </header>

          <MarkdownDoc body={chapter.body} toc={chapter.toc} dark={dark} />
        </article>

        {/* prev / next */}
        <nav aria-label="Chapter navigation" className="mt-12 grid gap-4 border-t border-slate-200 pt-6 dark:border-slate-800 sm:grid-cols-2">
          {prev ? (
            <Link href={`/learn/${prev.slug}`} className="group rounded-xl border border-slate-200 p-4 transition hover:border-sky-300 dark:border-slate-800 dark:hover:border-sky-700">
              <p className="text-xs text-slate-400">← Previous</p>
              <p className="mt-1 font-medium group-hover:text-sky-700 dark:group-hover:text-sky-300">{prev.chapter_id} — {prev.title}</p>
            </Link>
          ) : <span />}
          {next ? (
            <Link href={`/learn/${next.slug}`} className="group rounded-xl border border-slate-200 p-4 text-right transition hover:border-sky-300 dark:border-slate-800 dark:hover:border-sky-700">
              <p className="text-xs text-slate-400">Next →</p>
              <p className="mt-1 font-medium group-hover:text-sky-700 dark:group-hover:text-sky-300">{next.chapter_id} — {next.title}</p>
            </Link>
          ) : <span />}
        </nav>
      </div>
    </div>
  );
}
