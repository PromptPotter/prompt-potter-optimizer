// What the run cost and where it went; what holds it, and how fast it goes.

import { useEffect, useState } from "react";
import { commands } from "@/lib/api";
import { CAP_AXIS_INFO, LOOKAHEAD_WORDS, type Budget, type CapAxis, type CapReading, type SampleLookahead } from "@/lib/api/types";
import { fmtDuration } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useFiles } from "@/lib/hooks/useFiles";
import { capInput, parseCapIn, type Cap } from "@/lib/run-limits";
import { setViewState, useViewState } from "@/lib/state/view-state";
import { openDoc, setViewKeys } from "@/lib/state/workspace";
import { Button, Check, Copy, Dialog, FailureLine, Fold, Rows, Said, Segments } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { Doc, Part } from "./parts";

const KIND: Record<string, string> = { backend: "Answering the examples", optimizer: "Writing candidates", judge: "Judging answers", diagnostic: "Checking itself", bench: "The held-out grade" };
const INKS = ["var(--color-accent)", "var(--color-depth)", "var(--color-ink-quiet)", "var(--color-line)", "var(--color-ink)"];

const Meter = ({ of, label }: { of: number; label: string }) => (
  <div className="meter" role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={1} aria-valuenow={Math.min(of, 1)}><i style={{ transform: `scaleX(${Math.min(of, 1)})` }} /></div>
);

export function BillDoc({ scene, round }: { scene: Scene; round: number | null }) {
  const { dash } = scene;
  if (!dash) return null;
  const { spend_metered: spent, spend_by_round: by } = dash;
  const at = round === null ? -1 : by.rounds.indexOf(round);
  const kinds = Object.entries(spent.kinds).filter(([, k]) => k.sent || k.counted);
  const total = spent.billed_usd;
  const peak = Math.max(...by.rounds.map((_, i) => by.series.reduce((sum, s) => sum + s.billed_usd[i]!, 0)), 0);
  return (
    <Doc
      title={<><b className="big">{spent.billed_usd_text}</b> {dash.live ? "so far" : "in all"}</>}
      lead={
        <>
          {spent.replay_line && <p>{spent.replay_line}</p>}
          <p className="quiet">{spent.billed_beside_incurred}</p>
        </>
      }
    >
      <Part title="Where it went">
        <div className="bill" aria-hidden="true">{total > 0 && kinds.map(([k, v], i) => <i key={k} style={{ width: `${(v.billed_usd / total) * 100}%`, background: INKS[i % INKS.length] }} />)}</div>
        <Rows items={kinds.map(([k, v], i) => ({ key: k, mark: <i className="swatch" style={{ background: INKS[i % INKS.length] }} />, label: KIND[k] ?? k.replaceAll("_", " "), value: v.billed_usd_text, note: `${v.tokens.toLocaleString()} tokens${v.counted ? "" : " · outside the run's budget"}` }))} />
      </Part>
      {by.empty ? <p className="quiet">{by.empty}</p> : (
        <Part title={at >= 0 ? `Round ${round}` : "Round by round"}>
          {at >= 0 && <p><b>{by.readings[at]}</b></p>}
          <ul className="rows">
            {by.rounds.map((r, i) => (
              <li key={r} className={i === at ? "row is-on" : "row"}>
                <button type="button" className="row-in" aria-label={by.readings[i]} onClick={() => { setViewKeys({ round: r }); openDoc("bill", String(r)); }}>
                  <span className="row-mark">{r}</span>
                  <span className="bill">{peak > 0 && by.series.map((s, j) => <i key={s.label} style={{ width: `${(s.billed_usd[i]! / peak) * 100}%`, background: INKS[j % INKS.length] }} />)}</span>
                  <span className="row-value">{by.readings[i]?.split(" · ")[0]}</span>
                </button>
              </li>
            ))}
          </ul>
        </Part>
      )}
      <Part title="How far it may go">
        <Caps caps={dash.caps.caps} />
        <Button onClick={() => openDoc("limits")}>Change the limits</Button>
      </Part>
      <Fold title="How this is counted"><p>{spent.buckets_line}</p><p>{dash.metered_line}</p><Copy data={spent}>Copy the bill</Copy></Fold>
    </Doc>
  );
}

function Caps({ caps }: { caps: CapReading[] }) {
  const line = (c: CapReading, key: string) => c.lines.find((l) => l.key === key)?.label;
  return (
    <Rows
      items={caps.map((c) => ({
        key: c.axis,
        label: CAP_AXIS_INFO[c.axis].title,
        value: line(c, "cap") ?? "no limit",
        note: <>{line(c, "used")}{c.fill !== null && <Meter of={c.fill} label={`${CAP_AXIS_INFO[c.axis].title} used`} />}</>,
      }))}
    />
  );
}

