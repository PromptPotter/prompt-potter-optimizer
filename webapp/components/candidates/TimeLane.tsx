import { useMemo, useRef, useState } from "react";
import { Button, FailureLine, Loading, Said } from "@/components/ui";
import { cx } from "@/lib/cx";
import { cssPct, fmtGap } from "@/lib/format";
import { useWorkspace } from "@/lib/state/workspace";
import { useSelection } from "@/lib/state/selection";
import { useTimeRay } from "@/lib/state/poll";
import { useSelectNode } from "@/lib/hooks/useSelectNode";
import { useViewedLineage } from "@/lib/state/lineage";
import { armAt, placeSteps, raySteps } from "@/lib/derivations";
import { encodeCyclePath } from "@/lib/ids";
import type { CandidateBar } from "@/lib/types";
import { barRound } from "./lineage-tree";
import type { PlotGeometry } from "./FitnessChart";

export type TimeLaneModel = ReturnType<typeof useTimeLane>;

// The viewed cycle's steps up to the viewed moment, on the bars' axis, as every folded pane reads it;
// and the playhead: the step picked to read, which folds nothing (rewinding the run to it is an act in
// its reading). Unpicked, it stands on the latest step.
export function useTimeLane(views: readonly CandidateBar[], plot: PlotGeometry | null) {
  const { viewed, at } = useWorkspace();
  const rootKey = viewed ? encodeCyclePath(viewed.path) : "";
  const { index } = useViewedLineage();
  const ray = useTimeRay();
  const steps = useMemo(() => {
    const all = raySteps(ray.steps, rootKey);
    // Up to the last own step at or before the viewed offset, which may fall between two steps.
    return at === null ? all : all.slice(0, all.findLastIndex((s) => s.pathKey === rootKey && s.offset <= at) + 1);
  }, [ray.steps, rootKey, at]);
  const placed = useMemo(
    () =>
      placeSteps(
        steps,
        views.map((v) => ({ key: v.key, round: barRound(v), arm: v.reading?.arm.key ?? null })),
        plot?.centers ?? [],
        rootKey,
        (address) => index.byAddress.get(address)?.parent ?? null,
      ),
    [steps, views, plot, rootKey, index],
  );
  const [picked, setPicked] = useState<{ root: string; key: string } | null>(null);
  const found = picked?.root === rootKey ? placed.findIndex((p) => p.step.key === picked.key) : -1;
  const k = found < 0 ? placed.length - 1 : found;
  const pick = (i: number) => {
    const p = placed[Math.min(placed.length - 1, Math.max(0, i))];
    if (p) setPicked({ root: rootKey, key: p.step.key });
  };
  return { ...ray, steps, rootKey, placed, k, pick };
}

const KEYS: Record<string, number> = { ArrowLeft: -1, ArrowRight: 1, Home: -Infinity, End: Infinity };
// The lane is one control: on a touch screen it owns a 44px box (app/CLAUDE.md).
const TOUCH_PX = 44;

// A tick under the bar a step is served on, a dot across its round's band; a press picks the nearest.
export function TimeLane({ lane }: { lane: TimeLaneModel }) {
  const { placed, k, pick, steps, head, earlier, hasMore, loadOlder, rootKey } = lane;
  const svg = useRef<SVGSVGElement>(null);
  if (steps.length === 0) {
    if (head.status === "failed") return <FailureLine failure={head.failure} lead="Chronology unavailable." />;
    if (head.status !== "ready") return <Loading className="time-lane-empty">Reading the steps…</Loading>;
    // Served steps, none up to the viewed moment: it stands before the loaded window.
    if (hasMore) return <Button variant="ghost" onClick={loadOlder}>‹ Earlier: the viewed moment is before these steps</Button>;
    return <span className="time-lane-empty">Nothing recorded yet</span>;
  }
  // The chart has not laid its bars yet: the lane waits on its axis.
  if (placed.length === 0) return null;
  const nearest = (clientX: number): number => {
    const box = svg.current?.getBoundingClientRect();
    const f = box?.width ? (clientX - box.left) / box.width : (placed[k]?.x ?? 0);
    return placed.reduce((best, p, i) => (Math.abs(p.x - f) < Math.abs(placed[best]!.x - f) ? i : best), 0);
  };
  const from = Math.min(...placed.map((p) => p.x));
  return (
    <>
      <svg
        ref={svg}
        className="time-lane"
        width="100%"
        height={TOUCH_PX}
        role="slider"
        tabIndex={0}
        aria-label="Steps, in order: pick one to read it"
        aria-valuemin={0}
        aria-valuemax={placed.length - 1}
        aria-valuenow={k}
        aria-valuetext={placed[k]?.step.activity.label}
        onClick={(e) => pick(nearest(e.clientX))}
        onKeyDown={(e) => {
          const by = KEYS[e.key];
          if (by === undefined) return;
          e.preventDefault();
          pick(k + by);
        }}
      >
        {/* Steps before the loaded window are unread, never absent. */}
        {hasMore && <rect className="time-lane-unread" x={0} y={0} width={cssPct(from)} height={TOUCH_PX} />}
        {placed.map(({ step, x, band }, i) => {
          const mark = cx(
            "time-lane-mark",
            `tone-${step.activity.tone}`,
            step.pathKey !== rootKey && "is-elsewhere",
            i === k && "is-picked",
          );
          return band ? (
            <circle key={step.key} className={mark} cx={cssPct(x)} cy={32} r={2} />
          ) : (
            <line key={step.key} className={mark} x1={cssPct(x)} x2={cssPct(x)} y1={10} y2={24} />
          );
        })}
      </svg>
      {earlier.status === "failed" && <FailureLine failure={earlier.failure} lead="Earlier history did not load." />}
      <StepReading lane={lane} />
    </>
  );
}

function StepReading({ lane }: { lane: TimeLaneModel }) {
  const { viewed, pick, navigate, at } = useWorkspace();
  const { setSelectionForRound } = useSelection();
  const { index } = useViewedLineage();
  const { pick: pickNode } = useSelectNode();
  const placed = lane.placed[lane.k];
  if (!placed || !viewed) return null;
  const { step } = placed;
  const { tone, label, value, sub, detail } = step.activity;
  const own = step.pathKey === lane.rootKey;
  const node = step.arm !== null && step.round !== null ? armAt(index, step.path, { round: step.round, arm: step.arm }) : null;
  const gap = fmtGap(step.gapBeforeS);
  const acts: [string, () => void, unknown][] = [
    [`Pick ${node?.label}`, () => node && pickNode(node), node],
    ["Rewind here", () => {
      navigate({ path: viewed.path, pick, at: step.offset });
      if (step.round !== null) setSelectionForRound(step.round);
    }, own && at !== step.offset],
    ["Open that run", () => navigate({ path: step.path }), !own],
    ["Now ›", () => navigate({ path: viewed.path, pick, at: null }), at !== null],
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
