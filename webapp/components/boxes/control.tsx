// The boxes that change a run: go on from a candidate by hand, check one on fresh examples, its money and its pace.

import { useEffect, useMemo, useState } from "react";
import { commands, type ForkAsk } from "@/lib/api";
import { forkPreviewRead } from "@/lib/api/reads";
import {
  CAP_AXIS_INFO,
  COST_ABSENCE_WORDS,
  LOOKAHEAD_WORDS,
  READING_STATE_INFO,
  SPEND_KIND_LABELS,
  STEER_OUTSIDE_INFO,
  VERIFY_STRATEGY_LABELS,
  VERIFY_WORDS,
  type Budget,
  type CapAxis,
  type CapReading,
  type NodePrompt,
  type OptimizerLimit,
  type ParamIntent,
  type SampleLookahead,
  type ServedArm,
  type ServedDashboard,
  type TokenUsageKind,
} from "@/lib/api/types";
import { configRows, nodeOverlayPatch, phaseWalks, pickedRoute, rowIntents, type ConfigRow } from "@/lib/derivations";
import { filled, fmtDuration, unitCount } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, useRead } from "@/lib/hooks/useRead";
import { setChanged, useDash, useFiles, usePipeline, useRun, useTree } from "@/lib/run";
import { parseCapIn } from "@/lib/run-limits";
import { openThread } from "@/lib/thread";
import { usePass, whyNot } from "../acts";
import { asks, type BoxDef, type BoxProps } from "../box";
import { Act, Failure, Field, Fig, Figs, Fold, level, Lift, List, Quiet, Reading, Refused, Say } from "../ui";
import { ASKS } from "./asks";
import { useCandidate } from "./candidate";
import { NodeRows, PromptFields, words } from "./knobs";
import { inOrder } from "./nodes";

function ArmAsk({ k, children }: BoxProps & { children: (label: string) => string }) {
  return <>{children(useCandidate(k).candidate?.facts.reading.arm.label ?? "this one")}</>;
}

// ── Go on from a candidate by hand ────────────────────────────────────────────────────────────

function SteerBody({ k }: BoxProps) {
  const { arm, round, candidate } = useCandidate(k);
  if (arm === null || candidate === null) return <Reading read={round.read} what="its prompt">{() => <Quiet>This run holds no such candidate.</Quiet>}</Reading>;
  return <Steer key={candidate.address} arm={arm} round={candidate.facts.reading.arm.round} at={candidate.address} />;
}

