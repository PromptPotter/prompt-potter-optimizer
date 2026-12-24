// Runs and candidates beside one another: their strips on one axis, the server's answer to which is better,
// and what the pieces of that answer are.

import { useState } from "react";
import { commands } from "@/lib/api";
import { ABORT_LENS_LABELS, COST_ABSENCE_WORDS, RANK_MOVE_INFO, STOP_REASON_INFO, THETA_CAVEAT_INFO, type BrowserKind, type CampaignAnswer, type CommandPayloads, type Evidence, type HeadToHead, type LaunchAnswer, type LensFork, type ServedDashboard } from "@/lib/api/types";
import { wordRows } from "@/lib/api/words";
import type { Pin } from "@/lib/address";
import { candidatesOf, readPaired, refusalText } from "@/lib/derivations";
import { fmtDuration, fmtPValue } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import type { EvidenceAsk } from "@/lib/hooks/useEvidence";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { useLeaderEvidence, type RosterEntry } from "@/lib/hooks/useLeaderEvidence";
import { useFiles } from "@/lib/hooks/useFiles";
import { failureOf, readyData } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { useViewedLineage } from "@/lib/state/lineage";
import type { ReadFailure } from "@/lib/read-cache";
import { lensOf, sampleList } from "@/lib/state/scoring-mask";
import { navigate, openDoc, pin, setViewKeys, useKeys, useViewed } from "@/lib/state/workspace";
import { Button, Check, CommitInput, FailureLine, Fold, ReadState, Rows, Said, Select } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";
import { Doc, Pair, Part, Span, level } from "./parts";

const FIRST: EvidenceAsk = { config: true };
const EXPR = "expr:";

// ---- what the server offers next: each command as served, its price in the words above it

type Act = CampaignAnswer["next_acts"][number];

function Start({ campaign, kind, press }: { campaign: string | null; kind: BrowserKind; press: Act["press"] }) {
  const launch = useLaunch<BrowserKind>("campaign-answer", campaign, (cycle) => navigate({ cycle }, { resume: true }));
  const post = commands[kind] as (body: unknown) => Promise<LaunchAnswer>;
  const label = kind === "start-run" ? "Go on with this run" : `Start ${(press as CommandPayloads["mint-campaign"]).roots?.map((r) => r?.label).join(", ") ?? "it"}`;
  const asked = launch.following !== null && launch.launch.stage !== "ended";
  return (
    <>
      {asked ? <p role="status">{launch.said ?? `Asked: ${label}`}</p> : <Button variant="primary" disabled={launch.sending !== null} onClick={() => void launch.send(kind, () => post(press))}>{label}</Button>}
      <FailureLine failure={launch.failure} />
    </>
  );
}

function Grade({ campaign, press }: { campaign: string | null; press: CommandPayloads["held-out"] }) {
  const cmd = useCommand<"held-out">("campaign-answer", campaign);
  const [graded, setGraded] = useState(false);
  return (
    <>
      {graded || cmd.pending !== null ? <p role="status">{graded ? "Graded on the held-out examples." : "Grading on the held-out examples…"}</p> : <Button variant="primary" onClick={() => void cmd.run("held-out", () => commands["held-out"](press), () => setGraded(true))}>Grade on the held-out examples</Button>}
      <FailureLine failure={cmd.failure} />
    </>
  );
}

export function Answer({ answer }: { answer: CampaignAnswer }) {
  return (
    <>
      {answer.said.split("\n").map((line) => <p key={line}>{line}</p>)}
      <div className="acts">
        {answer.next_acts.map(({ kind, press }) => {
          if (kind === null) return null;
          const key = `${answer.campaign} ${JSON.stringify(press)}`;
          return kind === "held-out" ? <Grade key={key} campaign={answer.campaign} press={press as CommandPayloads["held-out"]} /> : <Start key={key} campaign={answer.campaign} kind={kind as BrowserKind} press={press} />;
        })}
      </div>
    </>
  );
}

// ---- the head-to-head of whole runs

