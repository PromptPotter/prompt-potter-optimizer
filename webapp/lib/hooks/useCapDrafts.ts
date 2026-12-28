import { useState } from "react";
import { CAP_AXIS_INFO, type Budget, type CapAxis, type CapReading } from "@/lib/api/types";
import { parseCapIn } from "@/lib/run-limits";

export const armedText = ({ armed, axis }: CapReading) =>
  armed != null ? String(armed / CAP_AXIS_INFO[axis].scale) : "";

export type CapDrafts = ReturnType<typeof useCapDrafts>;

// The dock's cap boxes as typed: what Set caps, Resume and +1 each send.
export function useCapDrafts(address: string | null, caps: CapReading[]) {
  const [typed, setTyped] = useState<Partial<Record<CapAxis, string>>>({});
  // Never remounted on a unit switch: kept, a press writes the prior cycle's caps on the new.
  const key = `${address}|${caps.map((cap) => cap.armed).join("|")}`;
  const [prevKey, setPrevKey] = useState(key);
  if (key !== prevKey) {
    setPrevKey(key);
    setTyped({});
  }

  const text = (cap: CapReading) => typed[cap.axis] ?? armedText(cap);
  // Only a CHANGED axis is named: an unnamed one stays as it stands; a lift is named `unbounded`.
  const budget: Budget = {};
  const refused: CapAxis[] = [];
  for (const cap of caps) {
    const parsed = parseCapIn(text(cap), CAP_AXIS_INFO[cap.axis]);
    if ("refused" in parsed) refused.push(cap.axis);
    else if ("value" in parsed && parsed.value !== cap.armed) budget[cap.axis] = parsed.value;
  }
  return { key, text, setTyped, budget, refused };
}
