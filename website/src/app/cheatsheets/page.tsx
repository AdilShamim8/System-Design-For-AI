import type { Metadata } from "next";
import { CheatsheetIndex } from "@/components/ReferenceViews";

export const metadata: Metadata = {
  title: "Cheatsheets",
  description: "15 one-page reference cards — latency numbers, cost economics, quantization, drift, the six words that unlock everything.",
};

export default function CheatsheetsPage() {
  return <CheatsheetIndex />;
}