function Steer({ arm, round, at }: { arm: ServedArm; round: number; at: string }) {
  const { address } = useRun();
  const { cycle } = useTree();
  const { dash } = useDash();
  const files = useFiles();
  const { read, served } = usePipeline(at);
  // What is typed, whole: the server cuts the press to what moved off this candidate's own start.
  const [prompts, setPrompts] = useState<Record<string, NodePrompt>>(arm.prompts ?? {});
  const [rows, setRows] = useState<Record<string, ConfigRow[]>>({});
  const [narrowing, setNarrowing] = useState<Record<string, ParamIntent[]>>({});
  const [budget, setBudget] = useState<Budget>({});
  const [knobs, setKnobs] = useState<Record<string, Record<string, number>>>({});
  const [touched, setTouched] = useState(false);
  const overlay = useMemo(() => {
    const own = structuredClone(arm.resolved_params ?? {}) as Record<string, Record<string, unknown>>;
    for (const [node, edited] of Object.entries(rows)) {
      const patch = nodeOverlayPatch(node, edited).config?.pipeline_overlay ?? {};
      for (const [n, config] of Object.entries(patch)) own[n] = { ...own[n], ...(config as Record<string, unknown>) };
    }
    return own;
  }, [arm, rows]);
  const ask: ForkAsk = {
    round,
    candidate_id: arm.reading.arm.key,
    start: { origin_prompts: prompts, pipeline_overlay: overlay, config_overrides: Object.keys(knobs).length > 0 ? { nodes: Object.fromEntries(Object.entries(knobs).map(([n, config]) => [n, { config }])) } : {}, node_narrowing: narrowing },
    ...(Object.keys(budget).length > 0 ? { budget } : {}),
  };
  // Asked again at every edit: the press is the one served for what stands typed now.
  const preview = useRead(forkPreviewRead(address, ask));
  const previewed = readyData(preview);
  const press = previewed?.press ?? null;
  const launch = useLaunch<"fork">("fork", address, openThread);
  const out = launch.sending !== null || launch.waiting;
  // Nothing ran at an edited setup, so every number resting on it reads `?` while the edit stands.
  useEffect(() => {
    setChanged(touched ? at : null);
    return () => setChanged(null);
  }, [touched, at]);
  const edited = <A extends unknown[]>(then: (...a: A) => void) => (...a: A) => {
    setTouched(true);
    then(...a);
  };
  if (!files("fork-cycle")) return <Quiet>{files.refusal("fork-cycle")?.label}</Quiet>;
  const outside = previewed && previewed.steer !== "clean" ? STEER_OUTSIDE_INFO[previewed.steer] : null;
  const permitted = Object.entries(previewed?.permitted ?? {}).map(([node, models]) => `${node}: ${models.join(", ")}`);
  const live = phaseWalks(cycle?.state.status.run_phase);
  return (
    <>
      <p>Edit what you like, or nothing. A new line of rounds starts from here; this one stays as it is.</p>
      <Reading read={read} what="its settings">
        {() =>
          inOrder(served?.view ?? null).map((n) => {
            const own = rows[n.id] ?? configRows(served?.node_config_schema ?? {}, { [n.id]: arm.resolved_params?.[n.id] ?? {} }, "values", n.id);
            const prompt = prompts[n.id];
            return (
              <section key={n.id} aria-label={words(n.id)}>
                <h3>{words(n.id)}</h3>
                {prompt ? (
                  <PromptFields
                    fields={prompt.fields}
                    names={Object.keys(prompt.fields)}
                    onField={edited((name: string, text: string) => setPrompts((was) => ({ ...was, [n.id]: { ...prompt, ...was[n.id], fields: { ...(was[n.id]?.fields ?? prompt.fields), [name]: text } } })))}
                  />
                ) : null}
                <Fold name="Its settings">
                  <NodeRows
                    rows={own}
                    caps={pickedRoute(own, served?.model_capabilities).caps}
                    narrows
                    onRow={edited((key: string, change: Partial<ConfigRow>) => {
                      const next = own.map((r) => (r.key === key ? { ...r, ...change } : r));
                      setRows((was) => ({ ...was, [n.id]: next }));
                      setNarrowing((was) => ({ ...was, [n.id]: rowIntents(next) }));
                    })}
                  />
                </Fold>
              </section>
            );
          })
        }
      </Reading>
      {dash ? <ForkLimits dash={dash} budget={budget} onBudget={setBudget} knobs={knobs} onKnobs={setKnobs} /> : null}
      <div aria-live="polite">
        {outside ? <Say said={{ tone: outside.tone, label: outside.title, detail: `${outside.detail} Permitted: ${permitted.join("; ") || "no model on any step"}.` }} /> : null}
        {previewed?.refusal && previewed.steer !== "refused" ? <Refused refusal={previewed.refusal} /> : null}
        {preview.status === "failed" ? <Failure failure={preview.failure} /> : null}
      </div>
      <div className="acts">
        <Act label={live ? "Stop this one and go on from here" : "Go on from here"} main busy={out && (launch.said ?? "Starting")} off={press === null ? "Working out what would run." : previewed?.refusal ? "The server refuses this as it stands." : null} onPress={() => press && void launch.send("fork", () => commands["fork-cycle"](press))} failure={launch.failure} />
      </div>
    </>
  );
}

// A limit as its field holds it: the number in the axis's own unit.
const inUnit = (axis: CapAxis, value: number): string => String(value / CAP_AXIS_INFO[axis].scale);

const limitCheck =(l: OptimizerLimit) => (l.integer ? { ...CAP_AXIS_INFO.rounds, minimum: null } : { ...CAP_AXIS_INFO.usd, maximum: 1, integer: false });

