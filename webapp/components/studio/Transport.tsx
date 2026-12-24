// The run's own controls at the thumb: play, pause, one more round, and the moment it is shown at.

import { RUN_PHASE_INFO } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { fmtDateTime } from "@/lib/format";
import { useRunControl } from "@/lib/hooks/useRunControl";
import { useFiles } from "@/lib/hooks/useFiles";
import { useTimeRay } from "@/lib/state/dashboard";
import { openDoc, setAt, useAt, useViewed } from "@/lib/state/workspace";
import { Button, IconPause, IconPlay } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";

function Then({ at }: { at: number }) {
  const { steps } = useTimeRay();
  const step = steps.findLast((s) => s.facts.offset <= at);
  return (
    <>
      <p className="transport-say">
        <b>As it stood{step ? ` at ${fmtDateTime(step.facts.ts)}` : " then"}</b>
        <br />
        {step?.facts.activity.label}
      </p>
      <Button variant="primary" onClick={() => setAt(null)}>Back to now</Button>
    </>
  );
}

export function Transport({ scene }: { scene: Scene }) {
  const at = useAt();
  const run = useRunControl();
  const files = useFiles(useViewed()?.address ?? null);
  const { dash } = scene;
  if (at !== null) return <footer className="transport"><Then at={at} /></footer>;
  if (!run) return null;
  const phase = dash?.run_phase;
  const tone = phase ? RUN_PHASE_INFO[phase].tone : null;
  const running = run.running;
  const may = files(running ? "pause" : "start-run");
  const more = !running && run.step && may;
  const say = run.failure?.message ?? (run.pausing ? run.pausingNote : null) ?? run.refusedNote ?? (running ? (dash?.walk ? `Round ${dash.round}: ${dash.walk.cursor} of ${dash.walk.ids.length} examples in` : dash ? `Round ${dash.round}` : "") : (scene.cycle?.state.status.label ?? run.noneReason));
  const label = phase ? RUN_PHASE_INFO[phase].label : "Starting";
  return (
    <footer className="transport">
      {run.action !== null && may && (
        <Button variant="icon" aria-label={run.label} disabled={run.pending || run.pausing} onClick={run.toggle}>
          {running ? <IconPause /> : <IconPlay />}
        </Button>
      )}
      <button type="button" className={cx("transport-say", run.failure && "is-wrong")} onClick={() => openDoc("limits")} aria-label="Limits and speed">
        <span role="status"><b className={tone === "live" ? "is-live" : undefined}>{label}</b> {say === label ? "" : say}</span>
      </button>
      {more && <Button disabled={run.pending} onClick={() => run.step?.(1)}>One more round</Button>}
      {running && dash?.skip_refusal === "" && dash.observed && files("skip-searchpoint") && <Button onClick={() => openDoc("limits")}>Speed</Button>}
    </footer>
  );
}