const draftsOf = (caps: CapReading[]) => Object.fromEntries(caps.map((c) => [c.axis, c.armed === null ? "" : String(c.armed / CAP_AXIS_INFO[c.axis].scale)])) as Record<CapAxis, string>;

function LimitsForm({ scene, caps, overshoot }: { scene: Scene; caps: CapReading[]; overshoot: boolean }) {
  const { address } = scene;
  const files = useFiles(address);
  const may = files("set-limits");
  const cmd = useCommand<"set-limits">("run-limits", address);
  const [drafts, setDrafts] = useState(() => draftsOf(caps));
  const [asking, setAsking] = useState(false);
  // Another run, or a cap that moved, seeds the form anew: it never writes one run's limits onto another.
  const key = `${address}|${caps.map((c) => c.armed).join("|")}`;
  const [seen, setSeen] = useState(key);
  if (key !== seen) {
    setSeen(key);
    setDrafts(draftsOf(caps));
    setAsking(false);
  }
  const [note, setNote] = useState<{ at: string; text: string } | null>(null);
  const typed = {} as Record<CapAxis, Cap>;
  const next: Budget = {};
  // Only a changed axis is named: one left alone stays as it stands.
  for (const c of caps) {
    const parsed = (typed[c.axis] = parseCapIn(drafts[c.axis], CAP_AXIS_INFO[c.axis]));
    if ("value" in parsed && parsed.value !== c.armed) next[c.axis] = parsed.value;
  }
  // One refused field holds the send: the rest going through would read as the whole edit taking.
  const refused = caps.some((c) => "refused" in typed[c.axis]);
  const changed = !refused && Object.keys(next).length > 0;
  const halts = caps.some((c) => next[c.axis] === 0);
  const pending = cmd.pending !== null;
  const send = async (change: { budget?: Budget; overshoot?: boolean }, text: string) => {
    setAsking(false);
    setNote(null);
    const r = await cmd.run("set-limits", () => commands["set-limits"]({ address, ...change }));
    if (r.ok) setNote({ at: address, text });
  };
  const apply = () => void send({ budget: next }, halts ? "Set. The run stops after this round." : "Set. It holds from the next round.");
  const lift = (axis: CapAxis) => {
    const budget: Budget = {};
    budget[axis] = "unbounded";
    void send({ budget }, "Lifted from the next round. The other limits still hold.");
  };
  if (!may) return <><Caps caps={caps} /><p className="quiet">{files.refusal("set-limits")?.label}</p></>;
  return (
    <form className="form" onSubmit={(e) => { e.preventDefault(); if (changed) (halts ? setAsking(true) : apply()); }}>
      {caps.map((c) => {
        const info = CAP_AXIS_INFO[c.axis];
        const line = (k: string) => c.lines.find((l) => l.key === k)?.label;
        return (
          <div key={c.axis} className="field">
            <label htmlFor={`cap-${c.axis}`}>{info.title}, in {info.unit}</label>
            <div className="field-row">
              <input
                id={`cap-${c.axis}`}
                {...capInput(info)}
                value={drafts[c.axis]}
                aria-invalid={"refused" in typed[c.axis] || undefined}
                disabled={pending}
                placeholder={draftsOf(caps)[c.axis] || "no limit"}
                onChange={(e) => { const v = e.target.value; setDrafts((d) => ({ ...d, [c.axis]: v })); setNote(null); cmd.clear(); }}
              />
              {c.armed !== null && <Button disabled={pending} onClick={() => lift(c.axis)} aria-label={`Lift ${info.title.toLowerCase()}`}>No limit</Button>}
            </div>
            <small>{[line("used"), line("book"), line("clamp")].filter(Boolean).join(" · ")}</small>
            {c.fill !== null && <Meter of={c.fill} label={`${info.title} used`} />}
          </div>
        );
      })}
      <Button variant="primary" type="submit" disabled={pending || !changed}>{pending ? "Setting…" : "Set the limits"}</Button>
      {note?.at === address && <p role="status">{note.text}</p>}
      <Fold title="How tightly a call is held against the budget" glance={overshoot ? "at its mean price" : "at its worst price"}>
        <Check checked={overshoot} disabled={pending} onChange={() => void send({ overshoot: !overshoot }, overshoot ? "Every call holds its worst case again." : "A call holds its step's mean price once one was billed.")}>Hold each call at its step&apos;s mean price: more run at once, and the last few may go slightly over</Check>
        {scene.dash?.overshot?.said && <p>{scene.dash.overshot.said.label}</p>}
      </Fold>
      <FailureLine failure={cmd.failure} />
      <Dialog open={asking} title="Stop this run?" onClose={() => setAsking(false)} footer={<><Button onClick={() => setAsking(false)}>Keep it going</Button><Button variant="danger" onClick={apply}>Set 0 and stop</Button></>}>
        <p>A limit of 0 stops the run once this round is done. Everything measured stays, and you can go on later by raising the limit.</p>
      </Dialog>
    </form>
  );
}

