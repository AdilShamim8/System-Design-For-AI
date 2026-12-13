import type { Metadata } from "next";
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
