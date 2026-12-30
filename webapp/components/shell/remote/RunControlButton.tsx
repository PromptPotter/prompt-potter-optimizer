import { ActButton } from "@/components/act/ActMenu";
import { FailureLine, Icon, Said } from "@/components/ui";
import { cx } from "@/lib/cx";
import type { CapDrafts } from "@/lib/hooks/useCapDrafts";
import { useRunControl } from "@/lib/hooks/useRunControl";

const PLAY_ICON = (
  <Icon size={13} viewBox="0 0 16 16">
    <path d="M5 3.2v9.6l8-4.8z" />
  </Icon>
);

const PAUSE_ICON = (
  <Icon size={13} viewBox="0 0 16 16">
    <rect x="4" y="3.2" width="3" height="9.6" rx="1" />
    <rect x="9" y="3.2" width="3" height="9.6" rx="1" />
  </Icon>
);

export function RunControlButton({ boxes }: { boxes: CapDrafts }) {
  const run = useRunControl(boxes.budget);
  if (!run) return null;
  const unread = !run.running && boxes.refused.length > 0;
  // How a last launch that never started ended (its hook drops it where the next act's refusal already says it).
  const refused = run.refusedNote ? <Said tone="warn" label={run.refusedNote} live /> : null;

  if (run.noneReason) {
    return (
      <div className="run-ctl" role="group" aria-label="Run control">
        <Said tone="warn" label={run.noneReason} live />
        <ActButton act={run.waiting?.acts[0]} subject={run.waiting?.job_id ?? null} />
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
        disabled={run.pending || unread}
        aria-label={run.label}
        title={
          run.action === "pause"
            ? "Pause at the next checkpoint, once cells in flight answer"
            : unread
              ? "A cap typed below is refused: correct it first"
              : (run.stopNote ??
                (run.action === "resume" ? "Resume the paused run" : "Start / resume the run"))
        }
      >
        {run.running ? PAUSE_ICON : PLAY_ICON}
      </button>
      {run.movesKey ? <Said tone="quiet" label={run.label} /> : null}
      {run.step ? (
        <button
          type="button"
          className="remote-btn remote-step"
          onClick={() => run.step?.(1)}
          disabled={run.pending || unread}
          aria-label="Run one round, then pause"
        >
          +1
        </button>
      ) : null}
      {refused}
      {run.endedNote ? <Said tone="quiet" label={run.endedNote} live /> : null}
      <FailureLine failure={run.failure} />
    </div>
  );
}
