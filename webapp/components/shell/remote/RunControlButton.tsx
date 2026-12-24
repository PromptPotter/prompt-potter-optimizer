import { FailureLine, Said } from "@/components/ui";
import { cx } from "@/lib/cx";
import { useRunControl } from "@/lib/hooks/useRunControl";

const PLAY_ICON = (
  <svg viewBox="0 0 16 16" width="13" height="13" aria-hidden="true">
    <path d="M5 3.2v9.6l8-4.8z" fill="currentColor" />
  </svg>
);

const PAUSE_ICON = (
  <svg viewBox="0 0 16 16" width="13" height="13" fill="currentColor" aria-hidden="true">
    <rect x="4" y="3.2" width="3" height="9.6" rx="1" />
    <rect x="9" y="3.2" width="3" height="9.6" rx="1" />
  </svg>
);

export function RunControlButton() {
  const run = useRunControl();
  if (!run) return null;
  // How the last claim ended (its hook drops it where the next act's refusal already says it).
  const refused = run.refusedNote ? <Said tone="warn" label={run.refusedNote} live /> : null;

  if (run.noneReason) {
    return (
      <div className="run-ctl" role="group" aria-label="Run control">
        <Said tone="warn" label={run.noneReason} live />
        {refused}
      </div>
    );
  }

  return (
    <div className="run-ctl" role="group" aria-label="Run control">
      <button
        type="button"
        className={cx("remote-btn", run.running ? "remote-pause" : "remote-play")}
        onClick={run.toggle}
        disabled={run.pending}
        aria-label={run.label}
        title={
          run.action === "pause"
            ? "Pause at the next checkpoint, once cells in flight answer"
            : (run.stopNote ??
              (run.action === "resume" ? "Resume the paused run" : "Start / resume the run"))
        }
      >
        {run.running ? PAUSE_ICON : PLAY_ICON}
      </button>
      {run.step ? (
        <button
          type="button"
          className="remote-btn remote-step"
          onClick={() => run.step?.(1)}
          disabled={run.pending}
          aria-label="Run one round, then pause"
        >
          +1
        </button>
      ) : null}
      {run.pausing && run.running ? (
        <Said tone="warn" label={run.pausingNote} live />
      ) : null}
      {refused}
      {run.endedNote ? <Said tone="quiet" label={run.endedNote} live /> : null}
      <FailureLine failure={run.failure} />
    </div>
  );
}