function Heads({ h2h }: { h2h: HeadToHead }) {
  return (
    <Part title={h2h.verdict_line.label}>
      {h2h.verdict_line.sub && <p>{h2h.verdict_line.sub}</p>}
      {h2h.answer && <Answer answer={h2h.answer} />}
      {h2h.refused_roots.map((r) => <p key={r.label} className="note-failure">{r.said.label}: {refusalText(r.refusal)}</p>)}
      {h2h.rows.map((r) => {
        const s = r.bench.selected;
        const held = s?.[s.headline] ?? null;
        const lift = r.bench.state === "read" ? readPaired(r.bench.vs_origin) : null;
        const failed = r.status.stop_reason !== null && STOP_REASON_INFO[r.status.stop_reason].outcome === "failed" ? STOP_REASON_INFO[r.status.stop_reason].label : null;
        const per = r.bench.cost.absent !== null ? COST_ABSENCE_WORDS[r.bench.cost.absent] : r.bench.lift_per_usd_text ? `${r.bench.lift_per_usd_text} per $` : null;
        return (
          <div key={r.subject} className="part">
            <p>
              <b>{r.root_name ?? r.optimizer}</b>{" "}
              {held ? <>scores <b>{held.point}</b> ({held.band}) on {s!.n} held-out examples with {s!.arm.label}.</> : (r.bench_said.detail ?? r.bench_said.label)}
              {failed && <span className="is-wrong"> {failed}</span>}
            </p>
            {lift?.read ? <><p>Against its own start: <b>{lift.lift.estimate.text}</b></p><Span lift={lift.lift} /></> : held && r.bench.state !== "read" ? <p className="quiet">{r.bench_said.value}</p> : null}
            <p className="quiet">
              {[r.spend_metered?.billed_usd_text, per, r.worked_s === null ? null : fmtDuration(r.worked_s), r.calls === null ? null : `${r.calls} calls`, r.elects_on ? `picks its best on ${r.elects_on}` : null, r.swapped_in.length > 0 ? `swapped in ${r.swapped_in.join(", ")}` : null].filter(Boolean).join(" · ")}
            </p>
          </div>
        );
      })}
      {h2h.contrasts.length > 0 && (
        <Fold title="Each pair of runs, example by example">
          <div className="grid-scroll">
            <table className="table">
              <thead><tr><th>From</th><th>To</th><th>Difference</th><th>Examples</th><th>p, corrected</th><th>q</th></tr></thead>
              <tbody>
                {h2h.contrasts.map((c, i) => (
                  <tr key={i}>
                    <td>{c.a.optimizer} ×{c.a.replicates.length}</td>
                    <td>{c.b.optimizer} ×{c.b.replicates.length}</td>
                    <td>{c.lift ? c.lift.estimate.text : "under two examples"}</td>
                    <td>{Object.keys(c.differences).length}</td>
                    <td>{fmtPValue(c.lift?.family?.p_adjusted ?? null)}</td>
                    <td>{fmtPValue(c.q_value)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Fold>
      )}
      {h2h.notes.map((n) => <p key={n} className="quiet">{n}</p>)}
    </Part>
  );
}

// ---- scoring it another way

// Another criterion or fewer examples laid over what was measured; nothing is asked anew.
export function Mask({ lens, samples, failure, example, onApply }: { lens: string | null; samples: string; failure?: ReadFailure | null; example?: string | undefined; onApply: (mask: { lens: string | null; samples: number[] | null }) => void }) {
  return (
    <div className="form">
      <div className="field">
        <span>Score it as</span>
        <CommitInput value={lens ?? ""} aria-label="Score it as" placeholder={example ?? "evaluator:name=expression"} aria-invalid={failure?.kind === "invalid" || undefined} onCommit={(t) => onApply({ lens: t.trim() || null, samples: sampleList(samples) ?? null })} />
        <small>A formula over the measured parts. The elections of this run are decided again by it.</small>
      </div>
      <div className="field">
        <span>On these examples only</span>
        <CommitInput value={samples} aria-label="On these examples only" placeholder="3,7,11" validate={(t) => sampleList(t) !== undefined} onCommit={(t) => onApply({ lens, samples: sampleList(t) ?? null })} />
        <small>Blank is every example it answered.</small>
      </div>
      <FailureLine failure={failure ?? null} />
      {(lens !== null || samples !== "") && <Button onClick={() => onApply({ lens: null, samples: null })}>Back to how it was scored</Button>}
    </div>
  );
}

// Going on for real where the what-if parts from the record: the served press, posted as served.
function ForkUnder({ address, fork, live }: { address: string; fork: LensFork; live: boolean }) {
  const { press } = fork;
  const launch = useLaunch<"apply-scenario">("apply-scenario", `${address} ${JSON.stringify(press?.start.config_overrides.evaluator ?? null)}`, (cycle) => navigate({ cycle }, { resume: true }));
  const may = useFiles(address)("fork-cycle");
  return (
    <>
      <p><Said said={fork.lede} full /></p>
      {press && may && (
        <Button disabled={launch.sending !== null || launch.waiting} onClick={() => void launch.send("apply-scenario", () => commands["fork-cycle"](press))}>
          {live ? `Stop, and go on this way from round ${fork.round}` : `Go on this way from round ${fork.round}`}
        </Button>
      )}
      <FailureLine failure={launch.failure} />
    </>
  );
}

// The whole run under another criterion, the address carrying it: who would lead, and where the search would have turned.
function RunMask({ scene, dash }: { scene: Scene; dash: ServedDashboard }) {
  const keys = useKeys();
  const { answered, treeRead } = useViewedLineage();
  const served = { fitness: dash.graded_parts?.fitness ?? null, composite: dash.graded_parts?.composite ?? null, formula: dash.composite_formula };
  const example = served.composite && served.fitness ? `evaluator:${served.composite}=${served.fitness} * (1 - 0.1 * degraded)` : undefined;
  const deep = answered ? scene.cycle?.facts.deep : null;
  const asked = keys.lens !== null || keys.samples !== null;
  return (
    <Fold title="What if it had been scored differently" glance={keys.lens ?? (keys.samples ? `${keys.samples.length} examples` : "as it was scored")} open={asked}>
      {served.formula && <p className="mono">{served.formula}</p>}
      <Mask lens={keys.lens} samples={(keys.samples ?? []).join(",")} failure={keys.lens === null ? null : failureOf(treeRead)} example={example} onApply={(m) => setViewKeys({ lens: lensOf(m.lens ?? "", served), samples: m.samples })} />
      {wordRows(ABORT_LENS_LABELS).map(([lens, label]) => <Check key={lens} checked={keys.lens === lens} onChange={(on) => setViewKeys({ lens: on ? lens : null })}>{label}</Check>)}
      {asked && deep?.lens_shift && <p><Said said={deep.lens_shift.top} full /> {deep.lens_shift.moves.map((m) => `${m.label} ${m.value ?? ""}`).join(" · ")}</p>}
      {asked && deep?.lens_criterion && scene.cycle && (
        <Rows
          items={candidatesOf(scene.cycle).map((c) => ({
            key: c.address,
            mark: c.facts.lens_rank_move ? RANK_MOVE_INFO[c.facts.lens_rank_move].glyph : "",
            label: c.facts.reading.arm.label,
            value: c.facts.lens_value_text ?? "?",
            note: `was ${c.facts.reading.own?.composite?.point ?? "?"}`,
          }))}
        />
      )}
      {asked && deep?.lens_fork && <ForkUnder address={scene.address} fork={deep.lens_fork} live={dash.live} />}
    </Fold>
  );
}

// ---- one subject of the comparison

function Entry({ entry, evidence, invalid, first }: { entry: RosterEntry; evidence: Evidence | null; invalid: ReadFailure | null; first: boolean }) {
  const { byAddress } = useRegistry();
  const { pin: p, subject } = entry;
  const run = byAddress.get(p.address);
  const s = evidence?.subjects.find((x) => x.key === subject);
  const line = run?.entry_kind === "campaign" ? run.facts.live_cycle : null;
  return (
    <li className="run is-entry">
      <button type="button" className="run-in" onClick={() => navigate(line ? { cycle: line } : { cycle: p.address.split("/r")[0]! })}>
        <b>{(line && run?.label) ?? s?.label ?? p.address}{first ? " (the start)" : ""}</b>
        <span className="num">{s ? level(s.estimate) : ""}</span>
        <small>{entry.refused ?? [s?.estimate?.band, s?.n_cells ? `${s.n_cells} examples` : null, s?.comparable === false ? s.comparable_note : null, s?.scenario?.label].filter(Boolean).join(" · ")}</small>
      </button>
      {entry.pinned && (
        <div className="run-foot">
          <Fold title="Score it differently"><Mask lens={p.lens} samples={(p.samples ?? []).join(",")} failure={invalid} onApply={(m) => pin({ address: p.address, lens: lensOf(m.lens ?? "", null), samples: m.samples } satisfies Pin, p)} /></Fold>
          <Button variant="plain" onClick={() => pin(p)}>Take away</Button>
        </div>
      )}
    </li>
  );
}

// ---- the deeper pieces

function Metric({ evidence, ask, invalid, onAsk }: { evidence: Evidence; ask: EvidenceAsk; invalid: ReadFailure | null; onAsk: (patch: Partial<EvidenceAsk>) => void }) {
  const { spec, catalogue, namespace } = evidence.metric;
  const metric = ask.metric ?? "";
  const own = metric.startsWith(EXPR);
  const custom = own ? metric : EXPR + spec.expression;
  return (
    <>
      <div className="field">
        <span>Compare by</span>
        <Select aria-label="Compare by" value={own ? custom : spec.key} options={[...catalogue.map((m) => ({ value: m.key, label: m.label })), { value: custom, label: "A formula of my own" }]} onChange={(m) => onAsk({ metric: m })} />
        <small>{spec.description}{spec.higher_is_better === null ? " Whether more is better here is yours to know." : ""}</small>
      </div>
      {own && (
        <div className="field">
          <span>The formula</span>
          <CommitInput value={metric.slice(EXPR.length)} aria-label="The formula" placeholder="lift / latency" validate={(v) => v.trim() !== ""} onCommit={(v) => onAsk({ metric: EXPR + v.trim() })} />
          <small>It can use {namespace.join(", ")}.</small>
        </div>
      )}
      <FailureLine failure={invalid} />
    </>
  );
}

function Grid({ evidence, onAsk }: { evidence: Evidence; onAsk: (patch: Partial<EvidenceAsk>) => void }) {
  const { factors, grid } = evidence;
  const [row, setRow] = useState(factors[0]?.key ?? "");
  const [col, setCol] = useState(factors[1]?.key ?? "");
  if (factors.length === 0) return <p className="quiet">Nothing differs between them but chance.</p>;
  const options = factors.map((f) => ({ value: f.key, label: `${f.key}${f.confounded_with.length > 0 ? " (moves with another)" : ""}` }));
  const by = factors.find((f) => f.key === row);
  const cols = [...new Set(grid?.cells.map((c) => c.col))];
  return (
    <>
      <div className="field-row">
        <Select aria-label="Down" value={row} options={options} onChange={setRow} />
        {factors.length > 1 && <Select aria-label="Across" value={col} options={options} onChange={setCol} />}
        {factors.length > 1 && <Button disabled={row === col} onClick={() => onAsk({ grid: `${row},${col}` })}>Cross them</Button>}
      </div>
      {by && !grid && <Rows items={by.levels.map((l) => ({ key: l.level, label: l.level, value: level(l.estimate), note: l.n_cells === null ? null : `${l.n_cells} examples` }))} />}
      {by?.note && !grid && <p className="quiet">{by.note}</p>}
      {grid && (
        <>
          <div className="grid-scroll">
            <table className="table">
              <thead><tr><th>{grid.row_key}</th>{cols.map((c) => <th key={c}>{c}</th>)}</tr></thead>
              <tbody>
                {[...new Set(grid.cells.map((c) => c.row))].map((r) => (
                  <tr key={r}><th>{r}</th>{cols.map((c) => { const cell = grid.cells.find((x) => x.row === r && x.col === c); return <td key={c}>{cell?.estimate ? `${cell.estimate.point} ${cell.estimate.band}` : "not run"}</td>; })}</tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="quiet">{grid.note}</p>
        </>
      )}
    </>
  );
}

function Deeper({ evidence, ask, onAsk }: { evidence: Evidence; ask: EvidenceAsk; onAsk: (patch: Partial<EvidenceAsk>) => void }) {
  const said = (keys: (k: string) => boolean) => evidence.said.filter((s) => keys(s.key)).map((s) => <Said key={s.key} said={s} full />);
  const { variance: v } = evidence;
  const able = evidence.subjects.filter((s) => s.ability);
  const name = (key: string) => evidence.subjects.find((s) => s.key === key)?.label ?? key;
  return (
    <>
      <Fold title="How sure each pair is" glance={`${evidence.metric.pairwise.length} pairs`}>
        <div className="grid-scroll">
          <table className="table">
            <thead><tr><th>From</th><th>To</th><th>Difference</th><th>Examples</th><th>p</th><th>p, corrected</th><th>Smallest p possible</th></tr></thead>
            <tbody>
              {evidence.metric.pairwise.map((p) => {
                const read = readPaired(p.reading);
                return (
                  <tr key={`${p.subject_a}>${p.subject_b}`}>
                    <td>{name(p.subject_a)}</td><td>{name(p.subject_b)}</td>
                    {read.read ? <><td>{read.lift.estimate.text}</td><td>{read.cells}</td><td>{fmtPValue(read.lift.p_value)}</td><td>{fmtPValue(read.lift.family?.p_adjusted ?? null)}</td><td>{read.lift.p_floor.toPrecision(2)}</td></> : <td colSpan={5}>{read.sentence}</td>}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        {said((k) => k === "pairs")}
        <p className="quiet">Nothing here corrects for trying several measures and keeping the best.</p>
      </Fold>
      <Fold title="What these can settle at all">
        {said((k) => k.startsWith("replicate:"))}
        {v ? <Rows items={[{ key: "c", label: "Spread between examples", value: v.cell_effect_sd_text }, { key: "s", label: "Spread between these", value: v.subject_effect_sd_text, note: v.subject_sd_below_noise ? "no more than chance would make" : null }, { key: "r", label: "What is left over", value: v.residual_sd_text }]} /> : <p className="quiet">That needs two that answered two of the same examples.</p>}
        {said((k) => k === "variance" || k === "power" || k === "order_confound")}
      </Fold>
      {able.length > 0 && <Fold title="Score corrected for how hard the examples were"><Rows items={able.map((s) => { const a = s.ability!; return { key: s.key, label: s.label, value: "level" in a ? level(a.level) : "", note: a.caveat ? THETA_CAVEAT_INFO[a.caveat].label : `${a.cells} examples` }; })} /></Fold>}
      <Fold title="Which setting made the difference"><Grid evidence={evidence} onAsk={onAsk} /></Fold>
      <Fold title="Which single change helped most">
        {!ask.ranking ? <Button onClick={() => onAsk({ ranking: true })}>Rank every measured change</Button> : (
          <Rows empty="No single change was measured on its own." items={evidence.edits.map((e) => { const r = readPaired(e.reading); return { key: `${e.campaign_id} ${e.sp_hash}`, mark: e.rank ?? "–", label: e.label, value: r.read ? r.lift.estimate.point : "", note: `${e.campaign_label}${r.read ? ` · ${r.lift.estimate.band} · ${r.cells} examples` : ` · ${r.label}`}` }; })} />
        )}
        {said((k) => k === "ranking")}
      </Fold>
      {evidence.branch_subjects > 0 && (
        <Fold title="How each got there">
          {!ask.winnerChain ? <Button onClick={() => onAsk({ winnerChain: true })}>Read every round&apos;s winner</Button> : evidence.subjects.map((s) => s.winner_chain && <Part key={s.key} title={s.label}><Rows items={s.winner_chain.map((w) => ({ key: `${w.round} ${w.candidate_id}`, mark: w.round, label: w.label, value: level(w.estimate), note: w.n_cells === null ? null : `${w.n_cells} examples` }))} /></Part>)}
          {said((k) => k === "chains")}
        </Fold>
      )}
    </>
  );
}

export function CompareDoc({ scene }: { scene: Scene }) {
  const [ask, setAsk] = useState(FIRST);
  const viewed = useViewed();
  const point = scene.picked ?? scene.lead;
  const leader = useLeaderEvidence(point ? { key: point.arm, round: point.round } : null, ask);
  const evidence = readyData(leader.read);
  // Another roster drops what the last one asked: a measure another run lacks refuses the read.
  const roster = leader.roster.map((r) => r.pin.address).join("~");
  const [seen, setSeen] = useState(roster);
  if (roster !== seen) {
    setSeen(roster);
    setAsk(FIRST);
  }
  const onAsk = (patch: Partial<EvidenceAsk>) => setAsk((a) => ({ ...a, ...patch }));
  const pins = leader.roster.filter((r) => r.pinned);
  const own = viewed?.rootCampaign ?? null;
  return (
    <Doc
      title={pins.length === 0 ? "Beside its own start" : `${leader.roster.length} side by side`}
      lead={<p>{pins.length === 0 ? "Add another run or another candidate, and each is read against the others on the examples they share." : "Read against one another on the examples they share."}</p>}
    >
      <div className="acts">
        <Button variant={pins.length === 0 ? "primary" : "default"} onClick={() => openDoc("all")}>Add a run</Button>
        {own && !pins.some((r) => r.pin.address === own) && <Button onClick={() => pin({ address: own, lens: null, samples: null })}>Add this whole run</Button>}
      </div>
      <ul className="runs">
        {leader.roster.map((r, i) => <Entry key={`${r.pin.address} ${r.pin.lens} ${r.pin.samples}`} entry={r} evidence={evidence} invalid={leader.invalid} first={i === 0 && !r.pinned} />)}
      </ul>
      <ReadState read={leader.read} subject="how these compare" idle={<p className="quiet">There is nothing to compare yet.</p>}>
        {(e) => (
          <>
            {e.head_to_head && <Heads h2h={e.head_to_head} />}
            {leader.vsOrigin && point && <Part title={`${point.label} against where it started`}><Pair pair={leader.vsOrigin.reading} from="at the start" /></Part>}
            {pins.length > 0 && leader.shown && e.metric.pairwise.filter((p) => p.subject_a === leader.shown!.key).map((p) => <Part key={p.subject_b} title={`${e.subjects.find((s) => s.key === p.subject_b)?.label ?? p.subject_b} against ${leader.shown!.label}`}><Pair pair={p.reading} from={`for ${leader.shown!.label}`} /></Part>)}
            {e.comparability.verdict !== true && <p className="said tone-warn">{e.comparability.note}</p>}
            <Fold title="Which examples they share" glance={e.comparability.verdict === true ? "one scale" : ""}>
              {e.comparability.verdict === true && <p>{e.comparability.note}</p>}
              {e.said.filter((s) => ["unread", "coverage", "unreadable"].includes(s.key)).map((s) => <Said key={s.key} said={s} full />)}
            </Fold>
            <Metric evidence={e} ask={ask} invalid={leader.invalid} onAsk={onAsk} />
            <Deeper evidence={e} ask={ask} onAsk={onAsk} />
          </>
        )}
      </ReadState>
      {scene.dash && <RunMask scene={scene} dash={scene.dash} />}
    </Doc>
  );
}
