// The run's own controls at the thumb: play, pause, one more round, and the moment it is shown at.

import { commands } from "@/lib/api";
import { RUN_PHASE_INFO, type ActivityDecision } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { fmtDateTime } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useCycleEvents } from "@/lib/hooks/useCycleEvents";
import { useRunControl } from "@/lib/hooks/useRunControl";
import { useFiles } from "@/lib/hooks/useFiles";
import { useTimeRay } from "@/lib/state/dashboard";
import { openDoc, setAt, useAt, useViewed } from "@/lib/state/workspace";
import { Button, FailureLine, Fold, IconPause, IconPlay, Rows, Said } from "@/components/ui";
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

// What the run is holding for the operator: its evidence, and the served answers as buttons.
function Decision({ address, decision: d }: { address: string; decision: ActivityDecision }) {
  const cmd = useCommand<string>("decision", address);
  return (
    <section className="transport-live" aria-label={d.title}>
      <b>{d.title}</b>
      <p>{d.lead}</p>
      <Rows items={d.facts.map((f) => ({ key: f.key, label: f.label, value: f.value ?? undefined, note: f.sub ?? f.detail }))} />
      {d.reasons.map((r) => <p key={r} className="quiet">{r}</p>)}
      <div className="acts">
        {d.actions.map((a) => (
          <Button key={a.label} variant={a.variant === "ghost" ? "default" : a.variant} disabled={cmd.pending !== null} onClick={() => void cmd.run(a.label, () => commands[a.kind]({ address, ...a.payload }))}>{a.label}</Button>
        ))}
      </div>
      <FailureLine failure={cmd.failure} />
    </section>
  );
}

export function Transport({ scene }: { scene: Scene }) {
  const at = useAt();
  const run = useRunControl();
  const address = useViewed()?.address ?? null;
  const files = useFiles(address);
  const { dash } = scene;
  const told = useCycleEvents(at === null && dash?.live ? address : null);
  const news = told.notices.at(-1);
  if (at !== null) return <footer className="transport"><Then at={at} /></footer>;
  if (!run) return null;
  const phase = dash?.run_phase;
  const tone = phase ? RUN_PHASE_INFO[phase].tone : null;
  const running = run.running;
  const may = files(running ? "pause" : "start-run");
  const more = !running && run.step && may;
  const say = run.failure?.message ?? (run.pausing ? run.pausingNote : null) ?? run.refusedNote ?? (running && told.status ? told.status.label.replaceAll("_", " ") : running ? (dash?.walk ? `Round ${dash.round}: ${dash.walk.cursor} of ${dash.walk.ids.length} examples in` : dash ? `Round ${dash.round}` : "") : (scene.cycle?.state.status.label ?? run.noneReason));
  const label = phase ? RUN_PHASE_INFO[phase].label : "Starting";
  return (
    <footer className="transport">
      {address && told.decision && <Decision address={address} decision={told.decision} />}
      {news && (
        <Fold title={<Said said={news} />} glance={told.notices.length > 1 ? `${told.notices.length - 1} more` : undefined}>
          {told.notices.toReversed().map((n) => <Said key={n.key} said={n} full />)}
        </Fold>
      )}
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
