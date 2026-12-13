"use client";

import { useEffect, useMemo, useRef, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import { loadContent } from "@/lib/content";

type Entry = { type: string; title: string; path: string; extra?: string };

const TYPE_LABELS: Record<string, string> = {
  chapter: "Chapter", lab: "Lab", "case-study": "Case Study", question: "Question",
  deck: "Flashcards", coding: "Coding", mock: "Mock", cheatsheet: "Cheatsheet",
  "field-note": "Field Note", "one-pager": "One-Pager", glossary: "Glossary",
};

const TYPE_HREF: Record<string, (p: string) => string> = {
  chapter: (p) => `/learn/${p}`,
  lab: (p) => `/${p}`,
  "case-study": (p) => `/${p}`,
  question: (p) => `/interview/banks`,
  deck: (p) => `/interview/flashcards`,
  coding: (p) => `/interview/coding`,
  mock: (p) => `/interview/mocks`,
  cheatsheet: (p) => `/cheatsheets/${p.split("/").pop()}`,
  "field-note": (p) => `/field-notes/${p.split("/").pop()}`,
  "one-pager": (p) => `/interview/one-pagers/${p.split("/").pop()}`,
  glossary: () => `/glossary`,
};

const TYPE_COLOR: Record<string, string> = {
  chapter: "bg-sky-100 text-sky-700 dark:bg-sky-950 dark:text-sky-300",
  lab: "bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300",
  "case-study": "bg-violet-100 text-violet-700 dark:bg-violet-950 dark:text-violet-300",
  question: "bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-300",
};

export function SearchOverlay() {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState("");
  const [entries, setEntries] = useState<Entry[]>([]);
  const [active, setActive] = useState(0);
  const inputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  useEffect(() => {
    loadContent<Entry[]>("search").then(setEntries).catch(() => {});
  }, []);

  const toggle = useCallback((e: KeyboardEvent) => {
    if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !open)) {
      const target = e.target as HTMLElement;
      if (target.tagName === "INPUT" || target.tagName === "TEXTAREA") return;
      e.preventDefault();
      setOpen((o) => !o);
    }
    if (e.key === "Escape") setOpen(false);
  }, [open]);
  useEffect(() => {
    window.addEventListener("keydown", toggle);
    return () => window.removeEventListener("keydown", toggle);
  }, [toggle]);

  useEffect(() => {
    if (open) setTimeout(() => inputRef.current?.focus(), 30);
    else { setQ(""); setActive(0); }
  }, [open]);

  const results = useMemo(() => {
    if (!q.trim()) return entries.slice(0, 8);
    const needle = q.toLowerCase();
    return entries
      .filter((e) => `${e.title} ${e.extra ?? ""} ${e.type}`.toLowerCase().includes(needle))
      .slice(0, 10);
  }, [q, entries]);

  const go = (e: Entry) => {
    const href = TYPE_HREF[e.type]?.(e.path) ?? "/";
    setOpen(false);
    router.push(href);
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-[90] flex items-start justify-center bg-slate-950/40 p-4 pt-[12vh] backdrop-blur-sm"
      onClick={() => setOpen(false)} role="dialog" aria-modal="true" aria-label="Search the course">
      <div className="w-full max-w-xl overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-2xl dark:border-slate-700 dark:bg-slate-900"
        onClick={(e) => e.stopPropagation()}>
        <input
          ref={inputRef}
          value={q}
          onChange={(e) => { setQ(e.target.value); setActive(0); }}
          onKeyDown={(e) => {
            if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(results.length - 1, a + 1)); }
            if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(0, a - 1)); }
            if (e.key === "Enter" && results[active]) go(results[active]);
          }}
          placeholder="Search chapters, labs, questions, glossary…"
          aria-label="Search the course"
          role="combobox" aria-expanded="true" aria-controls="search-results"
          aria-activedescendant={results[active] ? `sr-${active}` : undefined}
          className="w-full border-b border-slate-200 bg-transparent px-5 py-4 text-base outline-none dark:border-slate-700"
        />
        <ul id="search-results" role="listbox" className="max-h-[50vh] overflow-y-auto p-2">
          {results.map((r, i) => (
            <li key={`${r.type}-${r.path}-${i}`} id={`sr-${i}`} role="option" aria-selected={i === active}>
              <button
                onClick={() => go(r)}
                onMouseEnter={() => setActive(i)}
                className={`flex w-full items-center justify-between gap-3 rounded-lg px-3 py-2.5 text-left text-sm ${
                  i === active ? "bg-sky-50 dark:bg-sky-950/60" : ""
                }`}
              >
                <span className="truncate">{r.title}</span>
                <span className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase ${TYPE_COLOR[r.type] ?? "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"}`}>
                  {TYPE_LABELS[r.type] ?? r.type}
                </span>
              </button>
            </li>
          ))}
          {!results.length && (
            <li className="px-3 py-6 text-center text-sm text-slate-400">No matches. Try a broader term.</li>
          )}
        </ul>
        <p className="border-t border-slate-200 px-4 py-2.5 text-[11px] text-slate-400 dark:border-slate-700">
          ↑↓ navigate · ↵ open · esc close — searches {entries.length} course items, client-side
        </p>
      </div>
    </div>
  );
}
