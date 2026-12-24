import { useState } from "react";
import { Axis, Button, Facts, Failure, Field, Fold, Line, Lines, Reading, Said, Section, Select, Sheet, Tick, Track, type TrackRow } from "@/components/ui";
import { commands, evidenceRead, hierarchyRead } from "@/lib/api";
import {
  LIFT_SIDE_PLAIN_WORDS,
  type CommandPayloads,
  type Evidence,
  type HeadToHead,
  type HierarchyCampaign,
  type NextAct,
  type PairwiseComparison,
  type SubjectReading,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { useLaunch } from "@/lib/hooks/useLaunch";
import { shownData, useRead } from "@/lib/hooks/useRead";
import { count, secs, value } from "@/lib/format";
import { go, hold, patch, useAddress } from "@/lib/nav";
import { actText } from "@/lib/refusal";
import { useRun } from "@/lib/state/run";
import { Verdict, sideTone } from "./Verdict";

const tag = (c: HierarchyCampaign, kind: string) => c.tags.find((t) => t.kind === kind)?.value ?? null;

/** What would settle it, as the presses the server offers. */
function Settle({ acts, scope }: { acts: readonly NextAct[]; scope: string }) {
  const launch = useLaunch<string>("compare-act", scope, (address) => go({ run: address }));
  const cmd = useCommand<"held-out">("compare-check", scope);
  const pressed = acts.filter((a) => a.press !== null);
  if (pressed.length === 0) return null;
  const busy = cmd.pending !== null || launch.sending !== null || launch.waiting;
  const press = ({ kind, press: body }: NextAct) => {
    if (kind === "held-out") return void cmd.run("held-out", () => commands["held-out"](body as unknown as CommandPayloads["held-out"]));
    if (kind === "start-run") return void launch.send(kind, () => commands["start-run"](body as unknown as CommandPayloads["start-run"]));
    if (kind === "mint-campaign") return void launch.send(kind, () => commands["mint-campaign"](body as unknown as CommandPayloads["mint-campaign"]));
  };
  return (
    <>
      <div className="acts">
        {pressed.map((a, i) => (
          <Button key={i} disabled={busy} onClick={() => press(a)}>
            {a.kind === "held-out" ? "Ask it the examples kept aside" : a.kind === "mint-campaign" ? "Run them once more, to be surer" : actText(a)}
          </Button>
        ))}
      </div>
      {busy && <p role="status">{launch.said ?? "Working…"}</p>}
      <Failure failure={cmd.failure ?? launch.failure} />
    </>
  );
}

/** Whole searches against each other, by what their pick does on examples no search saw. */
function Searches({ h, scope, labels }: { h: HeadToHead; scope: string; labels: ReadonlyMap<string, string> }) {
  const name = (r: HeadToHead["rows"][number]) => r.root_name ?? labels.get(r.campaign_id) ?? r.optimizer;
  const rows: TrackRow[] = h.rows.map((r) => {
    const { bench } = r;
    return {
      key: r.subject,
      label: <strong>{name(r)}</strong>,
      sub: [
        name(r) !== r.optimizer && r.optimizer,
        r.spend_metered && `${r.spend_metered.metered_usd_text} searching`,
        r.calls !== null && count(r.calls, "answer"),
        count(r.rounds, "round"),
      ]
        .filter(Boolean)
        .join(" · "),
      est: bench.selected?.level ?? null,
      from: bench.origin?.level?.value ?? null,
      said: "not checked",
      tone: sideTone(bench.vs_origin),
    };
  });
  const named = new Map(h.rows.map((r) => [r.campaign_id, name(r)]));
  const arm = (a: HeadToHead["contrasts"][number]["a"]) => named.get(a.replicates[0] ?? "") ?? a.optimizer;
  const start = h.rows.find((r) => r.bench.origin?.level)?.bench.origin?.level;
  return (
    <>
      <Track rows={rows} label="What each search found" />
      <p className="quiet">
        Right answers on the examples kept aside{start && `. The tick is the prompt they all began with, ${start.point}`}.
      </p>
      {h.contrasts.length > 0 && (
        <Section title="Is one better?">
          <Lines label="Pair by pair">
            {h.contrasts.map((c, i) => {
              const e = c.lift?.estimate ?? null;
              const reach = e ? Math.max(...[e.value, e.ci_lo ?? e.value, e.ci_hi ?? e.value].map(Math.abs)) * 1.1 || 1 : 1;
              return (
                <Line
                  key={i}
                  title={`${arm(c.b)} against ${arm(c.a)}`}
                  sub={c.lift ? LIFT_SIDE_PLAIN_WORDS[c.lift.side] : c.guard.sentence}
                  value={e?.point ?? "not read"}
                  under={e && <Axis est={e} span={[-reach, reach]} tone={c.lift?.side === "above" ? "gain" : c.lift?.side === "below" ? "loss" : null} />}
                />
              );
            })}
          </Lines>
        </Section>
      )}
      {h.answer && <Settle acts={h.answer.next_acts} scope={scope} />}
      {h.refused_roots.map((r) => (
        <Said {...r.said} key={r.command_id + r.label} />
      ))}
      {h.guard.state !== "controlled" && <Said tone="warn" label="More than the optimizer differs between these runs." sub={h.guard.sentence} detail={[...h.guard.differs_on, ...h.guard.uncontrolled_on].map((d) => d.replaceAll("_", " ")).join(", ") || null} />}
      <Fold title="The verdict, in the exact terms">
        <Said {...h.verdict_line} />
        {h.answer?.said.split("\n").map((l) => <p key={l}>{l}</p>)}
        {h.notes.map((n) => (
          <p key={n} className="quiet">
            {n}
          </p>
        ))}
        {h.rows.map((r) => (
          <Section key={r.subject} title={name(r)}>
            <Facts
              rows={[
                [r.bench_said.label, r.bench_said.value ?? r.bench_said.sub],
                r.bench_said.value !== null && r.bench_said.sub !== null && ["Gained", r.bench_said.sub],
                r.bench.lift_per_usd_text !== null && ["Gained for a dollar", r.bench.lift_per_usd_text],
                r.spend_metered && ["Money", r.spend_metered.billed_beside_incurred],
                r.worked_s !== null && ["Time at work", secs(r.worked_s)],
                r.elects_on !== null && ["Chooses by", r.elects_on],
              ]}
            />
          </Section>
        ))}
      </Fold>
    </>
  );
}

/** Two things read on the same examples: who is ahead, which examples moved, and what differs between them. */
function Pair({ p, a, b }: { p: PairwiseComparison; a: SubjectReading; b: SubjectReading }) {
  const pair = p.hit.state === "read" ? p.hit : p.reading;
  return (
    <Fold title={<>{b.label} against {a.label}: {pair.state === "read" ? pair.headline.estimate.point : "not read"}</>}>
      <Verdict pair={pair} />
      {p.config_keys && (
        <Facts
          rows={[
            ...[...p.config_keys.differs, ...p.config_keys.one_sided].map((k) => [k, `${value(a.config?.[k])} → ${value(b.config?.[k])}`] as const),
            [p.config_keys.differs.length + p.config_keys.one_sided.length === 0 ? "Settings and words" : "The rest", "the same"] as const,
          ]}
        />
      )}
    </Fold>
  );
}

function Board({ ev, labels }: { ev: Evidence; labels: ReadonlyMap<string, string> }) {
  const { metric } = ev;
  const at = new Map(ev.subjects.map((s) => [s.key, { ...s, label: labels.get(s.key) ?? s.label }]));
  return (
    <Section title={metric.spec.label} aside={count(metric.covered_cells.length, "example")}>
      <p className="quiet">{metric.spec.description}</p>
      <Track
        label={metric.spec.label}
        rows={[...at.values()].map((s) => ({
          key: s.key,
          label: s.label,
          sub: [
            s.n_cells !== null && count(s.n_cells, "example"),
            s.human_intervened && "steered by hand",
            s.spend_to_round?.reading.split(" · ")[0],
            s.comparable === false && s.comparable_note,
          ]
            .filter(Boolean)
            .join(" · "),
          est: s.estimate,
          said: "not read",
        }))}
      />
      {metric.pairwise.map((p) => {
        const [a, b] = [at.get(p.subject_a), at.get(p.subject_b)];
        return a && b && <Pair key={`${p.subject_a}${p.subject_b}`} p={p} a={a} b={b} />;
      })}
      {ev.comparability.verdict !== true && <Said tone="warn" label={ev.comparability.note} detail={ev.comparability.roster_note} />}
    </Section>
  );
}

/** What the study reader asks past the answer: any measure, the settings that move with it, which changes helped most. */
function Study({ ev, metric, setMetric, grid, setGrid }: { ev: Evidence; metric: string; setMetric: (m: string) => void; grid: string; setGrid: (g: string) => void }) {
  const text = (id: string) => ev.metric.catalogue.find((m) => m.expression === id || m.key === id);
  const known = ev.metric.catalogue.map((m) => ({ value: m.expression, label: m.label }));
  const chains = ev.subjects.filter((s) => s.winner_chain !== null && s.winner_chain.length > 1);
  return (
    <Fold title="Study it further">
      <div className="stack">
        <Select label="Compare them by" value={text(metric)?.expression ?? ""} options={[...(text(metric) ? [] : [{ value: "", label: metric || "Fitness" }]), ...known]} onPick={setMetric} />
        <Field
          label="Or by a measure of your own"
          value={text(metric) ? "" : metric}
          hint={`From ${ev.metric.namespace.join(", ")}.`}
          placeholder="fitness / total_tokens"
          onCommit={(t) => t.trim() !== "" && setMetric(t.trim())}
        />
      </div>
      {ev.factors.length > 0 && (
        <Section title="What goes with a better number">
          {ev.factors.map((f) => (
            <Fold key={f.key} title={f.key}>
              <Track label={f.key} rows={f.levels.map((l) => ({ key: l.level, label: <span className="clip">{l.level}</span>, sub: count(l.subjects.length, "run"), est: l.estimate }))} />
              {f.note !== "" && <p className="quiet">{f.note}</p>}
              {f.confounded_with.length > 0 && <p className="quiet">It moves together with {f.confounded_with.join(", ")}, so they cannot be told apart.</p>}
            </Fold>
          ))}
          {ev.factors.length > 1 && (
            <Select
              label="Two of them together"
              value={grid}
              options={[{ value: "", label: "none" }, ...ev.factors.flatMap((a, i) => ev.factors.slice(i + 1).map((b) => ({ value: `${a.key},${b.key}`, label: `${a.key} and ${b.key}` })))]}
              onPick={setGrid}
            />
          )}
          {ev.grid && (
            <>
              <Track label={`${ev.grid.row_key} and ${ev.grid.col_key}`} rows={ev.grid.cells.map((c) => ({ key: `${c.row}|${c.col}`, label: `${c.row} · ${c.col}`, est: c.estimate, said: "not run" }))} />
              <p className="quiet">{ev.grid.note}</p>
            </>
          )}
        </Section>
      )}
      {ev.edits.length > 0 && (
        <Section title="Every change they tried, the best first">
          <Lines label="Changes">
            {ev.edits.map((e) => (
              <Line
                key={e.sp_hash}
                mark={e.rank ?? "–"}
                title={`${e.label} of ${e.campaign_label}`}
                sub={e.reading.state === "read" ? LIFT_SIDE_PLAIN_WORDS[e.reading.headline.side] : "Not read against its start."}
                value={e.reading.state === "read" ? e.reading.headline.estimate.point : null}
                href={e.provenance[0] && `#/${encodeURIComponent(`${e.provenance[0].campaign_id}::${e.provenance[0].cycle_id}`)}/version=${encodeURIComponent(`r${e.provenance[0].round}/${e.provenance[0].candidate_id}`)}`}
              />
            ))}
          </Lines>
        </Section>
      )}
      {chains.length > 0 && (
        <Section title="How each search climbed">
          {chains.map((s) => (
            <Fold key={s.key} title={s.label}>
              <Track label={s.label} rows={s.winner_chain!.map((w) => ({ key: w.candidate_id, label: `Round ${w.round}, ${w.label}`, est: w.estimate }))} />
            </Fold>
          ))}
        </Section>
      )}
      <Facts
        rows={[
          ev.power && ["The least difference these examples could show", value(ev.power.min_detectable_effect.toPrecision(2))],
          ev.power && ["The largest there is", value(ev.power.largest_subject_gap.toPrecision(2))],
          ev.power?.cells_for_largest_gap != null && ["Examples it would take to show it", String(ev.power.cells_for_largest_gap)],
          ev.variance && ["How far examples differ", ev.variance.cell_effect_sd_text],
          ev.variance && ["How far the runs differ", ev.variance.subject_effect_sd_text],
          ev.variance && ["What neither explains", ev.variance.residual_sd_text],
          ...ev.subjects.flatMap((s) => (s.ability && "theta" in s.ability ? [[`${s.label}, ability θ`, `${s.ability.theta.toFixed(2)} ± ${s.ability.se.toFixed(2)}`] as const] : [])),
          ...ev.replicates.map((r) => [`Spread between ${count(r.campaign_ids.length, "repeat")}`, value(r.level_spread.toPrecision(2))] as const),
        ]}
      />
      {ev.said.map((s) => (
        <Said {...s} key={s.key} />
      ))}
      {ev.unread_subjects.length > 0 && <p className="quiet">Not read: {ev.unread_subjects.join(", ")}.</p>}
    </Fold>
  );
}

/** Which runs stand in it: any on file, the ones on the same examples first. */
function Pick({ subjects }: { subjects: readonly string[] }) {
  const run = useRun();
  const all = shownData(useRead(hierarchyRead()))?.entries.flatMap((e) => (e.entry_kind === "campaign" && e.facts.lifecycle === "active" ? [e] : [])) ?? [];
  const [find, setFind] = useState("");
  const { held } = useAddress();
  const needle = find.trim().toLowerCase();
  const near = all.filter((c) => tag(c, "dataset") === run.dataset && (needle === "" || c.label.toLowerCase().includes(needle)));
  // The first press takes over what stood by default, so it adds to it and never replaces it.
  const turn = (id: string) => {
    if (held.length === 0) return patch({ held: subjects.includes(id) ? subjects.filter((s) => s !== id) : [...subjects, id] });
    hold(id);
  };
  const others = subjects.filter((s) => !near.some((c) => c.address === s));
  return (
    <Fold title={`Choose what to compare, ${subjects.length} now`} open={subjects.length < 2}>
      {all.length > 12 && <Field label="Find a run" value={find} onType={setFind} onCommit={setFind} />}
      {others.map((s) => (
        <Tick key={s} label={<>A version, <code>{s.split("/").slice(-2).join("/")}</code></>} checked onTick={() => turn(s)} />
      ))}
      {near.map((c) => (
        <Tick
          key={c.address}
          label={
            <>
              {c.label} <span className="line-sub">{[tag(c, "optimizer"), c.figures[0]?.value].filter(Boolean).join(" · ")}</span>
            </>
          }
          checked={subjects.includes(c.address)}
          onTick={() => turn(c.address)}
        />
      ))}
      {held.length > 0 && <Button onClick={() => patch({ held: [] })}>Back to the ones run together</Button>}
    </Fold>
  );
}

/** Runs or versions side by side. Unasked it shows the ones started together; any other choice is in the address. */
export function CompareSheet() {
  const run = useRun();
  const { held } = useAddress();
  const [metric, setMetric] = useState("");
  const [grid, setGrid] = useState("");
  const list = shownData(useRead(hierarchyRead()));
  const labels = new Map(list?.entries.map((e) => [e.address, e.label]));
  const group = tag(run.campaign, "campaign");
  const together = list?.entries.flatMap((e) => (e.entry_kind === "campaign" && group !== null && tag(e, "campaign") === group ? [e.address] : [])) ?? [];
  const subjects = held.length > 0 ? held : together.length > 0 ? together : [run.campaign.address];
  const read = useRead(
    subjects.length > 1
      ? evidenceRead(subjects, { ranking: true, winnerChain: true, config: true, ...(metric && { metric }), ...(grid && { grid }) }, run.dash?.live === true)
      : null,
  );
  return (
    <Sheet title="Compare" aside={subjects.length > 1 ? `${subjects.length} side by side` : undefined}>
      {subjects.length > 1 && (
        <Reading read={read} what="them side by side">
          {(ev) => (
            <>
              {ev.head_to_head && ev.head_to_head.rows.length > 1 && <Searches h={ev.head_to_head} scope={run.address} labels={labels} />}
              {!ev.head_to_head || ev.head_to_head.rows.length < 2 || metric !== "" ? (
                <Board ev={ev} labels={labels} />
              ) : (
                <Fold title="The same on the examples they searched on">
                  <Board ev={ev} labels={labels} />
                </Fold>
              )}
              <Study ev={ev} metric={metric} setMetric={setMetric} grid={grid} setGrid={setGrid} />
            </>
          )}
        </Reading>
      )}
      <Pick subjects={subjects} />
      {subjects.length < 2 && <p className="quiet">Tick one more to see them side by side. To run several optimizers on the same examples, start a new search and add them under “Compare optimizers”.</p>}
    </Sheet>
  );
}
