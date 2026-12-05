import { useState } from "react";
import { Pane } from "@/components/ui";
import { fitnessStyle } from "@/lib/derivations";
import { useCells } from "@/lib/hooks/useCells";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { useViewedDashboard } from "@/lib/state/poll";
import { openView } from "@/lib/state/workspace";
import { RosterNote } from "@/components/measurements/RosterNote";
import { SampleTrajectory, SampleTrajectoryMiniButton } from "./SampleTrajectory";

// Over an L4 campaign too: where no roster is served, the roster's own note says why.
export function HeatmapPane() {
  const { read } = useCells({});
  const samples = shownData(read)?.samples ?? [];
  const { dash } = useViewedDashboard();
  const [bankExpanded, setBankExpanded] = useState(false);
  const rosterShown = failureOf(read) === null && samples.length > 0;

  return (
    <Pane>
      <div className="hs-heat-wrap box-full">
        {/* The row renders without a roster: `SampleTrajectoryMiniButton` reads `dash.rounds`. */}
        <div className="hs-controls-row">
          {!rosterShown ? (
            <RosterNote />
          ) : (
            <button
              type="button"
              className="hs-mini-btn resizable"
              onClick={() => openView("samples")}
              aria-label="Open the Samples leaderboard"
            >
              <span className="hs-mini-tiles" aria-hidden="true">
                {samples.map((it) => {
                  const mean = it.mean_fitness ?? null;
                  return (
                    <span
                      key={it.position}
                      className="hs-mini-cell"
                      style={mean == null ? undefined : fitnessStyle(mean)}
                    />
                  );
                })}
              </span>
            </button>
          )}
          <SampleTrajectoryMiniButton
            expanded={bankExpanded}
            rounds={dash?.rounds ?? []}
            columns={dash?.sample_coverage.first_measured ?? []}
            onToggle={() => setBankExpanded((e) => !e)}
          />
        </div>
        {bankExpanded && (
          <SampleTrajectory
            rounds={dash?.rounds ?? []}
            columns={dash?.sample_coverage.first_measured ?? []}
          />
        )}
      </div>
    </Pane>
  );
}
