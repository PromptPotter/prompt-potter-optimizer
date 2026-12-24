import { useMemo } from "react";
import { stepsRead } from "@/lib/api/reads";
import { shownData, useRead } from "@/lib/hooks/useRead";
import type { Column } from "./columns";

export interface Moments {
  // The step a column was last heard of at, in the viewed cycle's own ledger; null past the window read.
  offsetOf: (c: Column) => number | null;
  // The column the run had come to at *at*, -1 where none of the window is so early.
  columnOf: (at: number) => number;
  clockOf: (c: Column) => string | null;
}

// The most steps one read serves, and fewer while the run writes them and the read is asked anew: a longer run's
// oldest columns answer no moment here, and the log pages on.
const WINDOW = 1000;
const LIVE_WINDOW = 300;

const clock = new Intl.DateTimeFormat(undefined, { hour: "2-digit", minute: "2-digit" });

export function useMoments(address: string, columns: readonly Column[], live: boolean): Moments {
  const steps = shownData(useRead(stepsRead(address, live ? LIVE_WINDOW : WINDOW, null)))?.steps;
  return useMemo(() => {
    const last = new Map<string, number>();
    const born = new Map<string, string>();
    for (const { facts, parent } of steps ?? []) {
      if (facts.candidate === null || parent !== address) continue;
      last.set(facts.candidate, facts.offset);
      if (!born.has(facts.candidate)) born.set(facts.candidate, facts.ts);
    }
    const offsets = columns.map((c) => last.get(c.address) ?? null);
    return {
      offsetOf: (c) => last.get(c.address) ?? null,
      columnOf: (at) => offsets.reduce<number>((best, o, i) => (o !== null && o <= at ? i : best), -1),
      clockOf: (c) => {
        const ts = born.get(c.address);
        return ts === undefined ? null : clock.format(new Date(ts));
      },
    };
  }, [steps, columns, address]);
}
