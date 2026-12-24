// The boxes a run is studied in: what came from what, how it compares, how it went step by step, a run inside it.

import { useState } from "react";
import { commands } from "@/lib/api";
import { stepsRead } from "@/lib/api/reads";
import type { BrowserKind, CampaignAnswer, CommandPayloads, Evidence, Estimate, HierarchyCandidate, LaunchAnswer, LensFork, NextAct, PairwiseComparison } from "@/lib/api/types";
import { liftOf, tagValue } from "@/lib/derivations";
import { fmtAgo, fmtClock, fmtDuration, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { useRead } from "@/lib/hooks/useRead";
import { useRegistry } from "@/lib/hooks/useRegistry";
import { armKey, candidatesOf, RunProvider, useDash, useEvidence, useFiles, useRun, useSubject, useTree } from "@/lib/run";
import { hold, look, openThread, usePlace } from "@/lib/thread";
import { asks, useOpen, type BoxDef, type BoxProps } from "../box";
import { Act, Field, Fig, Figs, Fold, level, Lift, List, liftWords, Quiet, Reading, Say } from "../ui";
import { useAnswer, answer } from "./answer";
import { ASKS } from "./asks";
import { run } from "./run";
import { useCandidateRow } from "./shared";

// ── What came from what ───────────────────────────────────────────────────────────────────────

// The way from a candidate back to the start, by what each was changed from.
function wayTo(candidate: HierarchyCandidate | null, byAddress: ReadonlyMap<string, HierarchyCandidate>): HierarchyCandidate[] {
  const way: HierarchyCandidate[] = [];
  for (let c = candidate; c !== null && !way.includes(c); c = byAddress.get(c.facts.descends_from ?? "") ?? null) way.unshift(c);
  return way;
}

function FamilyLine() {
  const { campaign, candidates, byAddress } = useTree();
  const { candidate } = useAnswer();
  if (campaign === null) return <>…</>;
  const way = wayTo(candidate, byAddress);
  if (way.length > 1) return <>{way.map((c) => c.facts.reading.arm.label).join(" → ")}</>;
  return <>{unitCount(candidates.length, "candidate")} tried</>;
}

function FamilyBody() {
  const { read, campaign, cycle, rounds, byAddress } = useTree();
  const { candidate } = useAnswer();
  const rowOf = useCandidateRow();
  const way = wayTo(candidate, byAddress);
  const { samples, lens } = usePlace();
  const forks = (campaign?.children ?? []).filter((c) => c.address !== cycle?.address);
  return (
    <Reading read={read} what="what came from what">
      {() => (
        <>
          {way.length > 1 ? (
            <>
              <h3>How the best one came to be</h3>
              <List name="From your prompt to the best one" rows={way.map((c) => rowOf(c))} head={20} />
            </>
          ) : null}
          <h3>Everything it tried</h3>
          {rounds.map((r) => (
            <Fold key={r.address} open={rounds.length < 4} name={r.facts.round === 0 ? "Start" : `Round ${r.facts.round}`}>
              <List
                name={`Round ${r.facts.round}`}
                rows={r.children.map((c) => {
                  const from = byAddress.get(c.facts.descends_from ?? "")?.facts.reading.arm.label;
                  const row = rowOf(c);
                  const lensed = lens !== null && c.facts.lens_value_text ? { fig: c.facts.lens_value_text, sub: c.facts.lens_rank_move ? `${LENS_MOVE[c.facts.lens_rank_move]} by this rule` : row.sub } : {};
                  return { ...row, sub: [from ? `from ${from}` : null, row.sub].filter(Boolean).join(", "), ...lensed };
                })}
              />
            </Fold>
          ))}
          {forks.length > 0 ? (
            <>
              <h3>Its other lines</h3>
              <List
                name="Lines of the same campaign"
                rows={forks.map((c) => {
                  const lift = c.facts.standing ? liftOf(c.facts.standing.vs_origin) : null;
                  return { key: c.address, line: c.facts.spawn?.said.label ?? c.label, sub: `${c.state.status.label}, ${unitCount(candidatesOf(c).length, "candidate")}`, tone: c.state.status.tone, fig: lift?.rate_b_text, onPress: () => openThread(c.address) };
                })}
              />
            </>
          ) : null}
          <Tidy />
          <Fold name="What if it had been judged another way?" open={samples !== null || lens !== null}>
            <WhatIf />
          </Fold>
        </>
      )}
    </Reading>
  );
}
const LENS_MOVE = { up: "higher", down: "lower", unchanged: "the same place" } as const;

// A line that measured nothing, and this line, put away for good.
function Tidy() {
  const { address, campaign: id } = useRun();
  const { campaign, cycle } = useTree();
  const files = useFiles();
  const cmd = useCommand<"cleanup-empty-cycles" | "delete-cycle">("family", address);
  const stubs = campaign?.facts.deep?.deletable_stubs;
  const isFork = cycle !== null && cycle.facts.mint === "fork";
  const empties = stubs !== undefined && stubs > 0 && files("cleanup-empty-cycles");
  if (!empties && !(isFork && files("delete-cycle"))) return null;
  return (
    <div className="acts">
      {empties ? (
        <Act label={`Clear ${unitCount(stubs, "empty line")}`} busy={cmd.pending === "cleanup-empty-cycles" && "Clearing"} onPress={() => void cmd.run("cleanup-empty-cycles", () => commands["cleanup-empty-cycles"]({ address }))} failure={cmd.failure} />
      ) : null}
      {isFork && files("delete-cycle") ? (
        <Act
          label="Delete this line"
          busy={cmd.pending === "delete-cycle" && "Deleting"}
          ask="Its rounds are gone for good. The campaign's other lines stay."
          onPress={() => void cmd.run("delete-cycle", () => commands["delete-cycle"]({ address }), () => openThread(id))}
          failure={cmd.failure}
        />
      ) : null}
    </div>
  );
}

const RULE = "evaluator:";
// The same answers under another rule, or read on a few picked examples: a reading, no run.
function WhatIf() {
  const { cycle } = useTree();
  const { dash } = useDash();
  const { samples, lens } = usePlace();
  const facts = cycle?.facts;
  const parts = facts?.graded_parts ?? null;
  const deep = facts?.deep ?? null;
  const typed = lens?.startsWith(RULE) ? lens.slice(lens.indexOf("=") + 1) : (lens ?? "");
  const lay = (text: string) => look({ lens: text.trim() === "" ? null : /^(abort|evaluator):/.test(text) || parts === null ? text.trim() : `${RULE}${parts.composite}=${text.trim()}` });
  return (
    <>
      <Field
        name="Score every answer by this rule instead"
        value={typed}
        onCommit={lay}
        placeholder={parts ? `${parts.fitness} * (1 - 0.1 * degraded)` : undefined}
        hint={deep?.lens_criterion ?? dash?.composite_formula}
      />
      {parts && parts.composite !== parts.fitness && typed !== parts.fitness ? (
        <button type="button" className="act" onClick={() => lay(parts.fitness)}>
          By right answers alone
        </button>
      ) : null}
      <Field
        name="Read only these examples"
        value={samples?.join(", ") ?? ""}
        placeholder="all of them, or 3, 8, 21"
        check={(t) => t.trim() === "" || /^\s*\d+(\s*,\s*\d+)*\s*$/.test(t)}
        onCommit={(t) => look({ samples: t.trim() === "" ? null : t.split(",").map(Number) })}
      />
      {deep?.lens_shift ? (
        <>
          <Say said={deep.lens_shift.top} />
          {deep.lens_shift.moves.map((m) => (
            <Say key={m.key} said={m} />
          ))}
        </>
      ) : null}
      {deep?.lens_fork ? <LensPress fork={deep.lens_fork} /> : null}
    </>
  );
}
function LensPress({ fork }: { fork: LensFork }) {
  const { address } = useRun();
  const files = useFiles();
  const launch = useLaunch<"fork">("fork", address, openThread);
  const { press } = fork;
  return (
    <Say said={fork.lede}>
      {press && files("fork-cycle") ? <Act label="Go on from there by this rule" busy={(launch.sending !== null || launch.waiting) && (launch.said ?? "Starting")} failure={launch.failure} onPress={() => void launch.send("fork", () => commands["fork-cycle"](press))} /> : null}
    </Say>
  );
}
export const family: BoxDef = { Ask: asks(ASKS.family.ask), Line: FamilyLine, Body: FamilyBody };

// ── How it compares ───────────────────────────────────────────────────────────────────────────

// This run beside what is held, or, with nothing held, its start beside its pick.
function useCompared(): { subjects: string[]; live: boolean } {
  const { campaign } = useRun();
  const { origin } = useTree();
  const { candidate } = useAnswer();
  const { held } = usePlace();
  const live = useDash().dash?.live === true;
  const own = [origin?.address, candidate?.address].filter((a): a is string => a !== undefined);
  return { subjects: held.length === 0 ? own : held.every((h) => h.includes("/")) ? [...new Set([...own, ...held])] : [campaign, ...held], live };
}

function CompareLine() {
  const { held } = usePlace();
  const { candidate } = useAnswer();
  return held.length === 0 ? <>{candidate ? `${candidate.facts.reading.arm.label} beside your own prompt` : "Nothing to set beside your prompt yet"}</> : <>Beside {unitCount(held.length, "other")}</>;
}

function CompareBody() {
  const { campaign } = useRun();
  const { subjects, live } = useCompared();
  const { held } = usePlace();
  const [metric, setMetric] = useState("");
  const [grid, setGrid] = useState("");
  const [ranking, setRanking] = useState(false);
  const read = useEvidence(subjects, live, { config: true, metric, grid, ranking });
  const { started } = useRegistry();
  const mine = started.find((c) => c.address === campaign) ?? null;
  const group = mine === null ? null : tagValue(mine, "campaign");
  const others = started.filter((c) => c.address !== campaign && !held.includes(c.address));
  const together = group === null ? [] : others.filter((c) => tagValue(c, "campaign") === group);
  return (
    <>
      {held.length > 0 ? (
        <List name="Held beside this run" rows={held.map((h) => ({ key: h, line: started.find((c) => c.address === h)?.label ?? h.split("/").slice(-2).join("/"), fig: "let go", onPress: () => hold(h) }))} />
      ) : null}
      {others.length > 0 ? (
        <Field name="Put another beside it" kind="choice" value="" choices={others.map((c) => ({ value: c.address, label: c.label }))} onCommit={hold} />
      ) : null}
      {together.length > 0 ? (
        <button type="button" className="act" onClick={() => look({ held: [...held, ...together.map((c) => c.address)] })}>
          The {together.length} others of {group}
        </button>
      ) : null}
      {subjects.length === 0 ? (
        <Quiet>There is something to compare once a round has closed.</Quiet>
      ) : (
        <Reading read={read} what="the comparison">
          {(e) => <Compared evidence={e} metric={metric} onMetric={setMetric} grid={grid} onGrid={setGrid} onRank={() => setRanking(true)} ranking={ranking} />}
        </Reading>
      )}
    </>
  );
}

const byRate = (e: Estimate | null) => <>{level(e)}</>;
const bandOf = (e: Estimate | null) => e?.band ?? undefined;

function Compared({ evidence: e, metric, onMetric, grid, onGrid, onRank, ranking }: { evidence: Evidence; metric: string; onMetric: (m: string) => void; grid: string; onGrid: (g: string) => void; onRank: () => void; ranking: boolean }) {
  const { head_to_head: h, metric: m, comparability } = e;
  const open = useOpen();
  const { address } = useRun();
  const { origin } = useTree();
  const nameOf = (key: string) => {
    const s = e.subjects.find((x) => x.key === key);
    return s === undefined ? key : s.address === origin?.address ? "Your own prompt" : s.label;
  };
  return (
    <>
      {h ? (
        <>
          <Say said={h.answer ? { ...h.verdict_line, label: h.answer.said } : h.verdict_line}>
            {h.answer?.next_acts.map((act) => <NextPress key={JSON.stringify(act.press)} act={act} answer={h.answer!} />)}
          </Say>
          <List
            name="The runs, on examples the search never saw"
            rows={h.rows.map((r) => ({
              key: r.subject,
              line: r.root_name ?? nameOf(r.subject),
              sub: `${r.optimizer}, ${unitCount(r.rounds, "round")}, ${r.spend_metered?.billed_usd_text ?? "?"}, ${fmtDuration(r.worked_s)}`,
              fig: r.bench.state === "read" ? <Lift pair={r.bench.vs_origin} short /> : "?",
              tone: r.bench_said.tone,
              onPress: () => openThread(r.campaign_id),
            }))}
          />
          {h.rows.filter((r) => r.bench.state !== "read").map((r) => (
            <Quiet key={r.subject}>
              {r.root_name ?? nameOf(r.subject)}: {r.bench_said.label}
            </Quiet>
          ))}
          <Quiet>{h.guard.sentence}</Quiet>
          {h.notes.map((n) => (
            <Quiet key={n}>{n}</Quiet>
          ))}
          {h.refused_roots.map((r) => (
            <Say key={r.command_id} said={r.said} />
          ))}
          {h.contrasts.length > 0 ? (
            <Fold name="Method against method">
              <List
                name="Method against method"
                rows={h.contrasts.map((c) => ({ key: c.a.treatment_digest + c.b.treatment_digest, line: `${c.b.optimizer} against ${c.a.optimizer}`, sub: c.lift ? liftWords(c.lift) : c.guard.sentence, fig: c.lift?.estimate.point ?? "?" }))}
              />
            </Fold>
          ) : null}
        </>
      ) : null}
      {comparability.verdict === true ? null : <Say said={{ tone: "warn", label: comparability.note, sub: comparability.roster_note }} />}

      <h3>{m.spec.label}</h3>
      <List
        name={m.spec.label}
        rows={e.subjects.map((s) => ({
          key: s.key,
          line: nameOf(s.key),
          sub: [bandOf(s.estimate), s.n_cells === null ? null : unitCount(s.n_cells, "example")].filter(Boolean).join(", on "),
          fig: byRate(s.estimate),
          onPress: s.address.startsWith(`${address}/`) ? () => open("candidate", s.address.slice(address.length + 1)) : undefined,
        }))}
      />
      {m.pairwise.map((p) => (
        <Pair key={p.subject_a + p.subject_b} pair={p} nameOf={nameOf} />
      ))}
      <Quiet>{m.spec.description}</Quiet>

      <Fold name="Measure it another way" open={metric !== ""}>
        <Field name="By" kind="choice" value={m.catalogue.some((c) => c.key === m.spec.key) ? m.spec.key : ""} choices={m.catalogue.map((c) => ({ value: c.key, label: c.label }))} onCommit={onMetric} />
        <Field name="Or by a rule of your own" value={m.catalogue.some((c) => c.key === metric) ? "" : metric} onCommit={onMetric} placeholder={m.spec.expression} hint={`It may use ${m.namespace.join(", ")}.`} />
      </Fold>
      {e.factors.length > 0 ? (
        <Fold name="What differs between them" open={grid !== ""}>
          {e.factors.map((f) => (
            <div key={f.key}>
              <h4>{f.key.replaceAll("_", " ")}</h4>
              <List name={f.key} rows={f.levels.map((l) => ({ key: l.level, line: l.level, sub: unitCount(l.subjects.length, "setup"), fig: byRate(l.estimate) }))} head={6} />
              {f.confounded_with.length > 0 ? <Quiet>It moved together with {f.confounded_with.join(", ")}, so neither can be told apart.</Quiet> : f.note ? <Quiet>{f.note}</Quiet> : null}
            </div>
          ))}
          {e.factors.length > 1 ? <Crossed evidence={e} grid={grid} onGrid={onGrid} /> : null}
        </Fold>
      ) : null}
      <Fold name="Is the difference real?">
        <Noise evidence={e} />
      </Fold>
      <Fold name="Which edits helped, over every run">
        {ranking ? (
          <List
            name="Edits, best first"
            empty="No edit was measured against what it changed."
            rows={e.edits.map((x) => ({ key: x.sp_hash + x.campaign_id, lead: x.rank ?? undefined, line: x.label, sub: x.campaign_label, fig: <Lift pair={x.reading} short /> }))}
          />
        ) : (
          <Act label="Rank them" onPress={onRank} />
        )}
      </Fold>
      {e.said.map((s) => (
        <Say key={s.key} said={s} />
      ))}
    </>
  );
}

function Pair({ pair, nameOf }: { pair: PairwiseComparison; nameOf: (key: string) => string }) {
  const differs = pair.config_keys?.differs ?? [];
  return (
    <p>
      {nameOf(pair.subject_b)} against {nameOf(pair.subject_a).replace("Your own", "your own")}: <Lift pair={pair.reading} />. {pair.gained.length} answers fixed, {pair.lost.length} broken.
      {differs.length > 0 ? <small className="quiet"> They differ in {differs.join(", ")}.</small> : null}
    </p>
  );
}

function Noise({ evidence: { variance: v, power: p, metric, replicates } }: { evidence: Evidence }) {
  if (v === null && p === null && replicates.length === 0) return <Quiet>Two setups on the same examples are needed to tell.</Quiet>;
  const cells = p === null ? null : p.cells_for_largest_gap;
  return (
    <>
      {p ? (
        <p>
          On {unitCount(p.cells_per_subject, "example")} each, {cells === null ? "no number of examples would settle their difference." : `about ${unitCount(cells, "example")} would settle a difference this large.`}
        </p>
      ) : null}
      {v ? (
        <Figs>
          <Fig name="How much the examples differ" value={v.cell_effect_sd_text} />
          <Fig name="How much the setups differ" value={v.subject_effect_sd_text} note={v.subject_sd_below_noise ? "less than chance alone gives" : undefined} />
          <Fig name="What neither explains" value={v.residual_sd_text} />
        </Figs>
      ) : null}
      {metric.n_tests > 1 ? <Quiet>{metric.n_tests} comparisons are made here, so one of them looking good by chance is likelier.</Quiet> : null}
    </>
  );
}

function Crossed({ evidence: { factors, grid: served }, grid, onGrid }: { evidence: Evidence; grid: string; onGrid: (g: string) => void }) {
  const [row = "", col = ""] = grid === "" ? [factors[0]?.key, factors[1]?.key] : grid.split(",");
  const pick = factors.map((f) => ({ value: f.key, label: f.key }));
  const levelsOf = (key: string | undefined) => factors.find((f) => f.key === key)?.levels ?? [];
  return (
    <>
      <h4>Two at once</h4>
      <Field name="Down" kind="choice" value={row} choices={pick} onCommit={(r) => onGrid(`${r},${col}`)} />
      <Field name="Across" kind="choice" value={col} choices={pick} onCommit={(c) => onGrid(`${row},${c}`)} />
      {row === col ? (
        <Quiet>Pick two different ones.</Quiet>
      ) : served === null ? (
        <Act label="Cross them" onPress={() => onGrid(`${row},${col}`)} />
      ) : (
        <div className="wide">
          <table>
            <thead>
              <tr>
                <th scope="col">{served.row_key}</th>
                {levelsOf(served.col_key).map((c) => (
                  <th key={c.level} scope="col">
                    {c.level}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {levelsOf(served.row_key).map((r) => (
                <tr key={r.level}>
                  <th scope="row">{r.level}</th>
                  {levelsOf(served.col_key).map((c) => {
                    const cell = served.cells.find((x) => x.row === r.level && x.col === c.level);
                    return <td key={c.level}>{cell ? level(cell.estimate) : <span className="quiet">not run</span>}</td>;
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {served?.note ? <Quiet>{served.note}</Quiet> : null}
    </>
  );
}

// An act an answer offers, posted as served.
function NextPress({ act: { kind, press, reads }, answer: { campaign } }: { act: NextAct; answer: CampaignAnswer }) {
  const launch = useLaunch<BrowserKind>("campaign-answer", campaign, openThread);
  const grade = useCommand<"held-out">("campaign-answer", campaign);
  if (press === null) return null;
  if (kind === "held-out") return <Act label="Check it on unseen examples" main busy={grade.pending !== null && "Checking"} failure={grade.failure} onPress={() => void grade.run("held-out", () => commands["held-out"](press as CommandPayloads["held-out"]))} />;
  const verb = kind as keyof typeof commands & BrowserKind;
  const post = commands[verb] as (body: unknown) => Promise<LaunchAnswer>;
  const roots = kind === "mint-campaign" ? (press as CommandPayloads["mint-campaign"]).roots?.map((r) => r?.label).join(", ") : null;
  return <Act label={roots ? `Start ${roots}` : kind === "start-run" ? "Let it go on" : reads} main busy={(launch.sending !== null || launch.waiting) && (launch.said ?? "Starting")} failure={launch.failure} onPress={() => void launch.send(verb, () => post(press))} />;
}
export const compare: BoxDef = { Ask: asks(ASKS.compare.ask), Line: CompareLine, Body: CompareBody };

// ── Step by step ──────────────────────────────────────────────────────────────────────────────

const STEPS = 200;
function HistoryLine() {
  const { cycle } = useTree();
  return cycle === null ? <>…</> : <>Every step, and the run as it stood then</>;
}
function HistoryBody() {
  const { address, at } = useRun();
  const read = useRead(stepsRead(address, STEPS, null));
  return (
    <Reading read={read} what="its steps">
      {({ steps, cursor_prev }) => (
        <>
          <p>Press one to see this conversation as it stood then.</p>
          <List
            name="Its steps, newest first"
            empty="Nothing has happened yet."
            head={16}
            rows={[...steps].reverse().map(({ address: key, facts: s }) => ({
              key,
              lead: <time dateTime={s.ts}>{fmtClock(s.ts)}</time>,
              line: s.activity.label,
              sub: s.activity.value ?? s.activity.sub,
              tone: s.activity.tone,
              on: s.offset === at,
              onPress: () => look({ at: s.offset === at ? null : s.offset }),
            }))}
          />
          {cursor_prev ? <Quiet>These are the last {STEPS}. The files hold every one.</Quiet> : null}
        </>
      )}
    </Reading>
  );
}
export const history: BoxDef = { Ask: asks(ASKS.history.ask), Line: HistoryLine, Body: HistoryBody };

// ── A run inside a run ────────────────────────────────────────────────────────────────────────

function Inside({ k, children }: BoxProps & { children: React.ReactNode }) {
  const { read, address, campaign } = useSubject(k);
  if (address === null || campaign === null) return read ? <Reading read={read} what="the run inside">{() => null}</Reading> : null;
  return (
    <RunProvider address={address} campaign={campaign} inner>
      {children}
    </RunProvider>
  );
}
function InnerName() {
  const { cycle } = useTree();
  return <>{cycle?.label ?? "this run"}</>;
}
export const inner: BoxDef = {
  Ask: ({ k }) => (
    <Inside k={k}>
      How did <InnerName /> go?
    </Inside>
  ),
  Line: ({ k }) => (
    <Inside k={k}>
      <answer.Line k={null} />
    </Inside>
  ),
  Body: ({ k }) => (
    <Inside k={k}>
      <InnerBody />
    </Inside>
  ),
};
function InnerBody() {
  const { address } = useRun();
  const { cycle, candidates } = useTree();
  const { lift } = useAnswer();
  return (
    <>
      <p>
        <run.Line k={null} />
        {cycle ? `, ${fmtAgo(cycle.span.opened_at)}` : ""}.
      </p>
      {lift ? <Say said={{ tone: "quiet", label: liftWords(lift) }} /> : null}
      <List
        name="What it tried"
        rows={candidates.map((c) => ({ key: armKey(c.facts.reading.arm), lead: c.facts.reading.arm.label, line: c.facts.reading.changes_description || "The start", fig: level(c.facts.reading.own?.fitness) }))}
      />
      <div className="acts">
        <Act label="Open it as its own conversation" onPress={() => openThread(address)} />
      </div>
    </>
  );
}
