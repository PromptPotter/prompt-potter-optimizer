import { useMemo, useState } from "react";
import { Button, Failure, Field, Fold, Lines, Line, Reading, Said, Section, Sheet } from "@/components/ui";
import { campaignPipelineRead, commands, forkPreviewRead, roundRead, type ForkAsk } from "@/lib/api";
import {
  CAP_AXIS_INFO,
  RUN_PHASE_INFO,
  STEER_OUTSIDE_INFO,
  type Budget,
  type NodePrompt,
  type OptimizerLimit,
  type ParamIntent,
  type ServedArm,
} from "@/lib/api/types";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { readyData, shownData, useRead } from "@/lib/hooks/useRead";
import { count, versionName, words } from "@/lib/format";
import { intentsWith } from "@/lib/knob";
import { go } from "@/lib/nav";
import { capText, parseCap, refusalText, type CapBounds } from "@/lib/refusal";
import { below, leaderOf, useRun } from "@/lib/state/run";
import { Knobs, Words } from "./Nodes";

/** What a hand has changed on a version, before it is sent. Its words and settings are held whole, as the server cuts
 *  what moved itself. */
interface Hand {
  prompts: Record<string, NodePrompt> | null;
  params: Record<string, Record<string, unknown>> | null;
  intents: Record<string, ParamIntent[]>;
  limits: Record<string, string>;
}
const EMPTY: Hand = { prompts: null, params: null, intents: {}, limits: {} };

// What was typed stands while the page does, by the version it was typed on: another sheet opened over it loses nothing.
const kept = new Map<string, Hand>();

const limitKey = (l: OptimizerLimit) => `${l.node}.${l.knob}`;
const boundsOf = (l: OptimizerLimit): CapBounds => (l.integer ? { integer: true } : { maximum: 1 });
const TIMED = ["rounds", "wall_clock_s"] as const;

/** The fork as the hand holds it; null while a typed limit cannot be one, since a send without it would drop it unsaid. */
export function askOf(arm: Pick<ServedArm, "reading" | "prompts">, hand: Hand, declared: readonly OptimizerLimit[]): ForkAsk | null {
  const budget: Budget = {};
  for (const axis of TIMED) {
    const cap = parseCap(hand.limits[axis] ?? "", CAP_AXIS_INFO[axis]);
    if ("refused" in cap) return null;
    if ("value" in cap) budget[axis] = cap.value;
  }
  const nodes: Record<string, { config: Record<string, unknown> }> = {};
  for (const l of declared) {
    const cap = parseCap(hand.limits[limitKey(l)] ?? "", boundsOf(l));
    if ("refused" in cap) return null;
    if ("value" in cap) (nodes[l.node] ??= { config: {} }).config[l.knob] = cap.value;
  }
  return {
    round: arm.reading.arm.round,
    candidate_id: arm.reading.arm.key,
    start: {
      origin_prompts: hand.prompts ?? arm.prompts ?? {},
      pipeline_overlay: hand.params ?? {},
      config_overrides: Object.keys(nodes).length > 0 ? { nodes } : {},
      node_narrowing: hand.intents,
    },
    ...(Object.keys(budget).length > 0 && { budget }),
  };
}

function Limits({ hand, put }: { hand: Hand; put: (limits: Record<string, string>) => void }) {
  const { dash } = useRun();
  const left = dash?.fork_remainder;
  const usd = dash?.caps.caps.find((c) => c.axis === "usd");
  const field = (key: string, label: string, bounds: CapBounds & { scale?: number }, now: string, hint?: string) => (
    <Field
      key={key}
      label={label}
      type="number"
      value={hand.limits[key] ?? ""}
      placeholder={now}
      hint={hint}
      check={(t) => ("refused" in parseCap(t, bounds) ? "It cannot be that." : null)}
      onType={(t) => put({ ...hand.limits, [key]: t })}
      onCommit={(t) => put({ ...hand.limits, [key]: t })}
    />
  );
  return (
    <Fold title="Its limits">
      <p className="quiet">
        Left empty, it takes over what this run has left.
        {usd?.armed != null && ` Money stays shared: ${capText(CAP_AXIS_INFO.usd, usd.armed)} for every run of this search together.`}
      </p>
      <div className="fields pair">
        {field(
          "rounds",
          "Rounds",
          CAP_AXIS_INFO.rounds,
          left?.rounds != null ? String(left.rounds) : "no limit",
          left?.parent_rounds != null ? `${left.rounds_closed} of ${left.parent_rounds} used so far.` : undefined,
        )}
        {field("wall_clock_s", "Time, in minutes", CAP_AXIS_INFO.wall_clock_s, "no limit")}
        {dash?.run_limits.optimizer.map((l) => field(limitKey(l), l.label, boundsOf(l), String(l.value ?? "as it comes")))}
      </div>
    </Fold>
  );
}

