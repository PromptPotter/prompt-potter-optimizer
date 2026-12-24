import { Button, FailureLine, Said } from "@/components/ui";
import { useRunControl } from "@/lib/hooks/useRunControl";
import { useViewedDashboard } from "@/lib/state/dashboard";

// The one verb a run takes as it stands, in the bar; what its last press came to stands beside it.
export function RunControlButton() {
  const run = useRunControl();
  const begun = (useViewedDashboard().dash?.line.length ?? 1) > 0;
  if (!run) return null;
  // How the last claim ended (its hook drops it where the next act's refusal already says it).
  const refused = run.refusedNote ? <Said tone="warn" label={run.refusedNote} live /> : null;
  if (run.noneReason) return <span className="run-ctl">{refused ?? <Said tone="quiet" label={run.noneReason} live />}</span>;
  return (
    <span className="run-ctl" role="group" aria-label="Run control">
      <Button
        className="bar-act"
        onClick={run.toggle}
        disabled={run.pending}
        aria-label={run.label}
        title={run.action === "pause" ? "Pause once the answers now out are in" : (run.stopNote ?? undefined)}
      >
        {run.action === "pause" ? "Pause" : begun ? "Go on" : "Start"}
      </Button>
      {run.pausing && run.running && <Said tone="warn" label={run.pausingNote} live />}
      {refused}
      {run.endedNote && <Said tone="quiet" label={run.endedNote} live />}
      <FailureLine failure={run.failure} />
    </span>
  );
}
