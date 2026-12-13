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
      variant="case-studies"
    />
  );
}
