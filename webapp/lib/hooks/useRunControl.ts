import { hopAddress } from "@/lib/address";
import { commands, read } from "@/lib/api";
import { useCommand, type CommandFailure } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { REFUSED_WITH_WORDS, type Budget, type MachineQueueEntry, type RunAdmission } from "@/lib/api/types";
import { refusalText, stopNote } from "@/lib/derivations";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { useViewed } from "@/lib/state/workspace";

interface RunControl {
  action: RunAdmission["offers"];
  running: boolean;
  pending: boolean;
  failure: CommandFailure | null;
  label: string;
  // The press pays on another key than the campaign filed: its label says which, and is shown.
  movesKey: boolean;
  noneReason: string | null;
  // The cycle's launch still in line; undefined where none is.
  waiting: MachineQueueEntry | undefined;
  // served: `dash.stop`, and how a last launch that never started ended (`refused_with`); null where none.
  stopNote: string | null;
  refusedNote: string | null;
  // How the run this control last launched ended, said beside it: one at its cap ends as it opens.
  endedNote: string | null;
  toggle: () => void;
  // Launch the cycle for *rounds* closed rounds, then pause it as `stepped`; null while it runs, and at a rounds cap
  // no typed one moves.
  step: ((rounds: number) => void) | null;
}

// *budget*: the caps typed beside the press, the campaign's from it.
export function useRunControl(budget: Budget = {}): RunControl | null {
  const { dash } = useViewedDashboard();
  const address = useViewed()?.address ?? null;
  const cmd = useCommand<"pause">("run-control", address);
  const launch = useLaunch<"start-run">("run-control", address);
  const queue = readyData(useRead(read("machine-status")))?.queue;
  const admission = dash?.admission;
  const action = admission?.offers ?? null;
  const stop = dash?.stop ?? null;
  const fill = dash?.caps.caps.find((cap) => cap.axis === "rounds")?.fill ?? null;
  const full = fill !== null && fill >= 1 && budget.rounds === undefined;

  if (!address) return null;

  // A paused cycle's worker has exited, so resume is a relaunch: the same branch as start.
  // Sent as served: a diverged cycle's relaunch forks (`RunAdmission.payload`).
  const start = (step_rounds: number | null) =>
    void launch.send("start-run", () =>
      commands["start-run"]({ address, ...admission?.payload, budget, step_rounds }),
    );
  const toggle = () => {
    if (action === "pause") void cmd.run("pause", () => commands["pause"]({ address }));
    else if (action !== null) start(null);
  };

  // A resume's job claims its cycle at its ask, so a refusal on its END line is the cycle's last
  // launch's, served to every tab and past a reload: as `refused_with`, history beside the offer it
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
    failure: cmd.failure ?? launchFailure,
    label: admission?.label ?? "",
    movesKey: admission?.payload.keys !== undefined,
    // No dashboard yet: a warming cycle's launch is already in flight.
    noneReason: admission === undefined ? "Starting up…" : refusalText(admission.refusal),
    waiting: queue?.find((q) => q.cycle && hopAddress(q.cycle) === address),
    stopNote: stopSaid,
    refusedNote,
    endedNote: launch.ended && launch.failure === null && action !== "pause" ? stopSaid : null,
    toggle,
    step: action === null || action === "pause" || full ? null : start,
  };
}
