// Runs laid above one another: each one's score band on the one axis, so a glance says which climbs and where.

import { useMemo, useRef } from "react";
import { subtreeRead } from "@/lib/api/reads";
import type { ListedCampaign } from "@/lib/api/types";
import { figureOf, tagValue } from "@/lib/derivations";
import { useBox } from "@/lib/hooks/useBox";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { navigate, usePins } from "@/lib/state/workspace";
import { columnsOf, layoutOf } from "./columns";
import { ScoreBand } from "./ScoreBand";

// A rate's own bounds: the one axis of runs read against each other.
export const RATE: [number, number] = [0, 1];

type Started = Exclude<ListedCampaign, { entry_kind: "unstarted" }>;

function Lane({ run, here }: { run: Started; here: boolean }) {
  const tree = shownData(useRead(subtreeRead(run.address, null, null)));
  const ref = useRef<HTMLSpanElement>(null);
  const { width } = useBox(ref);
  const line = run.facts.live_cycle;
  const cycle = tree?.children.find((c) => c.address === line) ?? null;
  const columns = useMemo(() => columnsOf(cycle, null), [cycle]);
  const layout = useMemo(() => layoutOf(columns, width, null, 28), [columns, width]);
  const rate = columns.every((c) => c.level === null || c.level.unit === "rate");
  return (
    <button type="button" className="lane" aria-current={here ? true : undefined} onClick={() => navigate({ cycle: line })}>
      <span className="lane-name">
        <b>{run.label}</b>
        <small>{[tagValue(run, "optimizer") ?? figureOf(run, "optimizer")?.value, figureOf(run, "bench")?.value].filter(Boolean).join(" · ")}</small>
      </span>
      <span className="lane-band" ref={ref}>{columns.length > 0 && width > 0 && <ScoreBand columns={columns} layout={layout} domain={rate ? RATE : undefined} />}</span>
    </button>
  );
}

// The runs a comparison holds, the viewed one first; two candidates of one run share its lane.
export function useCompared(viewed: string): Started[] {
  const { entries } = useRegistry();
  const pins = usePins();
  return useMemo(() => {
    const holds = (e: ListedCampaign, address: string) => address === e.address || address.startsWith(`${e.address}::`);
    const found = [viewed, ...pins.map((p) => p.address)].flatMap((a) => entries.find((e) => holds(e, a)) ?? []);
    return [...new Set(found)].filter((e): e is Started => e.entry_kind !== "unstarted");
  }, [entries, pins, viewed]);
}

export function Stack({ runs }: { runs: readonly Started[] }) {
  return (
    <div className="lanes" aria-label="The runs above one another" role="group">
      {runs.map((run, i) => <Lane key={run.address} run={run} here={i === 0} />)}
    </div>
  );
}
