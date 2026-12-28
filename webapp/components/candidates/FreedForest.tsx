import { useMemo, useState } from "react";
import { commands } from "@/lib/api";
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
import { navigate, pickCandidate, useKeys, usePick, useViewed } from "@/lib/state/workspace";
import { candidatesOf, cycleAt, electedColumns, primaryMetric, shownMetrics } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { CleanupConfirmModal } from "./CleanupConfirmModal";
import { TreePairing } from "./TreePairing";
import { Forest, type CladogramCtx } from "./Forest";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { useViewedCycle, useViewedLineage, useWithdrawn } from "@/lib/state/lineage";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";

// The bars' lineage lane freed into a box of its own under them, in the Candidates pane's body.
export function FreedForest({ dash }: { dash: ServedDashboard }) {
  const viewed = useViewed();
  const address = viewed?.address ?? null;
  const pick = usePick();
  const cycle = useViewedCycle();
  const facts = cycle?.facts;
  const selection = facts?.standing?.selection ?? null;
  const { metrics, samples } = useKeys();
  const picked = !!samples?.length;
  const metric = picked ? "fitness" : primaryMetric(shownMetrics(metrics, dash.display_metric), electedColumns(facts));
  const { tree, index, answered } = useViewedLineage();
  const { expanded, onLaneActivate } = useCampaignForest();
  const candidates = tree?.facts.deep?.candidates ?? null;
  const viewedHasRounds = cycle !== null && candidatesOf(cycle).length > 0;
  // The viewed fork's parent as the tree serves it; null for a root.
  const forkParent = cycleAt(index, facts?.spawn?.parent ?? null);

  // No read offers the stub's delete: its reader's kinds say whether it is drawn.
  const files = useFiles(address);
  const del = useCommand<"delete-cycle">("lineage-delete", address);
  const drawnOn = tree?.address ?? null;
  const cleanup = useCommand<"cleanup-empty-cycles">("lineage-cleanup", drawnOn);
  // The dialog is the campaign's it was pressed on: another campaign reads it closed.
  const [cleaningOn, setCleaningOn] = useState<string | null>(null);
  // Null until the subtree is read: the listing does not count them.
  const stubCount = tree?.facts.deep?.deletable_stubs ?? null;

  const pins = usePinMarks();
  const invalidated = useWithdrawn();
  const ctx = useMemo<CladogramCtx>(() => {
    const compared = new Map(dash.line.map((c) => [c.address, c.overlap?.level.point]));
    return {
      viewedKey: address,
      // The pins, in the ink Leader reads each in; `?` under an open steer draft's edit.
      pins,
      invalidated,
      answered,
      isPicked: (n) => n.node.address === pick,
      onPickCandidate: (n) => pickCandidate(n.node.address === pick ? null : n.node.address),
      // Under picked samples, the bars' own level (`ServedDashboard.compared`): none off the viewed line.
      levelOf: ({ node }) => (picked ? compared.get(node.address) : node.facts.reading.own?.[metric]?.point) ?? PLACEHOLDER,
    };
  }, [address, pick, pins, invalidated, answered, dash.line, picked, metric]);

  return (
    <section className="box-full" aria-label="Campaign lineage">
      <Toolbar>
        {candidates !== null && (
          <Badge>
            {candidates} {candidates === 1 ? "candidate" : "candidates"}
          </Badge>
        )}
        <ToolbarSpacer />
        {stubCount !== null && stubCount > 0 && (
          <Chip
            icon
            ariaLabel={`Clean up ${stubCount} empty-stub fork${stubCount === 1 ? "" : "s"}`}
            title={`Delete ${stubCount} empty-stub fork${stubCount === 1 ? "" : "s"} from disk`}
            onClick={() => {
              cleanup.clear();
              setCleaningOn(drawnOn);
            }}
          >
            <IconBroom />
          </Chip>
        )}
        <CopyButton data={tree} title="Copy the lineage as JSON" />
        <TreePairing />
      </Toolbar>
      <section className="family-cladogram" aria-label="Campaign lineage tree">
        {/* Keyed on the drawn campaign, so the dragged height and scroll reset on moving to another, an inner run's included. */}
        <div key={tree?.address ?? "none"} className="family-cladogram-viewport">
          {tree && (
            <Forest
              tree={tree}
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
                {address && files("delete-cycle") ? (
                  <>
                    {" · "}
                    <button
                      type="button"
                      className="lineage-inherit-link"
                      disabled={del.pending !== null}
                      onClick={() =>
                        void del.run("delete-cycle", () => commands["delete-cycle"]({ address }), () =>
                          navigate({ cycle: forkParent.address }),
                        )
                      }
                    >
                      {del.pending !== null ? "deleting…" : "delete this empty fork"}
                    </button>
                  </>
                ) : null}
              </>
            ) : (
              CANDIDATES_EMPTY_WORDS.no_rounds
            )}
          </Empty>
        )}
        <FailureLine failure={del.failure} />
        {tree && cleaningOn === tree.address && stubCount !== null && (
          <CleanupConfirmModal
            stubCount={stubCount}
            cleaning={cleanup.pending !== null}
            failure={cleanup.failure}
            onCancel={() => {
              setCleaningOn(null);
              cleanup.clear();
            }}
            onConfirm={() =>
              void cleanup.run(
                "cleanup-empty-cycles",
                () => commands["cleanup-empty-cycles"]({ address: tree.facts.root }),
                () => setCleaningOn(null),
              )
            }
          />
        )}
      </section>
    </section>
  );
}
