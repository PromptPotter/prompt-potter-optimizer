import { ForkPress } from "@/components/act/ForkPress";
import { LensEditor } from "@/components/criterion/Criterion";
import { Button, Loading, Said } from "@/components/ui";
import type { ServedDashboard } from "@/lib/api/types";
import { cycleAt } from "@/lib/derivations";
import { failureOf } from "@/lib/hooks/useRead";
import { useServedCriterion } from "@/lib/hooks/useServedCriterion";
import { setChart } from "@/lib/state/arrangement";
import { useChart } from "@/lib/state/chart";
import { useViewedLineage } from "@/lib/state/lineage";
import { lensOf } from "@/lib/state/scoring-mask";
import { useViewed } from "@/lib/state/workspace";
import type { CandidateBar } from "@/lib/types";
import { FitnessRankSummary } from "./FitnessRankSummary";
import { SamplePicker } from "./SamplePicker";

// What of a chart's mask is being asked, that moves no bar yet.
export type MaskPanel = "samples" | "lens" | null;

// What a chart reads under is open over it while it is asked: the questions as they are picked, and a formula for as long as
// the bars stand under one.
export function ChartMask({ dash, views, open, onOpen }: { dash: ServedDashboard; views: CandidateBar[]; open: MaskPanel; onOpen: (open: MaskPanel) => void }) {
  const { id, lens } = useChart();
  const { readUnder } = useViewedLineage();
  const asRun = () => {
    setChart(id, { lens: null });
    onOpen(null);
  };
  return (
    <>
      {open === "samples" && (
        <>
          <SamplePicker dash={dash} />
          <Button onClick={() => onOpen(null)}>Done</Button>
        </>
      )}
      {dash.picked_apart && <Said {...dash.picked_apart} />}
      {readUnder && <Said {...readUnder} />}
      {(lens !== null || open === "lens") && (
        <>
          <WhatIf views={views} live={dash.live} />
          <Button onClick={asRun}>Back to the run’s own formula</Button>
        </>
      )}
    </>
  );
}

// The formula asked, what it moved, and the branch that would run under it: each served, and drawn only as the answer
// to the text on screen.
function WhatIf({ views, live }: { views: CandidateBar[]; live: boolean }) {
  const { id, lens } = useChart();
  const served = useServedCriterion();
  const address = useViewed()?.address ?? null;
  const { index, treeRead, answered } = useViewedLineage();
  const deep = answered && lens !== null ? cycleAt(index, address)?.facts.deep : null;
  const failure = lens === null ? null : failureOf(treeRead);
  const fork = deep?.lens_fork;
  return (
    <>
      <LensEditor
        lens={lens ?? ""}
        onLens={(text) => setChart(id, { lens: lensOf(text, served) })}
        own={served.formula ?? ""}
        fitness={served.fitness}
        formula={deep?.lens_criterion ?? null}
        failure={failure}
        summary={
          deep ? (
            <FitnessRankSummary views={views} shift={deep.lens_shift} />
          ) : lens !== null && failure === null ? (
            <Loading>Reading this formula…</Loading>
          ) : null
        }
      />
      {fork && (
        <div>
          <Said {...fork.lede} />{" "}
          {fork.press && (
            <ForkPress
              ask={fork.press}
              hint={`Set up a branch at round ${fork.round} carrying this formula, keeping every round before it. Its Start runs it${live ? " and stops this run" : ""}.`}
            >
              Apply from round {fork.round}
            </ForkPress>
          )}
        </div>
      )}
    </>
  );
}
