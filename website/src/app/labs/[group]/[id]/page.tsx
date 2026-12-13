import type { Metadata } from "next";
import { LabReader } from "@/components/DocViews";

export const metadata: Metadata = { title: "Lab" };

export default async function LabPage({
  params,
}: {
  params: Promise<{ group: string; id: string }>;
}) {
  const { group, id } = await params;
  return <LabReader group={group} id={id} />;
}
