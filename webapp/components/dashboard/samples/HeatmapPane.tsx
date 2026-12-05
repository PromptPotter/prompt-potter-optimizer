import { useState } from "react";
import { Pane } from "@/components/ui";
import { fitnessStyle } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/poll";
import { openView } from "@/lib/state/workspace";
import { Roster } from "@/components/measurements/Roster";
import { SampleTrajectory, SampleTrajectoryMiniButton } from "./SampleTrajectory";

export function HeatmapPane() {
  const { dash } = useViewedDashboard();
  const [bankExpanded, setBankExpanded] = useState(false);

  return (
    <Pane>
      <div className="hs-heat-wrap box-full">
        {/* The row renders without a roster: `SampleTrajectoryMiniButton` reads `dash.rounds`. */}
        <div className="hs-controls-row">
          <Roster>
            {({ samples }) => (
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
          </Roster>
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