// What the new line may spend: blank takes what its parent has.
function ForkLimits({ dash, budget, onBudget, knobs, onKnobs }: { dash: ServedDashboard; budget: Budget; onBudget: (next: Budget) => void; knobs: Record<string, Record<string, number>>; onKnobs: (next: Record<string, Record<string, number>>) => void }) {
  const left = dash.fork_remainder;
  const axis = (key: "rounds" | "wall_clock_s", hint: string) => {
    const info = CAP_AXIS_INFO[key];
    const own = budget[key];
    return (
      <Field
        name={`${info.title}, in ${info.unit}`}
        kind="number"
        value={typeof own === "number" ? inUnit(key, own) : ""}
        placeholder="as it is"
        hint={hint}
        check={(t) => !("refused" in parseCapIn(t, info))}
        onCommit={(t) => {
          const cap = parseCapIn(t, info);
          const { [key]: _was, ...rest } = budget;
          onBudget("value" in cap && cap.value !== null ? { ...rest, [key]: cap.value } : rest);
        }}
      />
    );
  };
  return (
    <Fold name="How far it may go">
      {axis("rounds", left?.parent_rounds != null ? `${left.rounds_closed} of ${left.parent_rounds} are used. Left blank it runs the rest.` : "The run before has no limit.")}
      {axis("wall_clock_s", "Left blank it is the same as before.")}
      <Quiet>{dash.cap_lines.length > 0 ? `${dash.cap_lines.join(", ")}. One limit, shared with every line of this campaign.` : "The campaign has no limit on money."}</Quiet>
      {dash.run_limits.optimizer.map((l) => (
        <Field
          key={`${l.node}.${l.knob}`}
          name={l.label}
          kind="number"
          value={knobs[l.node]?.[l.knob] === undefined ? "" : String(knobs[l.node]?.[l.knob])}
          placeholder={l.value === null ? "as it is" : String(l.value)}
          check={(t) => !("refused" in parseCapIn(t, limitCheck(l)))}
          onCommit={(t) => {
            const cap = parseCapIn(t, limitCheck(l));
            const { [l.knob]: _was, ...rest } = knobs[l.node] ?? {};
            onKnobs({ ...knobs, [l.node]: "value" in cap && cap.value !== null ? { ...rest, [l.knob]: cap.value } : rest });
          }}
        />
      ))}
    </Fold>
  );
}

export const steer: BoxDef = {
  Ask: ({ k }) => <ArmAsk k={k}>{(label) => `Change ${label} and go on from there`}</ArmAsk>,
  Line: () => <>A new line of rounds from a prompt you edit</>,
  Body: SteerBody,
};

// ── Check one on fresh examples ───────────────────────────────────────────────────────────────

function CheckLine({ k }: BoxProps) {
  const v = useCandidate(k).candidate?.facts.reading.verify ?? null;
  if (v === null) return <>Not checked again yet</>;
  return (
    <>
      {v.held === null ? "Measured again" : v.held ? "It held" : "It did not hold"}: {level(v.recorded.fitness)} then, {level(v.fresh.fitness)} on {unitCount(v.fresh.n, "fresh example")}
    </>
  );
}

const STRATEGIES = Object.entries(VERIFY_STRATEGY_LABELS).map(([value, label]) => ({ value, label }));

