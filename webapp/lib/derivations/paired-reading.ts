import { READING_STATE_INFO, type MeasuredLift, type PairedReading } from "@/lib/api/types";

type PairRead =
  | { read: true; lift: MeasuredLift; cells: number }
  | { read: false; label: string; sentence: string };

export function readPaired(reading: PairedReading): PairRead {
  if (reading.state === "read") {
    return { read: true, lift: reading.headline, cells: reading.coverage.scored };
  }
  const { label, sentence } = READING_STATE_INFO[reading.state];
  return { read: false, label, sentence };
}

export function liftOf(reading: PairedReading | null): MeasuredLift | null {
  if (reading === null) return null;
  const pair = readPaired(reading);
  return pair.read ? pair.lift : null;
}

export type PairFacet = "rates" | "lift";

export function pairText(lift: MeasuredLift, facet: PairFacet): string {
  if (facet === "lift") return lift.estimate.point;
  return `${lift.rate_a_text} → ${lift.rate_b_text}`;
}
