import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewedLineage } from "@/lib/state/lineage";
import { useViewed } from "@/lib/state/workspace";
import { useCells } from "@/lib/hooks/useCells";
import { useEntry } from "@/lib/hooks/useRegistry";
import type { HierarchyCycle } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { hasTag, runNextStep } from "@/lib/derivations";
import { Empty, ReadState } from "@/components/ui";
import { SummaryBlock } from "@/components/chat/SummaryBlock";
import { HardSamplesPreview } from "@/components/chat/HardSamplesPreview";

// The chat's one run block, the sample walk: the leader and the heatmap are the dashboard's. Its samples are
// asked beside the dashboard that says whether it is drawn; an L4 outer campaign's are its inner runs'.
export function RunCard() {
  const { dash, isLive } = useViewedDashboard();
  const { tree } = useViewedLineage();
  const campaign = useEntry(useViewed()?.campaign ?? null) ?? tree;
  const sampled = campaign !== null && !hasTag(campaign, "self_optimization");
  const { datasetName, read } = useCells(sampled ? {} : null);

  if (!sampled || !dash?.cycle_id) return null;
  if (!isLive && dash.rounds.length === 0) return null;

  // A 404 says one answer for what is not there and what is another account's, and so does the line under it.
  return (
    <section className={cx("run-card", isLive && "is-live")} aria-label="This run">
      <ReadState
        read={read}
        subject={`this campaign’s samples (${datasetName})`}
        gone={<Empty>This campaign’s samples are not yours to read, or are gone.</Empty>}
        empty={({ samples }) => (samples.length === 0 ? <Empty>No samples on this campaign’s dataset yet.</Empty> : null)}
      >
        {(roster) => <HardSamplesPreview roster={roster} />}
      </ReadState>
    </section>
  );
}

// The cycle entry as served when its producer detached: frozen, never re-worded here.
export function RunSummaryItem({ cycle }: { cycle: HierarchyCycle }) {
  const changes = cycle.facts.standing?.changes;
  const nextStep = runNextStep(cycle.state);
  return (
    <div className="chat-msg ai stack-4" role="note">
      <SummaryBlock dense entry={cycle} />
      {nextStep ? <p className="run-summary-line">{nextStep}</p> : null}
      {changes ? <p className="run-summary-line">{changes}</p> : null}
    </div>
  );
}
