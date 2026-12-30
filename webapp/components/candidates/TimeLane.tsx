import { useMemo } from "react";
import { Button, coded, Loading, ReadState, Said, type PlotLane } from "@/components/ui";
import { SAMPLE_STATUS_LABELS, type HierarchyStep } from "@/lib/api/types";
import { fmtGap } from "@/lib/format";
import { navigate, openView, setViewKeys, useAt, usePick, useViewed } from "@/lib/state/workspace";
import { useTimeRay } from "@/lib/state/dashboard";
import { shownData } from "@/lib/hooks/useRead";
import { useViewedLineage } from "@/lib/state/lineage";
import {
  barsAreCycles,
  candidateAt,
  cycleAt,
  placeSteps,
  raySteps,
  roundLabel,
  type BarSlot,
  type LineageIndex,
} from "@/lib/derivations";
import type { PlotAxis } from "@/lib/plot-axis";

export type TimeLaneModel = ReturnType<typeof useTimeLane>;

// What a step is about on the line as it stands now: its candidate, else its round; `missing` says
// which of them the line does not hold (a rewind took it off, or no bar stands for it yet).
function aboutStep(index: LineageIndex, axis: PlotAxis<BarSlot>, { parent, facts: { candidate, arm, round } }: HierarchyStep) {
  // A fork's line opens on its parent's bars, so an arm is looked for among the bars, not on one cycle.
  const named = arm === null ? undefined : axis.slots.findLast((slot) => slot.arm === arm);
  // A bench pass names its arm and no round; a parent measured again is its round's step, its bar another's.
  const node = candidateAt(index, candidate) ?? (round === null ? candidateAt(index, named?.key ?? null) : null);
  const about = { node, round: null, missing: null };
  // A pick that holds inner runs draws them for the bars, and this lane with them: its round opens instead.
  if (node !== null && barsAreCycles(node)) return { ...about, node: null, round };
  if (node !== null || round === null) return about;
  if (candidate !== null && named === undefined) return { ...about, missing: "its candidate is not on the line" };
  const held = cycleAt(index, parent)?.children.some((c) => c.entry_kind === "round" && c.facts.round === round);
  return held ? { ...about, round } : { ...about, missing: `${roundLabel(round)} is not on the line` };
}

// The viewed cycle's steps on the bars' axis. The playhead is the address's `at`, the step pressed, however
// far the run goes on (-1: it is not loaded), else the last own step. A press moves it there and opens what
// the step is about, as a press on its bar does; pressed again, it is let go. An inner run's step is no
// stop here: a press opens that run.
export function useTimeLane(axis: PlotAxis<BarSlot>) {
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
    const step = placed[i]?.step.last;
    if (!step || !viewed) return;
    if (step.parent !== rootKey) return navigate({ cycle: step.parent });
    if (step.facts.offset === at) {
      navigate({ cycle: rootKey });
      return setViewKeys({ round: null, observe: null });
    }
    const { node, round } = aboutStep(index, axis, step);
    // A step about neither moves the playhead alone: the pick stays.
    const picked = round === null ? candidate : null;
    navigate({ cycle: rootKey, pick: node?.address ?? picked, at: step.facts.offset });
    if (round !== null) setViewKeys({ round, observe: null });
  };
  return { ...ray, axis, steps, rootKey, placed, k, at, pick };
}

// The steps as a lane of their own stops: a tick under the bar a step is served on, a dot across
// its round's band; a press picks the nearest.
export function stepsLane(lane: TimeLaneModel): PlotLane {
  const { placed, k, at, pick, steps, head, earlier, hasMore, rootKey } = lane;
  const unread = new Set(shownData(head)?.unreadable_inner.map((u) => u.campaign_id)).size;
  const instead =
    steps.length > 0 ? undefined : (
      <ReadState read={head} subject="the steps" className="time-lane-empty" idle={<Loading className="time-lane-empty">Reading the steps…</Loading>}>
        {() => <span className="time-lane-empty">Nothing recorded yet</span>}
      </ReadState>
    );
  const every = unread === 0 ? "every step" : `every step but those of ${unread} unreadable inner run${unread === 1 ? "" : "s"}`;
  // A step a link pressed, older than the window: its line is one press on Earlier away.
  const unloaded = at !== null && k < 0 && hasMore && steps.length > 0;
  return {
    key: "timeline",
    label: "Timeline",
    sub: unloaded ? "the pressed step is before these" : every,
    control: unloaded && <Earlier lane={lane} />,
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

const Earlier = ({ lane }: { lane: TimeLaneModel }) => (
  <Button variant="ghost" onClick={lane.loadOlder}>‹ Earlier</Button>
);

function StepReading({ lane, k }: { lane: TimeLaneModel; k: number }) {
  const { index } = useViewedLineage();
  const placed = lane.placed[k];
  if (!placed) return null;
  const { first, last, cluster } = placed.step;
  const { parent, facts } = last;
  // A narrated line is a label and its detail alone (`Narration.read`), read here without a hover.
  const { tone, label, detail } = facts.activity;
  const own = parent === lane.rootKey;
  const ran = index.byAddress.get(parent);
  const host = candidateAt(index, facts.host);
  const missing = own ? aboutStep(index, lane.axis, last).missing : null;
  const gap = fmtGap(first.facts.gap_before_s);
  const { scored } = facts;
  const answer = scored?.answer ?? null;
  return (
    <div className="time-lane-reading">
      <Said tone={tone} label={label} />
      {detail && <span>{coded(detail)}</span>}
      {scored && <span>{`s${scored.position} · ${SAMPLE_STATUS_LABELS[scored.status]}`}</span>}
      <span className="time-lane-when">
        {new Date(facts.ts).toLocaleString()}
        {cluster > 1 && ` · ${cluster} steps`}
        {host && ` · for ${host.label}`}
        {!own && ` · in ${ran && "label" in ran ? ran.label : parent}`}
        {gap && ` · after ${gap} silent`}
        {missing && ` · ${missing}`}
      </span>
      {answer !== null && <Button variant="ghost" onClick={() => openView("samples", answer)}>Open its cell</Button>}
      {lane.hasMore && <Earlier lane={lane} />}
    </div>
  );
}
