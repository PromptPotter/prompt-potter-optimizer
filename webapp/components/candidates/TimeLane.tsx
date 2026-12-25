import { useMemo } from "react";
import { Button, Loading, ReadState, Said, type PlotLane } from "@/components/ui";
import { fmtGap } from "@/lib/format";
import { navigate, pressCandidate, setViewKeys, useAt, usePick, useViewed } from "@/lib/state/workspace";
import { useTimeRay } from "@/lib/state/dashboard";
import { shownData } from "@/lib/hooks/useRead";
import { useViewedLineage } from "@/lib/state/lineage";
import { candidateAt, pickOf, placeSteps, raySteps, type PlotAxis } from "@/lib/derivations";

export type TimeLaneModel = ReturnType<typeof useTimeLane>;

// The viewed cycle's steps on the bars' axis, the whole run's: a step past the viewed moment falls on
// a slot drawn ahead. The playhead is the address's `at`: it stands on the last own step at or before
// it (-1: none loaded there), and picking a step moves the viewed moment there. An inner run's step is
// no stop here: picking it opens that run.
export function useTimeLane(axis: PlotAxis) {
  const viewed = useViewed();
  const candidate = usePick();
  const at = useAt();
  const rootKey = viewed?.address ?? "";
  const { index } = useViewedLineage();
  const ray = useTimeRay();
  const steps = useMemo(() => raySteps(ray.steps, rootKey), [ray.steps, rootKey]);
  const placed = useMemo(
    () => placeSteps(steps, axis, rootKey, (address) => index.byAddress.get(address)?.parent ?? null),
    [steps, axis, rootKey, index],
  );
  const k = placed.findLastIndex(({ step: { last } }) => last.parent === rootKey && (at === null || last.facts.offset <= at));
  const pick = (i: number) => {
    const step = placed[i]?.step;
    if (!step || !viewed) return;
    const { parent, facts } = step.last;
    if (parent !== rootKey) return navigate({ cycle: parent });
    // The latest step is now: the view follows the run again.
    const now = step.first.address === steps.findLast((s) => s.last.parent === rootKey)?.first.address;
    navigate({ cycle: rootKey, pick: candidate, at: now ? null : facts.offset });
    if (facts.round !== null) setViewKeys({ round: facts.round, observe: null });
  };
  return { ...ray, steps, rootKey, placed, k, pick, candidate };
}

// The steps as a lane of their own stops: a tick under the bar a step is served on, a dot across
// its round's band; a press picks the nearest.
export function stepsLane(lane: TimeLaneModel): PlotLane {
  const { placed, k, pick, steps, head, earlier, hasMore, rootKey } = lane;
  const unread = new Set(shownData(head)?.unreadable_inner.map((u) => u.campaign_id)).size;
  const instead =
    steps.length > 0 ? undefined : (
      <ReadState read={head} subject="the steps" className="time-lane-empty" idle={<Loading className="time-lane-empty">Reading the steps…</Loading>}>
        {() => <span className="time-lane-empty">Nothing recorded yet</span>}
      </ReadState>
    );
  return {
    key: "timeline",
    label: "Timeline",
    sub: unread === 0 ? "every step" : `every step but those of ${unread} unreadable inner run${unread === 1 ? "" : "s"}`,
    instead,
    stops: placed.map(({ step: { first, last }, x, band }) => ({
      key: first.address,
      x,
      band,
      tone: last.facts.activity.tone,
      quiet: last.parent !== rootKey,
    })),
    // Steps before the loaded window are unread, never absent.
    unreadBefore: hasMore && placed.length > 0 ? Math.min(...placed.map((p) => p.x)) : null,
    current: k < 0 ? null : k,
    onPick: pick,
    said: (i) => placed[i]?.step.last.facts.activity.label ?? "",
    reading: (i) => (
      <>
        <ReadState read={earlier} subject="the earlier steps" gone={<></>}>{() => null}</ReadState>
        <StepReading lane={lane} k={i} />
      </>
    ),
  };
}

function StepReading({ lane, k }: { lane: TimeLaneModel; k: number }) {
  const viewed = useViewed();
  const at = useAt();
  const { index } = useViewedLineage();
  const placed = lane.placed[k];
  if (!placed || !viewed) return null;
  const { first, last: { parent, facts }, cluster } = placed.step;
  const { tone, label, value, sub, detail } = facts.activity;
  const own = parent === lane.rootKey;
  const ran = index.byAddress.get(parent);
  const node = candidateAt(index, facts.candidate);
  const host = candidateAt(index, facts.host);
  const gap = fmtGap(first.facts.gap_before_s);
  const acts: [string, () => void, unknown][] = [
    [`Pick ${node?.label}`, () => node && pressCandidate(pickOf(node), index.ranOn.get(node.address) ?? parent), node],
    ["Now ›", () => navigate({ cycle: viewed.address, pick: lane.candidate, at: null }), at !== null],
    ["‹ Earlier", lane.loadOlder, lane.hasMore],
  ];
  return (
    <div className="time-lane-reading">
      <Said tone={tone} label={label} value={value} sub={sub} detail={detail} />
      <span className="time-lane-when">
        {new Date(facts.ts).toLocaleString()}
        {cluster > 1 && ` · ${cluster} steps`}
        {host && ` · for ${host.label}`}
        {!own && ` · in ${ran && "label" in ran ? ran.label : parent}`}
        {gap && ` · after ${gap} silent`}
      </span>
      {acts.map(([name, act, offered]) =>
        offered ? <Button key={name} variant="ghost" onClick={act}>{name}</Button> : null,
      )}
    </div>
  );
}
