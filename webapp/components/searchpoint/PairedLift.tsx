import type { ReactNode } from "react";
import type { MeasuredLift, PairedReading } from "@/lib/api/types";
import { readPaired } from "@/lib/derivations";
import { Term } from "@/components/ui";

export function PairedLift({
  reading,
  unread = "term",
  children,
}: {
  reading: PairedReading;
  unread?: "term" | "label" | "sentence";
  children: (lift: MeasuredLift, cells: number) => ReactNode;
}) {
  const pair = readPaired(reading);
  if (pair.read) return <>{children(pair.lift, pair.cells)}</>;
  if (unread === "sentence") return <>{pair.sentence}</>;
  if (unread === "label") return <>{pair.label}</>;
  return <Term content={pair.sentence}>{pair.label}</Term>;
}