function CheckBody({ k }: BoxProps) {
  const { address } = useRun();
  const { cycle } = useTree();
  const { dash } = useDash();
  const { candidate } = useCandidate(k);
  const pass = usePass("verify-candidate", `${address}/${k}`);
  const [strategy, setStrategy] = useState<"random" | "hard">("random");
  const [samples, setSamples] = useState("");
  if (candidate === null) return <Quiet>This run holds no such candidate.</Quiet>;
  const { arm, verify } = candidate.facts.reading;
  const admission = cycle?.facts.verify ?? null;
  const offered = admission !== null && admission.refusal !== "read_only";
  const last = dash?.line.find((a) => a.address === candidate.address)?.verify ?? null;
  const flying = last?.state === "running" ? last : null;
  const busy = pass.sending || flying !== null;
  const counted = samples === "" || /^[1-9]\d*$/.test(samples);
  const { answer } = pass;
  return (
    <>
      <p>It is asked examples it has never answered. The run itself does not move.</p>
      {verify ? (
        <Figs>
          <Fig name="When it was tried" value={level(verify.recorded.fitness)} note={verify.recorded.fitness?.band} />
          <Fig name="On fresh examples" value={level(verify.fresh.fitness)} note={`${unitCount(verify.fresh.n, "example")}, ${VERIFY_STRATEGY_LABELS[verify.strategy]}`} />
          <Fig name="Against your own prompt" value={<Lift pair={verify.vs_origin} />} />
        </Figs>
      ) : null}
      {busy ? (
        <p className="quiet wait" role="status">
          {flying ? `${flying.scored} of ${unitCount(flying.rows, "answer")} in` : "Asking"}
        </p>
      ) : null}
      {offered ? (
        <>
          <Field name="Which examples" kind="choice" value={strategy} choices={STRATEGIES} onCommit={(s) => setStrategy(s as typeof strategy)} />
          <Field name="How many" kind="number" value={samples} placeholder="as many as the round's budget allows" check={(t) => t === "" || /^[1-9]\d*$/.test(t)} onCommit={setSamples} />
          <div className="acts">
            <Act
              label={`Check ${arm.label}`}
              main
              busy={busy && "Checking"}
              off={whyNot(admission) ?? (counted ? null : "Give a whole number.")}
              onPress={() => pass.send({ address, candidate_id: arm.key, strategy, ...(samples === "" ? {} : { samples: Number(samples) }) })}
              failure={pass.failure}
            />
            {pass.stop ? <Act label="Stop" busy={pass.stopping && "Stopping"} onPress={pass.stop} /> : null}
          </div>
        </>
      ) : null}
      {!busy && answer && "kind" in answer ? <Quiet>{filled(VERIFY_WORDS.saturated, answer)}</Quiet> : null}
      {!busy && last?.failed_as ? <Say said={{ tone: "warn", label: `The last check failed. ${READING_STATE_INFO[last.failed_as].sentence}` }} /> : null}
    </>
  );
}
export const check: BoxDef = { Ask: ({ k }) => <ArmAsk k={k}>{(label) => `Does ${label} hold on more examples?`}</ArmAsk>, Line: CheckLine, Body: CheckBody };

// ── Money and limits ──────────────────────────────────────────────────────────────────────────

const capLine = (c: CapReading, key: string) => c.lines.find((l) => l.key === key)?.label;

function MoneyLine() {
  const { dash } = useDash();
  if (dash === null) return <>…</>;
  return <>{dash.spend_metered.billed_usd_text} so far{dash.cap_lines[0] ? `, ${dash.cap_lines[0]}` : ""}</>;
}

function MoneyBody() {
  const { read } = useDash();
  return (
    <Reading read={read} what="what it cost">
      {(dash) => <Money dash={dash} />}
    </Reading>
  );
}

function Money({ dash }: { dash: ServedDashboard }) {
  const { cycle } = useTree();
  const spend = dash.spend_metered;
  const cost = cycle?.facts.bench ?? null;
  const kinds = Object.entries(spend.kinds).filter(([, k]) => k.sent || k.counted);
  const by = dash.spend_by_round;
  return (
    <>
      <List
        name="By what it was spent on"
        rows={kinds.map(([kind, k]) => ({ key: kind, line: SPEND_KIND_LABELS[kind as TokenUsageKind], sub: `${k.tokens.toLocaleString("en")} tokens`, fig: k.billed_usd_text }))}
      />
      {spend.replay_line ? <Quiet>{spend.replay_line}</Quiet> : null}
      {cost?.lift_per_usd_text ? <p>What it gained: {cost.lift_per_usd_text} a dollar.</p> : cost?.cost.absent ? <Quiet>{COST_ABSENCE_WORDS[cost.cost.absent]}</Quiet> : null}
      <Limits dash={dash} />
      <Fold name="Round by round">
        {by.empty ? <Quiet>{by.empty}</Quiet> : <List name="Rounds" rows={by.rounds.map((r, i) => ({ key: String(r), line: r === 0 ? "Start" : `Round ${r}`, sub: by.series.map((s) => s.label).join(", "), fig: by.readings[i] ?? "?" }))} />}
        <Quiet>{spend.buckets_line}</Quiet>
      </Fold>
    </>
  );
}