function Speed({ scene, la }: { scene: Scene; la: SampleLookahead }) {
  const { address, dash } = scene;
  const cmd = useCommand<"skip" | "sample-lookahead">("remote-control", address);
  const files = useFiles(address);
  const before = useViewState(address, "beforeMaxSpeed");
  const { max_speed: max, pressed, abreast } = la;
  // Full speed off goes back to the last one short of it, whichever door set it.
  useEffect(() => {
    if (!max) setViewState(address, { beforeMaxSpeed: { cells: pressed, abreast } });
  }, [address, max, pressed, abreast]);
  const pending = cmd.pending !== null;
  const arm = (cells: SampleLookahead["pressed"], at: SampleLookahead["abreast"], auto: boolean) => void cmd.run("sample-lookahead", () => commands["set-sample-lookahead"]({ address, cells, abreast: at, auto }));
  const held = dash?.backpressure ?? null;
  const observed = dash?.observed ?? null;
  return (
    <>
      <p>{la.flight}</p>
      {la.scoring_now && <p className="quiet">{la.in_flight} answers are being waited for, {la.allowed} may be, {la.most} at most.</p>}
      {la.shallow && <p>{la.shallow}</p>}
      {dash?.held_call && <Said said={dash.held_call} full />}
      {la.affordable && <p>{la.affordable}</p>}
      {held && <p>{held.detail} {held.held_for_s === null ? "It answers again." : `It has held back for ${fmtDuration(held.held_for_s)}${held.resumes_in_s ? `; the next is sent in ${fmtDuration(held.resumes_in_s)}` : ""}.`}</p>}
      {files("set-sample-lookahead") && (
        <>
          <div className="field"><span>Examples asked at once, for each candidate</span>
            <Segments label="Examples asked at once" value={String(pressed)} options={la.depths.map((d) => ({ value: String(d.cells), label: d.label, disabled: pending || max || !d.pickable }))} onChange={(v) => { const d = la.depths.find((x) => String(x.cells) === v); if (d && d.cells !== pressed) arm(d.cells, abreast, la.auto); }} />
          </div>
          <div className="field"><span>Candidates asked together</span>
            <Segments label="Candidates asked together" value={String(abreast)} options={la.abreasts.map((s) => ({ value: String(s.abreast), label: s.label, disabled: pending || max || !s.pickable }))} onChange={(v) => { const s = la.abreasts.find((x) => String(x.abreast) === v); if (s && s.abreast !== abreast) arm(pressed, s.abreast, la.auto); }} />
          </div>
          <Check checked={max} disabled={pending || !la.depths.some((d) => d.cells === "max" && d.pickable)} onChange={() => (max ? arm(before?.cells ?? 1, before?.abreast ?? 1, la.auto) : arm("max", "all", la.auto))}>{LOOKAHEAD_WORDS.max_speed}</Check>
          <Check checked={la.auto} disabled={pending || la.auto_refusal !== null} onChange={() => arm(pressed, abreast, !la.auto)}>Keep this for every round{la.auto_refusal ? ` (${LOOKAHEAD_WORDS[la.auto_refusal]})` : ""}</Check>
          <p className="quiet">Asking ahead is quicker and can cost a few answers the race would not have needed.</p>
        </>
      )}
      {la.scope && <p className="quiet">{la.scope}</p>}
      {dash?.skip_refusal === "" && observed && files("skip-searchpoint") && (
        <div className="acts">
          <Button disabled={pending} onClick={() => void cmd.run("skip", () => commands["skip-searchpoint"]({ address, candidate_id: observed.key }))}>Skip the rest of {observed.label}</Button>
          <small className="quiet">Its score so far stands, and the run goes on.</small>
        </div>
      )}
      <FailureLine failure={cmd.failure} />
    </>
  );
}

export function LimitsDoc({ scene }: { scene: Scene }) {
  const { dash } = scene;
  if (!dash) return null;
  return (
    <Doc title="How far it may go, and how fast" lead={dash.caps.said && <p>{dash.caps.said}</p>}>
      {dash.live && <Part title="Speed"><Speed scene={scene} la={dash.lookahead} /></Part>}
      <Part title="Limits"><LimitsForm scene={scene} caps={dash.caps.caps} overshoot={dash.run_limits.overshoot} /></Part>
      {!dash.live && <Fold title="Speed of the next rounds"><Speed scene={scene} la={dash.lookahead} /></Fold>}
      {dash.run_limits.optimizer.length > 0 && <Fold title="Limits the optimizer sets itself"><Rows items={dash.run_limits.optimizer.map((l) => ({ key: `${l.node}.${l.knob}`, label: l.label, value: l.value, note: l.node }))} /></Fold>}
    </Doc>
  );
}
