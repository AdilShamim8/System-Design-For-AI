"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { loadContent } from "@/lib/content";
import { MarkdownDoc } from "@/components/MarkdownDoc";

type Bank = {
  file: string; github: string; intro: string; count: number;
  questions: { id: string; answer: string }[];
};
type Mock = { slug: string; title: string; github: string; body: string; toc: { level: number; title: string; slug: string }[] };
type Deck = { slug: string; title: string; cardCount: number; cards: { front: string; back: string }[] };
type Coding = { slug: string; title: string; github: string; body: string };

// ---------------- the hub ----------------
export function InterviewHub() {
  const [stats, setStats] = useState<Record<string, number>>({});
  useEffect(() => { loadContent<Record<string, number>>("stats").then(setStats); }, []);

  const cards = [
    { href: "/interview/banks", title: "Question Banks", desc: `${stats.bank_questions ?? 67} graded scenario questions — attempt before revealing the worked answer.`, icon: "Q" },
    { href: "/interview/mocks", title: "Mock Interviews", desc: `${stats.mocks ?? 16} full 45-minute walkthroughs with curveballs and rubrics — with a built-in timer.`, icon: "M" },
    { href: "/interview/coding", title: "Coding Problems", desc: `${stats.coding_problems ?? 12} interview-style problems from candidate generation to cost optimizers.`, icon: "C" },
    { href: "/interview/flashcards", title: "Flashcards", desc: `${stats.flashcard_cards ?? 232} cards across ${stats.flashcard_decks ?? 10} decks — spaced repetition, flip to reveal.`, icon: "F" },
    { href: "/interview/one-pagers", title: "One-Pagers", desc: "Ten classic systems on one page each — the spine, the numbers, the interview line.", icon: "1" },
  ];

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">Interview Prep</h1>
      <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">
        The performance layer: a repeatable framework, graded practice, timed mocks, and the STAR story bank —
        plus the real numbers from your own labs, which no other candidate will have.
      </p>
      <div className="mt-8 grid gap-4 sm:grid-cols-2">
        {cards.map((c) => (
          <Link key={c.href} href={c.href}
            className="group rounded-xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-sky-300 hover:shadow dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700">
            <p className="font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">{c.title}</p>
            <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">{c.desc}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}

// ---------------- banks (hidden solutions) ----------------
export function QuestionBanks() {
  const [banks, setBanks] = useState<Bank[]>([]);
  const [open, setOpen] = useState<Record<string, boolean>>({});

  useEffect(() => { loadContent<Bank[]>("banks").then(setBanks); }, []);

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <Link href="/interview" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← Interview prep</Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">Question Banks</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">
        Attempt each with a 5-minute spoken sketch <em>before</em> revealing the worked answer — the gap is your study plan.
      </p>
      {banks.map((b) => (
        <section key={b.file} className="mt-10">
          <h2 className="text-xl font-semibold">{b.file.replace(/-/g, " ").replace(/\.md/, "")}</h2>
          <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{b.count} questions</p>
          <div className="mt-4 space-y-3">
            {b.questions.map((q) => (
              <div key={q.id} className="rounded-xl border border-slate-200 dark:border-slate-800">
                <button
                  onClick={() => setOpen((o) => ({ ...o, [q.id]: !o[q.id] }))}
                  aria-expanded={!!open[q.id]}
                  className="flex w-full items-center justify-between gap-3 rounded-t-xl px-4 py-3 text-left font-medium hover:bg-slate-50 dark:hover:bg-slate-800/50"
                >
                  <span>{q.id}</span>
                  <span className="text-xs text-slate-400">{open[q.id] ? "Hide answer" : "Show worked answer"}</span>
                </button>
                {open[q.id] && (
                  <div className="border-t border-slate-200 px-4 py-2 dark:border-slate-800">
                    <MarkdownDoc body={q.answer} />
                  </div>
                )}
              </div>
            ))}
          </div>
        </section>
      ))}
      {!banks.length && <p className="mt-8 text-slate-500">Loading banks…</p>}
    </div>
  );
}

// ---------------- mocks + timer ----------------
function MockTimer() {
  const [seconds, setSeconds] = useState(45 * 60);
  const [running, setRunning] = useState(false);

  useEffect(() => {
    if (!running) return;
    const t = setInterval(() => setSeconds((s) => Math.max(0, s - 1)), 1000);
    return () => clearInterval(t);
  }, [running]);

  const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
  const ss = String(seconds % 60).padStart(2, "0");

  return (
    <div className="flex items-center gap-2 rounded-lg border border-slate-300 p-2 dark:border-slate-700" role="timer" aria-label="Mock interview timer">
      <span className={`px-2 font-mono text-lg font-semibold tabular-nums ${seconds === 0 ? "text-red-600" : "text-slate-900 dark:text-white"}`}>
        {mm}:{ss}
      </span>
      <button onClick={() => setRunning(!running)} className="rounded-md bg-sky-600 px-3 py-1 text-sm font-medium text-white hover:bg-sky-700">
        {running ? "Pause" : "Start"}
      </button>
      <button onClick={() => { setRunning(false); setSeconds(45 * 60); }} className="rounded-md border border-slate-300 px-3 py-1 text-sm dark:border-slate-700">
        Reset
      </button>
    </div>
  );
}

export function MockIndex() {
  const [mocks, setMocks] = useState<Mock[]>([]);
  useEffect(() => { loadContent<Mock[]>("mocks").then(setMocks); }, []);
  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link href="/interview" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← Interview prep</Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">Mock Interviews</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">
        45-minute walkthroughs with curveballs and grading rubrics. Set a timer, speak out loud, then compare against the rubric.
      </p>
      <div className="mt-8 grid gap-3 sm:grid-cols-2">
        {mocks.map((m) => (
          <Link key={m.slug} href={`/interview/mocks/${m.slug}`}
            className="group rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-sky-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700">
            <p className="font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">{m.title.replace(/^Mock \d+[a-z]?: /, "")}</p>
            <p className="mt-1 text-xs text-slate-400">{m.slug.replace(/-/g, " ")}</p>
          </Link>
        ))}
      </div>
    </div>
  );
}

export function MockReader({ slug }: { slug: string }) {
  const [mocks, setMocks] = useState<Mock[]>([]);
  const [dark, setDark] = useState(false);
  useEffect(() => {
    loadContent<Mock[]>("mocks").then(setMocks);
    setDark(document.documentElement.classList.contains("dark"));
  }, []);
  const mock = mocks.find((m) => m.slug === slug);
  if (!mocks.length) return <p className="p-8 text-slate-500">Loading mock…</p>;
  if (!mock)
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Mock not found</h1>
        <Link href="/interview/mocks" className="mt-4 inline-block text-sky-600 hover:underline">← All mocks</Link>
      </div>
    );
  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link href="/interview/mocks" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← All mocks</Link>
        <MockTimer />
      </div>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">{mock.title}</h1>
      <div className="mt-6">
        <MarkdownDoc body={mock.body} toc={mock.toc} dark={dark} />
      </div>
    </div>
  );
}

