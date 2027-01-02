// Where a person's boxes stand on a campaign's page, the same on every campaign, and every move of one. A chart is two
// things: its box, here, and its settings, in the address (`workspace.tsx::setCharts`). The account keeps both.

import { useEffect, useEffectEvent, useMemo } from "react";
import { chartOf, chartText, FIRST_CHARTS, sampleSet, type Chart } from "@/lib/address";
import { commands } from "@/lib/api/commands";
import { ACCOUNT, read } from "@/lib/api/reads";
import type { Arrangement } from "@/lib/api/types";
import { boxId, closed, FIRST_TREE, takenOut, withCharts, type BoxTree, type Thing } from "@/lib/boxes";
import { KEEP_BOXES_MS } from "@/lib/cadence";
import { useAccountFiles } from "@/lib/hooks/useAccountFiles";
import { useCommand, type CommandFailure } from "@/lib/hooks/useCommand";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { createModuleStore } from "./module-store";
import { chartsNow, keptArrangement, setCharts, useCharts } from "./workspace";

const store = createModuleStore<{
  // As last moved on this page; null until then, when the account's stand.
  tree: BoxTree | null;
  // What the account is not told yet.
  unsaved: { arrangement: Arrangement | null } | null;
}>({ tree: null, unsaved: null });

const standing = (own: BoxTree | null, kept: Arrangement | null, charts: readonly Chart[]): BoxTree =>
  withCharts(own ?? kept?.tree ?? FIRST_TREE, charts.map((c) => c.id));
const now = (): BoxTree => standing(store.get().tree, keptArrangement(), chartsNow());

export function useBoxes(): BoxTree {
  const own = store.useStore((s) => s.tree);
  const kept = shownData(useRead(read("user-settings")))?.arrangement ?? null;
  const charts = useCharts();
  return useMemo(() => standing(own, kept, charts), [own, kept, charts]);
}

// A chart's questions and its formula are one campaign's, so the account keeps neither.
const keptCharts = (charts: readonly Chart[]): string[] => charts.map((c) => chartText({ ...c, lens: null, samples: null }));

// The boxes as they now stand, whatever moved them.
export function arrange(moved: BoxTree): void {
  const charts = chartsNow();
  const tree = standing(moved, null, charts);
  store.set({ tree, unsaved: { arrangement: { tree, charts: keptCharts(charts) } } });
}

// A move of the charts keeps the boxes where they stood before it.
function chartsTo(charts: readonly Chart[]): void {
  const was = now();
  setCharts(charts);
  arrange(was);
}

export function setChart(id: number, patch: Partial<Chart>): void {
  const was = chartsNow();
  const next = was.map((c) => (c.id === id ? { ...c, ...patch } : c));
  const same = keptCharts(next).join() === keptCharts(was).join();
  (same ? setCharts : chartsTo)(next);
}

// One more chart, as *like* stands where it copies one.
export function addChart(like?: Chart): void {
  const charts = chartsNow();
  const id = Math.max(0, ...charts.map((c) => c.id)) + 1;
  chartsTo([...charts, { ...(like ?? chartOf(id)), id }]);
}

// *samples* as the questions of the first chart that draws the score, or of one opened for them.
export function chartSamples(samples: readonly number[]): void {
  const drawn = chartsNow().find((c) => c.rows.includes("score"));
  if (drawn) setChart(drawn.id, { samples: sampleSet(samples) });
  else addChart({ ...chartOf(0), samples: sampleSet(samples) });
}

// A box of its own for what is read, which it then holds for good, or for a chart.
export const takeOut = (thing: Thing): void => arrange(takenOut(now(), { ...thing, size: 1 }));

// The box gone from the tree: a chart still in the address so stands again under the figures (`withCharts`).
export const closeBox = (thing: Thing): void => arrange(closed(now(), boxId(thing)) ?? FIRST_TREE);

export const closeChart = (id: number): void => chartsTo(chartsNow().filter((c) => c.id !== id));

export function resetBoxes(): void {
  setCharts(FIRST_CHARTS);
  store.set({ tree: FIRST_TREE, unsaved: { arrangement: null } });
}

// The one mount that tells the account, once the boxes rest; its refusal is the page's to say.
export function useKeptBoxes(): CommandFailure | null {
  const unsaved = store.useStore((s) => s.unsaved);
  const keeps = useAccountFiles()("set-user-settings");
  const { pending, failure, run } = useCommand<"boxes">("boxes", ACCOUNT);
  const tell = useEffectEvent(async (what: NonNullable<typeof unsaved>) => {
    await run("boxes", () => commands["set-user-settings"](what));
    if (store.get().unsaved === what) store.set({ unsaved: null });
  });
  useEffect(() => {
    if (!unsaved || !keeps || pending) return;
    const rested = window.setTimeout(() => void tell(unsaved), KEEP_BOXES_MS);
    return () => window.clearTimeout(rested);
  }, [unsaved, keeps, pending]);
  return failure;
}
