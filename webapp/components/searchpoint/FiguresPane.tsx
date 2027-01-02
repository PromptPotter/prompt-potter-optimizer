import { useContext } from "react";
import { TakeOut } from "@/components/act/TakeOut";
import { OuterSignalPanel } from "@/components/dashboard/scoring/OuterSignalPanel";
import { Pane, PaneColumn, Standing, Toolbar, ToolbarSpacer } from "@/components/ui";
import { hasTag } from "@/lib/derivations";
import { useLeaderRoster } from "@/lib/hooks/useLeaderEvidence";
import { useEntry } from "@/lib/hooks/useRegistry";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedLineage } from "@/lib/state/lineage";
import { setDevice, useDevice } from "@/lib/state/view-state";
import { NONE_VIEWED, useViewed } from "@/lib/state/workspace";
import { ComparedFacts, LeadFigures } from "./ComparedFacts";
import { CompareWith } from "./CompareWith";

// The run's figures over its chart, as tall as its lines, its first line the box's head: from its start to its best, and
// every candidate unfolded under them where they stand in no box of their own.
export function FiguresPane() {
  const { roster } = useLeaderRoster();
  const { stands } = useContext(Standing);
  const open = useDevice("candidatesOpen");
  const count = useViewedDashboard().dash?.line.length;
  return (
    <LeadFigures roster={roster} grip={useContext(PaneColumn)?.grip}>
      {!!count && !stands("candidates") && (
        <>
          <Toolbar>
            <button type="button" className="quiet-btn text-dim-sm" aria-expanded={open} onClick={() => setDevice({ candidatesOpen: !open })}>
              {open ? "▾" : "▸"} All {count} candidates
            </button>
            {open && (
              <>
                <ToolbarSpacer />
                <CompareWith />
                <TakeOut box={{ kind: "candidates", of: "" }} label="all candidates" />
              </>
            )}
          </Toolbar>
          {open && <AllCandidates under />}
        </>
      )}
    </LeadFigures>
  );
}

// Every candidate of the run and every pin by all that is known of each; at an L4 root, its outer signal under them.
function AllCandidates({ under }: { under?: boolean }) {
  const { roster, inkOf } = useLeaderRoster(true);
  const viewed = useViewed();
  const outer = hasTag(useEntry(viewed?.rootCampaign ?? null), "self_optimization") && viewed?.root === viewed?.address;
  return (
    <div className="stack-10">
      <ComparedFacts roster={roster} inkOf={inkOf} under={under} />
      {outer && <OuterSignalPanel />}
    </div>
  );
}

export function CandidatesPane() {
  const { treeRead } = useViewedLineage();
  return (
    <Pane
      toolbar={
        <>
          <ToolbarSpacer />
          <CompareWith />
        </>
      }
      read={treeRead}
      subject="the viewed run's candidates"
      unasked={NONE_VIEWED}
    >
      <AllCandidates />
    </Pane>
  );
}