// The limits, moved while it runs. Only what was changed is sent: a limit left alone stays as it stands.
function Limits({ dash }: { dash: ServedDashboard }) {
  const { address } = useRun();
  const files = useFiles();
  const cmd = useCommand<"set-limits">("limits", address);
  const [typed, setTyped] = useState<Partial<Record<CapAxis, string>>>({});
  const [said, setSaid] = useState<string | null>(null);
  const may = files("set-limits");
  const { caps } = dash.caps;
  const next: Budget = {};
  let refused = false;
  for (const c of caps) {
    const text = typed[c.axis];
    if (text === undefined) continue;
    const cap = parseCapIn(text, CAP_AXIS_INFO[c.axis]);
    if ("refused" in cap) refused = true;
    else if ("value" in cap && cap.value !== null && cap.value !== c.armed) next[c.axis] = cap.value;
  }
  const halts = Object.values(next).some((v) => v === 0);
  const send = (change: { budget?: Budget; overshoot?: boolean }, applied: string) => {
    setSaid(null);
    void cmd.run("set-limits", () => commands["set-limits"]({ address, ...change })).then((r) => {
      if (!r.ok) return;
      setTyped({});
      setSaid(applied);
    });
  };
  const busy = cmd.pending !== null && "Setting";
  return (
    <>
      <h3>Its limits</h3>
      {caps.map((c) => {
        const info = CAP_AXIS_INFO[c.axis];
        const notes = [capLine(c, "used"), capLine(c, "book"), capLine(c, "clamp")].filter(Boolean).join(", ");
        const now = c.asked === null ? "" : inUnit(c.axis, c.asked);
        return (
          <div key={c.axis} className="limit">
            {may ? (
              <Field name={`${info.title}, in ${info.unit}`} kind="number" value={typed[c.axis] ?? now} placeholder={now || "no limit"} hint={notes} check={(t) => !("refused" in parseCapIn(t, info))} onCommit={(t) => setTyped({ ...typed, [c.axis]: t })} />
            ) : (
              <Fig name={info.title} value={now ? `${now} ${info.unit}` : "no limit"} note={notes} />
            )}
            {c.fill === null ? null : <meter min={0} max={1} value={Math.min(c.fill, 1)} aria-label={`${info.short} used`} />}
            {may && c.armed !== null ? <Act label={`No ${info.title.toLowerCase()}`} busy={busy} onPress={() => send({ budget: { [c.axis]: "unbounded" } }, `No ${info.title.toLowerCase()} from the next round.`)} /> : null}
          </div>
        );
      })}
      {may ? (
        <>
          <Field name="Hold back the average price of a call, not the highest" kind="tick" value={String(dash.run_limits.overshoot)} off={cmd.pending !== null} hint={dash.overshot?.said?.label} onCommit={(v) => send({ overshoot: v === "true" }, v === "true" ? "Each call now holds its average price." : "Each call holds its highest price again.")} />
          <div className="acts">
            <Act
              label={halts ? "Stop after this round" : "Set these limits"}
              main={Object.keys(next).length > 0}
              busy={busy}
              off={refused ? "One of them is no number this limit takes." : Object.keys(next).length === 0 ? "Change one to set it." : null}
              ask={halts ? "A limit of 0 stops the run once this round is done. What it measured is kept, and raising the limit lets it go on." : undefined}
              onPress={() => send({ budget: next }, halts ? "It stops after this round." : "It holds from the next round.")}
              failure={cmd.failure}
            />
          </div>
          {said ? (
            <p className="quiet" role="status">
              {said}
            </p>
          ) : null}
        </>
      ) : (
        <Quiet>{files.refusal("set-limits")?.label}</Quiet>
      )}
    </>
  );
}
export const money: BoxDef = { Ask: asks(ASKS.money.ask), Line: MoneyLine, Body: MoneyBody };