function Editor({ arm, at }: { arm: ServedArm; at: string }) {
  const run = useRun();
  const version = run.versions.get(at);
  const pipeline = useRead(version ? campaignPipelineRead(run.campaign.address, version.address) : null);
  const key = version?.address ?? at;
  const [hand, setHand] = useState<Hand>(() => kept.get(key) ?? EMPTY);
  const put = (next: Hand) => {
    kept.set(key, next);
    setHand(next);
  };
  const declared = run.dash?.run_limits.optimizer;
  const ask = useMemo(() => askOf(arm, hand, declared ?? []), [arm, hand, declared]);
  const preview = readyData(useRead(ask === null ? null : forkPreviewRead(run.address, ask)));
  const launch = useLaunch<"steer-fork">("steer-fork", run.address, (address) => {
    kept.delete(key);
    go({ run: address });
  });
  const live = RUN_PHASE_INFO[run.cycle.state.status.run_phase].walks;
  const busy = launch.sending !== null || launch.waiting;
  const press = preview?.press ?? null;
  const prompts = hand.prompts ?? arm.prompts ?? {};
  const params = hand.params ?? arm.resolved_params ?? {};
  const edited = hand.prompts !== null || hand.params !== null;
  const own = arm.reading.own?.fitness ?? null;
  const outside = preview && preview.steer !== "clean" ? STEER_OUTSIDE_INFO[preview.steer] : null;
  const permitted = Object.entries(preview?.permitted ?? {}).map(([n, m]) => `${n}: ${m.join(", ")}`).join("; ");
  const name = versionName(arm.reading.arm.label);
  return (
    <Sheet
      title={`Change ${name}`}
      aside={<strong className="num" aria-label={edited ? "Not measured" : undefined}>{edited ? "?" : own?.point}</strong>}
      foot={
        <>
          {outside && preview?.steer !== "refused" && <Said tone={outside.tone} label={outside.title} />}
          {preview?.refusal && <Said tone="warn" label={refusalText(preview.refusal)} />}
          <Failure failure={launch.failure} />
          {launch.waiting && <p role="status">{launch.said ?? "Starting…"}</p>}
          <Button
            main
            disabled={busy || press === null || preview?.refusal !== null || ask === null}
            onClick={() => press && void launch.send("steer-fork", () => commands["fork-cycle"](press))}
          >
            {busy ? "Starting…" : live ? "Stop this run, go on from here" : "Go on from here"}
          </Button>
          {(edited || Object.keys(hand.limits).length > 0) && !busy && <Button onClick={() => put(EMPTY)}>Undo all</Button>}
        </>
      }
    >
      <p className="quiet">
        {edited
          ? `Nobody has measured this yet, so ${own ? `${own.point} no longer speaks for it` : "it has no number"}. The new run asks it first, then searches on.`
          : "Change what you like. A new run starts from it; this one stays as it is."}
      </p>
      {outside && (
        <Fold title="What this search allows">
          <p>{outside.detail}</p>
          <p className="quiet">Allowed: {permitted || "no model on any step"}.</p>
        </Fold>
      )}
      <Reading read={pipeline} what="its steps">
        {(p) => {
          const nodes = (p.view?.nodes ?? []).filter((n) => n.kind !== "io").sort((a, b) => a.rank - b.rank);
          return (
            <>
              {nodes.map((n) => {
                const rows = p.node_config_schema[n.id] ?? [];
                const intent = (next: ParamIntent) => put({ ...hand, intents: { ...hand.intents, [n.id]: intentsWith(rows, hand.intents[n.id] ?? [], next) } });
                const prompt = prompts[n.id];
                const was = arm.prompts?.[n.id]?.fields;
                const body = (
                  <div className="stack">
                    {prompt && (
                      <Words
                        fields={prompt.fields}
                        was={was}
                        params={rows}
                        intents={hand.intents[n.id]}
                        onField={(f, text) =>
                          text !== (prompt.fields[f] ?? "") &&
                          put({ ...hand, prompts: { ...prompts, [n.id]: { ...prompt, fields: { ...prompt.fields, [f]: text } } } })
                        }
                        onIntent={intent}
                      />
                    )}
                    {prompt && prompt.shots.length > 0 && (
                      <Lines label="Worked examples it carries">
                        {prompt.shots.map((s, i) => (
                          <Line key={i} title={<span className="clip">{s}</span>} />
                        ))}
                      </Lines>
                    )}
                    <Section title="Settings">
                      <Knobs
                        params={rows}
                        menu={p.model_capabilities}
                        held={params[n.id]}
                        intents={hand.intents[n.id]}
                        onValue={(k, v) => put({ ...hand, params: { ...params, [n.id]: { ...params[n.id], [k]: v } } })}
                        onIntent={intent}
                      />
                    </Section>
                  </div>
                );
                return nodes.length === 1 ? (
                  <div key={n.id}>{body}</div>
                ) : (
                  <Fold key={n.id} open={prompt !== undefined} title={<strong>{words(n.id)}</strong>}>
                    {body}
                  </Fold>
                );
              })}
            </>
          );
        }}
      </Reading>
      <Limits hand={hand} put={(limits) => put({ ...hand, limits })} />
    </Sheet>
  );
}

/** A version taken in hand: its words, its settings and what the search may do with each, then on from there as a run
 *  of its own. */
export function WriteSheet({ at: named }: { at: string | null }) {
  const run = useRun();
  const leader = leaderOf(run);
  const at = named ?? (leader ? below(leader.address) : "");
  const round = Number(at.slice(1, at.indexOf("/")));
  const read = useRead(roundRead(run.address, round, run.seen.at));
  const arm = shownData(read)?.candidates.find((c) => `r${round}/${c.reading.arm.key}` === at);
  const refused = run.mayNot("fork-cycle");
  if (arm && arm.prompts !== null && !refused) return <Editor key={arm.reading.arm.key} arm={arm} at={at} />;
  return (
    <Sheet title="Change it">
      {refused ? (
        <Said {...refused} />
      ) : (
        <Reading read={read} what="this version">
          {(r) => <Said tone="warn" label={arm ? "Its words are not on file, so it cannot be changed." : `Round ${r.round} has no such version, among ${count(r.candidates.length, "version")}.`} />}
        </Reading>
      )}
    </Sheet>
  );
}
