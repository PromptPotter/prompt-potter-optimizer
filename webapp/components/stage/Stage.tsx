import { Figure, FigureRow } from "@/components/shell/FigureRow";
import { Loading, ReadState, Said } from "@/components/ui";
import { read } from "@/lib/api/reads";
import type { HierarchyCycle } from "@/lib/api/types";
import { figureOf, type FigureKey } from "@/lib/derivations";
import { useRead } from "@/lib/hooks/useRead";
import { LINEAGE_WARMING, useViewedCycle, useViewedLineage } from "@/lib/state/lineage";

// The live round's figures, then the result, as the masthead's row serves them.
const SHOWN: readonly FigureKey[] = ["state", "rounds", "result"];

// The stage, read across a room from a phone up to a TV: the run the server says to follow
// (`cycle_addressing.py::followed_cycle`) under its served name, then its served
// figures; the served line says whose run it is, or why there is none.
// It holds no control.
export function Stage() {
  const served = useRead(read("active-session"));
  return (
    <main className="stage-screen">
      <ReadState read={served} subject="the run to follow">
        {(active) => (
          <>
            <div className="stage-said">
              <Said
                tone={active.said.tone}
                label={active.said.label}
                detail={active.said.detail}
              />
            </div>
            {active.address !== null && <StageRun />}
          </>
        )}
      </ReadState>
    </main>
  );
}

function StageRun() {
  const { tree, treeRead } = useViewedLineage();
  const cycle = useViewedCycle();
  return (
    <ReadState read={treeRead} subject="this run" idle={<Loading>Reading this run…</Loading>}>
      {() =>
        tree === null || cycle === null ? (
          <Loading>{LINEAGE_WARMING}</Loading>
        ) : (
          <StageFigures name={tree.label} cycle={cycle} />
        )
      }
    </ReadState>
  );
}

function StageFigures({ name, cycle }: { name: string; cycle: HierarchyCycle }) {
  const figures = SHOWN.map((key) => figureOf(cycle, key)).filter(
    (row) => row !== null,
  );
  return (
    <div className="stage">
      <h1 className="stage-name">{name}</h1>
      {figures.length > 0 && (
        <FigureRow>
          {figures.map((row) => (
            <Figure key={row.key} row={row} />
          ))}
        </FigureRow>
      )}
    </div>
  );
}
