"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { loadContent } from "@/lib/content";
import { MarkdownDoc } from "@/components/MarkdownDoc";
export { LabReader, CaseStudyReader } from "@/components/ReferenceViews";

export type SimpleDoc = {
  slug: string; title: string; github: string;
  body: string; toc: { level: number; title: string; slug: string }[];
};

export type LabDoc = SimpleDoc & {
  id: string; group: string; hasSolution: boolean; hasData: boolean;
  Prerequisites?: string; Dataset?: string; "You will build"?: string;
  "Est. time"?: string; Hardware?: string;
  solution?: string; data?: string;
};

/**
 * DocIndex — a filterable card list over any content collection.
 * Server pages pass a VARIANT (not functions — functions can't cross the
 * server->client boundary). Variants define how cards render per collection.
 */
export function DocIndex({
  collection,
  heading,
  blurb,
  variant,
}: {
  collection: string;
  heading: string;
  blurb: string;
  variant: "generic" | "labs" | "case-studies" | "coding" | "one-pagers";
}) {
  const [docs, setDocs] = useState<Record<string, unknown>[]>([]);
  const [q, setQ] = useState("");

  useEffect(() => {
    loadContent<Record<string, unknown>[]>(collection).then(setDocs);
  }, [collection]);

  const filtered = docs.filter((d) => {
    const hay = `${d.title ?? ""} ${d.slug ?? ""} ${d.id ?? ""} ${JSON.stringify(d).slice(0, 600)}`.toLowerCase();
    return hay.includes(q.toLowerCase());
  });

  const hrefFor = (d: Record<string, unknown>): string => {
    switch (variant) {
      case "labs":
        return `/labs/${d.group}/${d.id}`;
      case "case-studies":
        return `/case-studies/${d.slug}`;
      case "coding":
        return `/interview/coding/${d.slug}`;
      case "one-pagers":
        return `/interview/one-pagers/${d.slug}`;
      default:
        return `/${collection}/${d.slug}`;
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <header className="mb-8">
        <h1 className="text-3xl font-bold tracking-tight">{heading}</h1>
        <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">{blurb}</p>
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Filter…"
          aria-label={`Filter ${heading}`}
          className="mt-6 w-full max-w-md rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20 dark:border-slate-700 dark:bg-slate-900"
        />
      </header>
      <div className="grid gap-3 sm:grid-cols-2">
        {filtered.map((d) => (
          <Link
            key={String(d.slug)}
            href={hrefFor(d)}
            className="group rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-sky-300 hover:shadow dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700"
          >
            {variant === "labs" && (
              <>
                <p className="text-xs font-medium text-sky-600 dark:text-sky-400">{String(d.id)}</p>
                <p className="mt-0.5 font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">
                  {String(d["You will build"] ?? "Lab").slice(0, 90)}
                </p>
                <p className="mt-1.5 text-sm text-slate-500 dark:text-slate-400">
                  {String(d.Dataset ?? "").slice(0, 60)} · {String(d["Est. time"] ?? "2-3h")}
                </p>
              </>
            )}
            {variant === "case-studies" && (
              <>
                <p className="font-semibold text-slate-900 group-hover:text-violet-700 dark:text-white dark:group-hover:text-violet-300">
                  {String(d.title).replace(/^Case Study: /, "")}
                </p>
                <p className="mt-1 line-clamp-2 text-sm text-slate-500 dark:text-slate-400">{String(d.subtitle ?? "")}</p>
              </>
            )}
            {(variant === "generic" || variant === "coding" || variant === "one-pagers") && (
              <>
                <p className="font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">
                  {String(d.title ?? d.slug)}
                </p>
                <p className="mt-1 line-clamp-2 text-sm text-slate-500 dark:text-slate-400">
                  {String(d.body ?? "").replace(/[#>*`|-]/g, " ").slice(0, 140)}…
                </p>
              </>
            )}
          </Link>
        ))}
      </div>
      {!filtered.length && (
        <p className="rounded-xl border border-dashed border-slate-300 p-8 text-center text-slate-500 dark:border-slate-700">
          Nothing matches your filter.
        </p>
      )}
    </div>
  );
}


/**
 * DocReader — one markdown doc with optional extra tabs (e.g. lab SOLUTION/DATA).
 * Back-link, edit link, provenance-safe rendering.
 */
export function DocReader({
  collection,
  slug,
  tabs,
  title,
  blurb,
}: {
  collection: string;
  slug: string;
  tabs?: { key: string; label: string; field: string }[];
  title: string;
  blurb?: string;
}) {
  const [doc, setDoc] = useState<Record<string, unknown> | null>(null);
  const [tab, setTab] = useState(tabs?.[0]?.key ?? "");
  const [dark, setDark] = useState(false);

  useEffect(() => {
    loadContent<Record<string, unknown>[]>(collection).then((docs) => {
      const found = docs.find((d) => d.slug === slug);
      setDoc(found ?? null);
      if (found && tabs) {
        const first = tabs.find((t) => found[t.field]);
        setTab(first?.key ?? tabs[0].key);
      }
    });
    setDark(document.documentElement.classList.contains("dark"));
  }, [collection, slug]); // eslint-disable-line react-hooks/exhaustive-deps

  if (!doc)
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Not found</h1>
        <p className="mt-2 text-slate-500">
          No document <code>{slug}</code> in {collection}.
        </p>
      </div>
    );

  const activeField = tabs?.find((t) => t.key === tab)?.field ?? "body";

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link href=".." className="text-sm text-sky-600 hover:underline dark:text-sky-400">
        &larr; {blurb ?? "Back to index"}
      </Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">{String(doc.title ?? title)}</h1>

      <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
        {tabs && tabs.length > 0 && (
          <div role="tablist" aria-label="Document sections" className="flex rounded-lg border border-slate-300 dark:border-slate-700">
            {tabs.filter((t) => doc[t.field]).map((t) => (
              <button
                key={t.key}
                role="tab"
                aria-selected={tab === t.key}
                onClick={() => setTab(t.key)}
                className={`px-3 py-1.5 text-sm font-medium ${tab === t.key ? "rounded-lg bg-sky-600 text-white" : "text-slate-600 hover:text-sky-600 dark:text-slate-300"}`}
              >
                {t.label}
              </button>
            ))}
          </div>
        )}
        <a href={String(doc.github)} target="_blank" rel="noopener noreferrer" className="text-slate-500 underline decoration-dotted hover:text-sky-600 dark:text-slate-400">
          Edit on GitHub
        </a>
      </div>

      <div className="mt-8">
        <MarkdownDoc
          body={String(doc[activeField] ?? "")}
          toc={(doc.toc as { level: number; title: string; slug: string }[]) ?? []}
          dark={dark}
        />
      </div>
    </div>
  );
}
