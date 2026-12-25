import { useState } from "react";
import { commands } from "@/lib/api";
import { useCommand, type CommandFailure } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { REFUSED_WITH_WORDS, type RunAdmission } from "@/lib/api/types";
import { phaseWalks, refusalText, stopNote } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";

interface RunControl {
  action: RunAdmission["offers"];
  running: boolean;
  pending: boolean;
  // Pause clicked, `paused` not yet declared: the runner finishes the current sample first.
  pausing: boolean;
  pausingNote: string;
  failure: CommandFailure | null;
  label: string;
  noneReason: string | null;
  // served: `dash.stop`, and how the cycle's last claim ended (`refused_with`); null where none.
  stopNote: string | null;
  refusedNote: string | null;
  // How the run this control last launched ended, said beside it: one at its cap ends as it opens.
  endedNote: string | null;
  toggle: () => void;
  // Launch the cycle for *rounds* closed rounds, then pause it as `stepped`; null while it runs.
  step: ((rounds: number) => void) | null;
}

export function useRunControl(): RunControl | null {
  const { dash } = useViewedDashboard();
  const address = useViewed()?.address ?? null;
  const cmd = useCommand<"pause">("run-control", address);
  const launch = useLaunch<"start-run">("run-control", address);
  // The address a pause was pressed on: its note is that cycle's alone.
  const [pausedAt, setPausedAt] = useState<string | null>(null);

  const runPhase = dash?.run_phase;
  const admission = dash?.admission;
  const action = admission?.offers ?? null;
  const stop = dash?.stop ?? null;

  const [prevRunPhase, setPrevRunPhase] = useState(runPhase);
  if (runPhase !== prevRunPhase) {
    setPrevRunPhase(runPhase);
    if (!phaseWalks(runPhase)) setPausedAt(null);
  }

  if (!address) return null;

  const toggle = () => {
    if (action === null) return;
    if (action === "pause") {
      setPausedAt(address);
      void cmd.run("pause", () => commands["pause"]({ address }));
      return;
    }
    // A paused cycle's worker has exited, so resume is a relaunch: the same branch as start.
    // Sent as served: a diverged cycle's relaunch forks (`RunAdmission.payload`).
    void launch.send("start-run", () =>
      commands["start-run"]({ address, ...admission?.payload }),
    );
  };

  const step = (rounds: number) =>
    void launch.send("start-run", () =>
      commands["start-run"]({
        address,
        ...admission?.payload,
        step_rounds: rounds,
      }),
    );

  // A resume's job claims its cycle at its ask, so a refusal on its END line is the cycle's last
  // claim's, served to every tab and past a reload: as `refused_with`, history beside the offer it
  // never withholds, or, where the offer's own refusal says the same, by that refusal alone.
  const refused = admission?.refused_with ?? null;
  const refusedNote =
    refused === null ? null : `${REFUSED_WITH_WORDS.refused_with}: ${refusalText(refused)}`;
  const servedEnd = refused ?? admission?.refusal ?? null;
  const stopSaid = stop ? stopNote(stop, admission?.stop_acts ?? []) : null;
  const launchFailure = launch.endedRefused && servedEnd !== null ? null : launch.failure;

  return {
    action,
    running: action === "pause",
    pending: cmd.pending !== null || launch.sending !== null,
    // A refused pause retires the note, or it promises a wait that never ends.
    pausing: pausedAt === address && cmd.failure === null,
    pausingNote: dash?.pausing_note ?? "",
    failure: cmd.failure ?? launchFailure,
    label: admission?.label ?? "",
    // No dashboard yet: a warming cycle's launch is already in flight.
    noneReason: admission === undefined ? "Starting up…" : refusalText(admission.refusal),
    stopNote: stopSaid,
    refusedNote,
    endedNote: launch.ended && launch.failure === null && action !== "pause" ? stopSaid : null,
    toggle,
    step: action === null || action === "pause" ? null : step,
  };
}
