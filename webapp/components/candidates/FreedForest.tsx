import { useMemo } from "react";
import { CANDIDATES_EMPTY_WORDS, type ServedDashboard } from "@/lib/api/types";
import {
  Badge,
  Chip,
  CopyButton,
  Empty,
  FailureLine,
  IconBroom,
  Toolbar,
  ToolbarSpacer,
} from "@/components/ui";
import { navigate, pickCandidate, usePick, useViewed } from "@/lib/state/workspace";
import { electedColumns, pickOf } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { CleanupConfirmModal } from "./CleanupConfirmModal";
import { TreePairing } from "./TreePairing";
import { Forest, type CladogramCtx } from "./Forest";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useViewedCycle, useViewedLineage, useWithdrawn } from "@/lib/state/lineage";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";

// The bars' lineage lane freed into a box of its own under them, in the Candidates pane's body.
export function FreedForest({ dash }: { dash: ServedDashboard }) {
  const viewed = useViewed();
  const pick = usePick();
  const facts = useViewedCycle()?.facts;
  const selection = facts?.standing?.selection ?? null;
  const {
    tree,
    valueByKey,
    metric,
    expanded,
    onLaneActivate,
    setTreeFreed,
    candidates,
    viewedHasRounds,
    forkParent,
    cleanup,
    deleteViewed,
    deleting,
    deleteFailure,
  } = useCampaignForest({
    address: viewed?.address ?? null,
    displayMetric: dash.display_metric,
    elected: electedColumns(facts),
  });

  const pins = usePinMarks();
  const invalidated = useWithdrawn();
  const { answered } = useViewedLineage();
  const ctx = useMemo<CladogramCtx>(
    () => ({
      viewedKey: viewed?.address ?? null,
      // The pins, in the ink Leader reads each in; `?` under an open steer draft's edit.
      pins,
      invalidated,
      answered,
      clip: null,
      isPicked: (n) => n.node.address === pick?.address,
      onPickCandidate: (n) =>
        n.node.address === pick?.address
          ? pickCandidate(null)
          : pickCandidate(pickOf(n.node), n.cycleKey),
    }),
    [viewed, pick, pins, invalidated, answered],
  );

  return (
    <section className="box-full" aria-label="Campaign lineage">
      <Toolbar>
        {candidates !== null && (
          <Badge>
            {candidates} {candidates === 1 ? "candidate" : "candidates"}
          </Badge>
        )}
        <ToolbarSpacer />
        {cleanup.stubCount !== null && cleanup.stubCount > 0 && (
          <Chip
            icon
            ariaLabel={`Clean up ${cleanup.stubCount} empty-stub fork${cleanup.stubCount === 1 ? "" : "s"}`}
            title={`Delete ${cleanup.stubCount} empty-stub fork${cleanup.stubCount === 1 ? "" : "s"} from disk`}
            onClick={cleanup.request}
          >
            <IconBroom />
          </Chip>
        )}
        <CopyButton data={tree} title="Copy the lineage as JSON" />
        <TreePairing freed setFreed={setTreeFreed} candidates={candidates} />
      </Toolbar>
      <section className="family-cladogram" aria-label="Campaign lineage tree">
        {/* Keyed on the drawn campaign, so the dragged height and scroll reset on moving to another, an inner run's included. */}
        <div key={tree?.address ?? "none"} className="family-cladogram-viewport">
          {tree && (
            <Forest
              tree={tree}
              valueByKey={valueByKey}
              metric={metric}
              part={facts?.graded_parts?.[metric] ?? PLACEHOLDER}
              expanded={expanded}
              onLaneActivate={onLaneActivate}
              ctx={ctx}
            />
          )}
        </div>
        {!viewedHasRounds && (
          <Empty className="lineage-empty">
            {forkParent ? (
              <>
                inherited from{" "}
                <button
                  type="button"
                  className="lineage-inherit-link"
                  onClick={() => navigate({ cycle: forkParent.address })}
                  title={`Switch to ${forkParent.label}`}
                >
                  {forkParent.label}
                </button>
                {selection ? ` · selection ${selection.label}` : ""}
                {" · no new rounds yet"}
                {deleteViewed ? (
                  <>
                    {" · "}
                    <button
                      type="button"
                      className="lineage-inherit-link"
                      disabled={deleting}
                      onClick={() =>
                        deleteViewed(() => navigate({ cycle: forkParent.address }))
                      }
                    >
                      {deleting ? "deleting…" : "delete this empty fork"}
                    </button>
                  </>
                ) : null}
              </>
            ) : (
              CANDIDATES_EMPTY_WORDS.no_rounds
            )}
          </Empty>
        )}
        <FailureLine failure={deleteFailure} />
        {cleanup.open && cleanup.stubCount !== null && (
          <CleanupConfirmModal
            stubCount={cleanup.stubCount}
            cleaning={cleanup.cleaning}
            failure={cleanup.failure}
            onCancel={cleanup.cancel}
            onConfirm={cleanup.confirm}
          />
        )}
      </section>
    </section>
  );
}
