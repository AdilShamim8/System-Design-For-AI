"use client";

import { useEffect, useState } from "react";
import { loadContent, GITHUB_REPO } from "@/lib/content";
import { MarkdownDoc } from "@/components/MarkdownDoc";

type Doc = { slug: string; title: string; body: string; github?: string };

export default function ReadingLibraryPage() {
  const [doc, setDoc] = useState<Doc | null>(null);
  useEffect(() => {
    loadContent<Doc[]>("reading-library").then((docs) => {
      setDoc(docs.find((d) => d.slug === "READING_LIBRARY") ?? docs[0] ?? null);
    });
  }, []);
  return (
    <div className="mx-auto max-w-3xl px-4 py-10 sm:px-6">
      <h1 className="text-3xl font-bold tracking-tight">Reading Library</h1>
      <p className="mt-2 text-sm text-slate-500 dark:text-slate-400">
        The five professional books (optional), the free primary papers behind them, and the docs worth bookmarking.
      </p>
      <a href={`${GITHUB_REPO}/blob/main/docs/learn/READING_LIBRARY.md`}
         className="mt-2 inline-block text-xs text-sky-600 hover:underline dark:text-sky-400">
        View on GitHub ↗
      </a>
      {doc && (
        <div className="mt-6">
          <MarkdownDoc body={doc.body} />
        </div>
      )}
    </div>
  );
}
