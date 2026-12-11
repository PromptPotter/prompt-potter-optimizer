import { useMemo } from "react";
import { Button, Loading, ReadState, Said, type PlotLane } from "@/components/ui";
import { fmtGap } from "@/lib/format";
import { navigate, setViewKeys, useAt, usePick, useViewed } from "@/lib/state/workspace";
import { useTimeRay } from "@/lib/state/poll";
import { useSelectNode } from "@/lib/hooks/useSelectNode";
import { useViewedLineage } from "@/lib/state/lineage";
import { armAt, placeSteps, raySteps, type PlotAxis } from "@/lib/derivations";
import { encodeCyclePath } from "@/lib/ids";
import type { CandidateBar } from "@/lib/types";
import { barRound } from "./lineage-tree";

export type TimeLaneModel = ReturnType<typeof useTimeLane>;

// The viewed cycle's steps up to the viewed moment, on the bars' axis, as every folded pane reads it.
// The playhead is the address's `at`: it stands on the last own step at or before it, and picking a
// step moves the viewed moment there. An inner run's step is no stop here: picking it opens that run.
export function useTimeLane(views: readonly CandidateBar[], axis: PlotAxis) {
  const viewed = useViewed();
  const candidate = usePick();
  const at = useAt();
  const rootKey = viewed ? encodeCyclePath(viewed.path) : "";
  const { index } = useViewedLineage();
  const ray = useTimeRay();
  const all = useMemo(() => raySteps(ray.steps, rootKey), [ray.steps, rootKey]);
  const steps = useMemo(
    // Up to the last own step at or before the viewed offset, which may fall between two steps.
    () => (at === null ? all : all.slice(0, all.findLastIndex((s) => s.pathKey === rootKey && s.offset <= at) + 1)),
    [all, rootKey, at],
  );
  const placed = useMemo(
    () =>
      placeSteps(
        steps,
        views.map((v) => ({ key: v.key, round: barRound(v), arm: v.reading?.arm.key ?? null })),
        axis.centers,
        rootKey,
        (address) => index.byAddress.get(address)?.parent ?? null,
      ),
    [steps, views, axis, rootKey, index],
  );
  const own = placed.findLastIndex((p) => p.step.pathKey === rootKey);
  const k = own < 0 ? placed.length - 1 : own;
  const pick = (i: number) => {
    const step = placed[i]?.step;
    if (!step || !viewed) return;
    if (step.pathKey !== rootKey) return navigate({ path: step.path });
    // The latest step is now: the view follows the run again.
    const now = step.key === all.findLast((s) => s.pathKey === rootKey)?.key;
    navigate({ path: viewed.path, pick: candidate, at: now ? null : step.offset });
    if (step.round !== null) setViewKeys({ round: step.round, observe: null });
  };
  return { ...ray, steps, rootKey, placed, k, pick, candidate };
}

// The steps as a lane of their own stops: a tick under the bar a step is served on, a dot across
// its round's band; a press picks the nearest.
export function stepsLane(lane: TimeLaneModel): PlotLane {
  const { placed, k, pick, steps, head, earlier, hasMore, loadOlder, rootKey } = lane;
  const instead =
    steps.length > 0 ? undefined : (
      <ReadState read={head} subject="the steps" className="time-lane-empty" idle={<Loading className="time-lane-empty">Reading the steps…</Loading>}>
        {() =>
          hasMore ? (
            // Served steps, none up to the viewed moment: it stands before the loaded window.
            <Button variant="ghost" onClick={loadOlder}>‹ Earlier: the viewed moment is before these steps</Button>
          ) : (
            <span className="time-lane-empty">Nothing recorded yet</span>
          )
        }
      </ReadState>
    );
  return {
    key: "timeline",
    label: "Timeline",
    sub: "every step",
    instead,
    stops: placed.map(({ step, x, band }) => ({
      key: step.key,
      x,
      band,
      tone: step.activity.tone,
      quiet: step.pathKey !== rootKey,
    })),
    // Steps before the loaded window are unread, never absent.
    unreadBefore: hasMore && placed.length > 0 ? Math.min(...placed.map((p) => p.x)) : null,
    current: placed.length > 0 ? k : null,
    onPick: pick,
    said: (i) => placed[i]?.step.activity.label ?? "",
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
  const { pick: pickNode } = useSelectNode();
  const placed = lane.placed[k];
  if (!placed || !viewed) return null;
  const { step } = placed;
  const { tone, label, value, sub, detail } = step.activity;
  const own = step.pathKey === lane.rootKey;
  const node = step.arm !== null && step.round !== null ? armAt(index, step.path, { round: step.round, arm: step.arm }) : null;
  const gap = fmtGap(step.gapBeforeS);
  const acts: [string, () => void, unknown][] = [
    [`Pick ${node?.label}`, () => node && pickNode(node), node],
    ["Now ›", () => navigate({ path: viewed.path, pick: lane.candidate, at: null }), at !== null],
    ["‹ Earlier", lane.loadOlder, lane.hasMore],
  ];
  return (
    <div className="time-lane-reading">
      <Said tone={tone} label={label} value={value} sub={sub} detail={detail} />
      <span className="time-lane-when">
        {new Date(step.ts).toLocaleString()}
        {step.cluster > 1 && ` · ${step.cluster} steps`}
        {!own && ` · in ${step.path[step.path.length - 1]?.cycleId ?? ""}`}
        {gap && ` · after ${gap} silent`}
      </span>
      {acts.map(([name, act, offered]) =>
        offered ? <Button key={name} variant="ghost" onClick={act}>{name}</Button> : null,
      )}
    </div>
  );
}
