import type { Metadata } from "next";
import { PlaygroundView } from "@/components/PlaygroundViews";

export const metadata: Metadata = {
  title: "Playground",
  description: "Interactive engineering visualizers — RAG retrieval, token costs, inference batching. Illustrative models, clearly labeled.",
};

export default function PlaygroundPage() {
  return <PlaygroundView />;
}
