import type { Metadata } from "next";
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
