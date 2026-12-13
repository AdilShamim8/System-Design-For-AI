import type { Metadata } from "next";
import { RoadmapView } from "@/components/RoadmapView";

export const metadata: Metadata = {
  title: "Roadmap",
  description: "The AI systems engineering roadmap — six stages, real content links, role-based paths, completion tracking.",
};

export default function RoadmapPage() {
  return <RoadmapView />;
}
