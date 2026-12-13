"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { loadContent } from "@/lib/content";
import { MarkdownDoc } from "@/components/MarkdownDoc";
import type { LabDoc, SimpleDoc } from "@/components/DocViews";

// ---------------- labs ----------------
export function LabReader({ group, id }: { group: string; id: string }) {
  const [labs, setLabs] = useState<LabDoc[]>([]);
  const [tab, setTab] = useState<"readme" | "data" | "solution">("readme");
  const [dark, setDark] = useState(false);

  useEffect(() => {
    loadContent<LabDoc[]>("labs").then(setLabs);
    setDark(document.documentElement.classList.contains("dark"));
  }, []);

  const slug = `${group}/${id}`;
  const lab = labs.find((l) => l.slug === slug);

  if (!labs.length) return <p className="p-8 text-slate-500">Loading lab…</p>;
  if (!lab)
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Lab not found</h1>
        <Link href="/labs" className="mt-4 inline-block text-sky-600 hover:underline">← All labs</Link>
      </div>
    );

  const tabs = [
    { key: "readme" as const, label: "The Lab" },
    ...(lab.hasData ? [{ key: "data" as const, label: "Data" }] : []),
    ...(lab.hasSolution ? [{ key: "solution" as const, label: "Solution" }] : []),
  ];
  const body = tab === "readme" ? lab.body : tab === "data" ? (lab.data ?? "") : (lab.solution ?? "");
  const toc = tab === "readme" ? lab.toc : [];

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link href="/labs" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← All labs</Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">{lab.title}</h1>
      <div className="mt-4 flex flex-wrap gap-2 text-sm">
        {lab["Est. time"] && <span className="rounded-full bg-slate-100 px-3 py-1 dark:bg-slate-800">{lab["Est. time"]}</span>}
        {lab.Hardware && <span className="rounded-full bg-slate-100 px-3 py-1 dark:bg-slate-800">{lab.Hardware}</span>}
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <div role="tablist" aria-label="Lab sections" className="flex rounded-lg border border-slate-300 dark:border-slate-700">
          {tabs.map((t) => (
            <button key={t.key} role="tab" aria-selected={tab === t.key}
              onClick={() => setTab(t.key)}
              className={`px-3 py-1.5 text-sm font-medium ${tab === t.key ? "rounded-lg bg-sky-600 text-white" : "text-slate-600 hover:text-sky-600 dark:text-slate-300"}`}>
              {t.label}
            </button>
          ))}
        </div>
        <a href={lab.github} target="_blank" rel="noopener noreferrer" className="text-sm text-slate-500 underline decoration-dotted hover:text-sky-600 dark:text-slate-400">
          Edit on GitHub
        </a>
      </div>
      <div className="mt-8">
        <MarkdownDoc body={body} toc={toc} dark={dark} />
      </div>
    </div>
  );
}

// ---------------- case studies ----------------
export function CaseStudyReader({ slug }: { slug: string }) {
  const [docs, setDocs] = useState<SimpleDoc[]>([]);
  const [dark, setDark] = useState(false);

  useEffect(() => {
    loadContent<SimpleDoc[]>("case-studies").then(setDocs);
    setDark(document.documentElement.classList.contains("dark"));
  }, []);

  const doc = docs.find((d) => d.slug === slug || d.slug === `case-studies/${slug}`);
  if (!docs.length) return <p className="p-8 text-slate-500">Loading case study…</p>;
  if (!doc)
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center">
        <h1 className="text-2xl font-bold">Case study not found</h1>
        <Link href="/case-studies" className="mt-4 inline-block text-sky-600 hover:underline">← All case studies</Link>
      </div>
    );

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <Link href="/case-studies" className="text-sm text-sky-600 hover:underline dark:text-sky-400">← All case studies</Link>
      <h1 className="mt-4 text-3xl font-bold tracking-tight">{doc.title.replace(/^Case Study: /, "")}</h1>
      <div className="mt-4 flex flex-wrap items-center gap-3 text-sm">
        <span className="rounded-full bg-violet-100 px-3 py-1 text-violet-700 dark:bg-violet-950 dark:text-violet-300">Reference architecture</span>
        <a href={doc.github} target="_blank" rel="noopener noreferrer" className="text-slate-500 underline decoration-dotted hover:text-sky-600 dark:text-slate-400">
          Edit on GitHub
        </a>
      </div>
      <p className="mt-6 rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-200">
        Original educational reference design — not a claim about any real company&apos;s infrastructure. Numbers tagged
        [measured]/[observed]/[heuristic]/[illustrative] per the course&apos;s evidence rules.
      </p>
      <div className="mt-6">
        <MarkdownDoc body={doc.body} toc={doc.toc} dark={dark} />
      </div>
    </div>
  );
}

