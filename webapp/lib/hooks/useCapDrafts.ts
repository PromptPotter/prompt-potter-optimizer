import { useState } from "react";
import { type Budget, type CapAxis, type CapReading } from "@/lib/api/types";
import { capSetting, settingRefusal, settingText, settingValue } from "@/lib/setting";

export const armedText = ({ armed, axis }: CapReading) => settingText(capSetting(axis), armed);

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
  // Only a CHANGED axis is named: an unnamed one stays as it stands; a lift is named `unbounded`. By its text, since
  // seconds shown in minutes do not multiply back.
  const budget: Budget = {};
  const refused: CapAxis[] = [];
  for (const cap of caps) {
    if (text(cap) === armedText(cap)) continue;
    const row = capSetting(cap.axis);
    const value = settingValue(row, text(cap));
    if (settingRefusal(row)(text(cap)) !== null) refused.push(cap.axis);
    else if (typeof value === "number") budget[cap.axis] = value;
  }
  return { key, text, setTyped, budget, refused };
}