// ---------------- flashcards ----------------
function Card({ front, back }: { front: string; back: string }) {
  const [flipped, setFlipped] = useState(false);
  return (
    <button
      onClick={() => setFlipped(!flipped)}
      onKeyDown={(e) => { if (e.key === " " || e.key === "Enter") { e.preventDefault(); setFlipped(!flipped); } }}
      aria-label={flipped ? "Answer — press to flip back to the question" : "Question — press to flip to the answer"}
      className={`min-h-40 w-full rounded-2xl border-2 p-6 text-left shadow-sm transition-transform focus:outline-none focus:ring-2 focus:ring-sky-500 ${
        flipped
          ? "border-emerald-300 bg-emerald-50 dark:border-emerald-800 dark:bg-emerald-950/40"
          : "border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-900"
      }`}
      style={{ transform: flipped ? "rotateX(0deg)" : undefined }}
    >
      {flipped ? (
        <p className="text-sm leading-relaxed text-slate-800 dark:text-slate-200">{back}</p>
      ) : (
        <p className="font-semibold text-slate-900 dark:text-white">{front}</p>
      )}
      <p className="mt-4 text-[11px] uppercase tracking-wide text-slate-400">
        {flipped ? "Answer — tap to flip back" : "Question — tap to reveal"}
      </p>
    </button>
  );
}

export function DeckIndex() {
  const [decks, setDecks] = useState<Deck[]>([]);
  const [active, setActive] = useState<string | null>(null);
  const [idx, setIdx] = useState(0);

  useEffect(() => { loadContent<Deck[]>("decks").then(setDecks); }, []);

  const deck = decks.find((d) => d.slug === active);

  if (deck) {
    const card = deck.cards[idx];
    return (
      <div className="mx-auto max-w-2xl px-4 py-10 sm:px-6">
        <button onClick={() => { setActive(null); setIdx(0); }} className="text-sm text-sky-600 hover:underline dark:text-sky-400">
          ← All decks
        </button>
        <div className="mt-4 flex items-baseline justify-between">
          <h1 className="text-2xl font-bold tracking-tight">{deck.title.replace(/^Flashcards — /, "")}</h1>
          <p className="text-sm text-slate-400">{idx + 1} / {deck.cards.length}</p>
        </div>
        <div className="mt-2 h-1.5 w-full overflow-hidden rounded-full bg-slate-200 dark:bg-slate-800">
          <div className="h-full rounded-full bg-sky-500 transition-all" style={{ width: `${((idx + 1) / deck.cards.length) * 100}%` }} />
        </div>
        <div className="mt-6">{card && <Card front={card.front} back={card.back} />}</div>
        <div className="mt-6 flex items-center justify-between">
          <button
            onClick={() => setIdx((i) => Math.max(0, i - 1))}
            disabled={idx === 0}
            className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium disabled:opacity-40 dark:border-slate-700"
          >
            ← Previous
          </button>
          <button
            onClick={() => setIdx((i) => Math.min(deck.cards.length - 1, i + 1))}
            disabled={idx === deck.cards.length - 1}
            className="rounded-lg bg-sky-600 px-4 py-2 text-sm font-medium text-white hover:bg-sky-700 disabled:opacity-40"
          >
            Next →
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link href="/interview" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← Interview prep</Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">Flashcards</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">
        {decks.reduce((n, d) => n + d.cardCount, 0)} cards across {decks.length} decks. Flip with a tap or the space bar.
      </p>
      <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {decks.map((d) => (
          <button key={d.slug} onClick={() => { setActive(d.slug); setIdx(0); }}
            className="rounded-xl border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:border-sky-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700">
            <p className="font-semibold text-slate-900 dark:text-white">{d.title.replace(/^Flashcards — /, "")}</p>
            <p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{d.cardCount} cards</p>
          </button>
        ))}
      </div>
    </div>
  );
}
