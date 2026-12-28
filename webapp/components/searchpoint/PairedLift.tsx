import type { ReactNode } from "react";
import type { MeasuredLift, PairedReading } from "@/lib/api/types";
import { readPaired } from "@/lib/derivations";
import { Term } from "@/components/ui";

export function PairedLift({
  reading,
  children,
}: {
  reading: PairedReading;
  children: (lift: MeasuredLift, cells: number) => ReactNode;
}) {
  const pair = readPaired(reading);
  if (pair.read) return <>{children(pair.lift, pair.cells)}</>;
  return <Term content={pair.sentence}>{pair.label}</Term>;
}
