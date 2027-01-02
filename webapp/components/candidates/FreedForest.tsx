import { useMemo } from "react";
import { CANDIDATES_EMPTY_WORDS, type ServedDashboard } from "@/lib/api/types";
import { Chip, CopyButton, Empty, IconBroom, Toolbar, ToolbarSpacer } from "@/components/ui";
import { navigate, press, usePick, useViewed } from "@/lib/state/workspace";
import { useChart } from "@/lib/state/chart";
import { candidatesOf, cycleAt } from "@/lib/derivations";
import { PLACEHOLDER } from "@/lib/format";
import { ActButton } from "@/components/act/ActMenu";
import { Forest, type CladogramCtx } from "./Forest";
import { useCampaignForest } from "@/lib/hooks/useCampaignForest";
import { useViewedCycle, useViewedLineage } from "@/lib/state/lineage";
import { usePinMarks } from "@/lib/hooks/useLeaderEvidence";

// The bars' lineage lane freed into the whole campaign's tree under them, in the chart's body.
export function FreedForest({ dash }: { dash: ServedDashboard }) {
  const viewed = useViewed();
  const address = viewed?.address ?? null;
  const pick = usePick();
  const cycle = useViewedCycle();
  const facts = cycle?.facts;
  const selection = facts?.standing?.selection ?? null;
  const picked = useChart().samples !== null;
  const { tree, index, answered } = useViewedLineage();
  const { expanded, onLaneActivate } = useCampaignForest();
  const viewedHasRounds = cycle !== null && candidatesOf(cycle).length > 0;
  // The viewed fork's parent as the tree serves it; null for a root.
  const forkParent = cycleAt(index, facts?.spawn?.parent ?? null);

  const pins = usePinMarks();
  const ctx = useMemo<CladogramCtx>(() => {
    const overlaps = new Map(dash.line.map((c) => [c.address, c.overlap?.point]));
    return {
      viewedKey: address,
      // The pins, in the ink the table reads each in.
      pins,
      answered,
      isPicked: (n) => n.node.address === pick,
      onPickCandidate: (n) => press({ kind: "candidate", of: n.node.address }),
      // Under picked samples, the bars' own level: none off the viewed line.
      levelOf: ({ node }) => (picked ? overlaps.get(node.address) : node.facts.reading.own?.fitness?.point) ?? PLACEHOLDER,
    };
  }, [address, pick, pins, answered, dash.line, picked]);

  return (
    <section aria-label="Campaign lineage">
      <Toolbar>
        <ToolbarSpacer />
        <ActButton
          act={tree?.facts.deep?.acts[0]}
          subject={tree?.address ?? null}
          look={({ onClick, disabled }, text) => (
            <Chip icon ariaLabel={text} title={text} onClick={onClick} disabled={disabled}>
              <IconBroom />
            </Chip>
          )}
        />
        <CopyButton data={tree} title="Copy the lineage as JSON" />
      </Toolbar>
      <section className="family-cladogram" aria-label="Campaign lineage tree">
        {/* Keyed on the drawn campaign, so the dragged height and scroll reset on moving to another, an inner run's included. */}
        <div key={tree?.address ?? "none"} className="family-cladogram-viewport">
          {tree && (
            <Forest
              tree={tree}
              part={facts?.graded_parts?.fitness ?? PLACEHOLDER}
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
                <ActButton
                  act={cycle?.acts.find((act) => act.kind === "delete-cycle")}
                  subject={address}
                  look={(press, text) => (
                    <>
                      {" · "}
                      <button type="button" className="lineage-inherit-link" {...press}>
                        {text}
                      </button>
                    </>
                  )}
                  onRemoved={() => navigate({ cycle: forkParent.address }, { instead: true })}
                />
              </>
            ) : (
              CANDIDATES_EMPTY_WORDS.no_rounds
            )}
          </Empty>
        )}
      </section>
    </section>
  );
}