// ---------------- cheatsheets / field notes / datasets ----------------
function CardGrid({
  collection, heading, blurb, hrefPrefix, backLabel, extract,
}: {
  collection: string; heading: string; blurb: string; hrefPrefix: string;
  backLabel: string; extract: (d: SimpleDoc) => string;
}) {
  const [docs, setDocs] = useState<SimpleDoc[]>([]);
  const [q, setQ] = useState("");
  useEffect(() => { loadContent<SimpleDoc[]>(collection).then(setDocs); }, [collection]);

  const filtered = docs.filter((d) => `${d.title} ${d.slug}`.toLowerCase().includes(q.toLowerCase()));

  return (
    <div className="mx-auto max-w-5xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">{heading}</h1>
      <p className="mt-2 max-w-2xl text-slate-500 dark:text-slate-400">{blurb}</p>
      <input
        value={q} onChange={(e) => setQ(e.target.value)} placeholder="Filter…"
        aria-label={`Filter ${heading}`}
        className="mt-6 w-full max-w-md rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20 dark:border-slate-700 dark:bg-slate-900"
      />
      <div className="mt-8 grid gap-3 sm:grid-cols-2">
        {filtered.map((d) => (
          <Link key={d.slug} href={`${hrefPrefix}/${d.slug}`}
            className="group rounded-xl border border-slate-200 bg-white p-4 shadow-sm transition hover:border-sky-300 dark:border-slate-800 dark:bg-slate-900 dark:hover:border-sky-700">
            <p className="font-semibold text-slate-900 group-hover:text-sky-700 dark:text-white dark:group-hover:text-sky-300">{d.title}</p>
            <p className="mt-1 line-clamp-2 text-sm text-slate-500 dark:text-slate-400">{extract(d)}</p>
          </Link>
        ))}
      </div>
      {!filtered.length && <p className="mt-8 text-slate-500">Nothing matches.</p>}
    </div>
  );
}

export function CheatsheetIndex() {
  return (
    <CardGrid
      collection="cheatsheets"
      heading="Cheatsheets"
      blurb="One-page reference cards — the numbers and the one-liners you want at your fingertips during an interview or an incident."
      hrefPrefix="/cheatsheets"
      backLabel="Back to cheatsheets"
      extract={(d) => d.body.replace(/[#>*`|]/g, " ").slice(0, 140)}
    />
  );
}

export function FieldNotesIndex() {
  return (
    <CardGrid
      collection="field-notes"
      heading="Field Notes"
      blurb="Twelve documented real-world AI failures and the lesson each one teaches. Every incident cites its primary source."
      hrefPrefix="/field-notes"
      backLabel="Back to field notes"
      extract={(d) => d.body.replace(/[#>*`|]/g, " ").slice(0, 140)}
    />
  );
}

export function DatasetsIndex() {
  return (
    <CardGrid
      collection="datasets"
      heading="Dataset Cards"
      blurb="Source, license, shape, and the known quirks for every dataset the labs use."
      hrefPrefix="/datasets"
      backLabel="Back to datasets"
      extract={(d) => d.body.replace(/[#>*`|]/g, " ").slice(0, 140)}
    />
  );
}

// ---------------- glossary ----------------
export function GlossaryView() {
  const [terms, setTerms] = useState<{ term: string; definition: string }[]>([]);
  const [q, setQ] = useState("");
  useEffect(() => { loadContent<{ term: string; definition: string }[]>("glossary").then(setTerms); }, []);

  const filtered = terms.filter(
    (t) => `${t.term} ${t.definition}`.toLowerCase().includes(q.toLowerCase())
  );

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">Glossary</h1>
      <p className="mt-2 text-slate-500 dark:text-slate-400">Plain-English definitions. One term, one analogy.</p>
      <input
        value={q} onChange={(e) => setQ(e.target.value)} placeholder="Search terms…"
        aria-label="Search glossary"
        className="mt-6 w-full rounded-lg border border-slate-300 bg-white px-4 py-2.5 text-sm shadow-sm focus:border-sky-500 focus:outline-none focus:ring-2 focus:ring-sky-500/20 dark:border-slate-700 dark:bg-slate-900"
      />
      <dl className="mt-8 divide-y divide-slate-200 dark:divide-slate-800">
        {filtered.map((t) => (
          <div key={t.term} className="grid gap-1 py-4 sm:grid-cols-[180px_1fr] sm:gap-6">
            <dt className="font-semibold text-slate-900 dark:text-white">{t.term}</dt>
            <dd className="text-sm leading-relaxed text-slate-600 dark:text-slate-300">{t.definition}</dd>
          </div>
        ))}
      </dl>
      {!filtered.length && <p className="mt-8 text-slate-500">No terms match.</p>}
    </div>
  );
}