// ── How much goes out at once ─────────────────────────────────────────────────────────────────

function SpeedLine() {
  const { dash } = useDash();
  if (dash === null) return <>…</>;
  const { lookahead: l } = dash;
  return <>{l.scoring_now ? `${l.in_flight} answers out now, ${l.most} at most` : `Up to ${unitCount(l.most, "answer")} at once`}</>;
}

function SpeedBody() {
  const { read } = useDash();
  return (
    <Reading read={read} what="its pace">
      {(dash) => <Speed dash={dash} />}
    </Reading>
  );
}

function Speed({ dash }: { dash: ServedDashboard }) {
  const { address } = useRun();
  const files = useFiles();
  const cmd = useCommand<"skip" | "speed">("speed", address);
  const { lookahead: l, backpressure: b, observed } = dash;
  const arm = (cells: SampleLookahead["pressed"], abreast: SampleLookahead["abreast"], auto = l.auto) => void cmd.run("speed", () => commands["set-sample-lookahead"]({ address, cells, abreast, auto }));
  const out = cmd.pending !== null;
  const may = files("set-sample-lookahead");
  return (
    <>
      <p>{l.flight}</p>
      {l.affordable !== null ? <Say said={{ tone: "warn", label: l.affordable, sub: "Each call out holds part of the money limit. A higher limit lets more out." }} /> : null}
      {dash.held_call ? <Say said={dash.held_call} /> : null}
      {b ? <Say said={{ tone: "attention", label: b.detail, sub: b.held_for_s === null ? "It answers again." : `Held back for ${fmtDuration(b.held_for_s)}${b.resumes_in_s ? `, next try in ${fmtDuration(b.resumes_in_s)}` : ""}.` }} /> : null}
      {may ? (
        <>
          <Field name="Examples at once, for each candidate" kind="choice" off={out || l.max_speed} value={String(l.pressed)} choices={l.depths.filter((d) => d.pickable || d.cells === l.pressed).map((d) => ({ value: String(d.cells), label: d.label }))} hint={l.depths.find((d) => d.cells === l.pressed)?.hint} onCommit={(v) => arm(l.depths.find((d) => String(d.cells) === v)?.cells ?? l.pressed, l.abreast)} />
          <Field name="Candidates at once" kind="choice" off={out || l.max_speed} value={String(l.abreast)} choices={l.abreasts.filter((a) => a.pickable || a.abreast === l.abreast).map((a) => ({ value: String(a.abreast), label: a.label }))} hint={l.shallow} onCommit={(v) => arm(l.pressed, l.abreasts.find((a) => String(a.abreast) === v)?.abreast ?? l.abreast)} />
          <Field name={LOOKAHEAD_WORDS.max_speed ?? "As fast as it goes"} kind="tick" off={out || !l.depths.some((d) => d.cells === "max" && d.pickable)} value={String(l.max_speed)} hint={LOOKAHEAD_WORDS.max_speed_hint} onCommit={(v) => (v === "true" ? arm("max", "all") : arm(1, 1))} />
          <Field name="Keep it so every round" kind="tick" off={out || l.auto_refusal !== null} value={String(l.auto)} hint={l.auto_refusal ? LOOKAHEAD_WORDS[l.auto_refusal] : null} onCommit={(v) => arm(l.pressed, l.abreast, v === "true")} />
        </>
      ) : null}
      {observed && dash.live && files("skip-searchpoint") ? (
        <div className="acts">
          <Act label={`Skip ${observed.label}, keep its answers`} busy={out && "Sending"} off={dash.skip_refusal || null} onPress={() => void cmd.run("skip", () => commands["skip-searchpoint"]({ address, candidate_id: observed.key }))} />
        </div>
      ) : null}
      <Failure failure={cmd.failure} />
    </>
  );
}
export const speed: BoxDef = { Ask: asks(ASKS.speed.ask), Line: SpeedLine, Body: SpeedBody };
