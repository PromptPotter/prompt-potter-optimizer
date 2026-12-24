import { useState } from "react";
import { Button, Choice, Failure, Field, Fold, Line, Lines, Said, Section, SQUARE, Sheet, Strip, Track, useOpen, type Square, type TrackRow } from "@/components/ui";
import { commands } from "@/lib/api";
import {
  ARM_END_PLAIN_WORDS,
  PHASE_DOING_WORDS,
  RANK_MOVE_INFO,
  ROUND_ADVANCE_PLAIN_WORDS,
  type HierarchyCandidate,
  type LiveCandidate,
} from "@/lib/api/types";
import { useCommand } from "@/lib/hooks/useCommand";
import { go, hold, patch, useAddress } from "@/lib/nav";
import { count, versionName } from "@/lib/format";
import { below, candidatesOf, leaderOf, useRun, type Run } from "@/lib/state/run";
import { sideTone } from "./Verdict";

/** One order of examples for every version of the round, so a column of squares is one example. */
function orderOf(arms: readonly LiveCandidate[], next: readonly number[]): number[] {
  return [...new Set([...arms.flatMap((a) => a.samples.map((s) => s.position)), ...next])];
}

function squaresOf(arm: LiveCandidate, order: readonly number[], asking: number | null): Square[] {
  const got = new Map(arm.samples.map((s) => [s.position, SQUARE[s.status]]));
  const over = arm.reading.end !== null;
  const open = new Set(arm.open_cells);
  const drawn = order.map((p): Square => got.get(p) ?? (over ? "out" : open.has(p) || p === asking ? "now" : "waiting"));
  const { expected } = arm.reading.samples;
  return expected === null || expected <= drawn.length ? drawn : [...drawn, ...Array<Square>(expected - drawn.length).fill(over ? "out" : "waiting")];
}

/** The versions being tried now: each a sentence whose squares fill, one dropped fading with its reason. */
export function Race() {
  const run = useRun();
  const { dash } = run;
  const skip = useCommand<"skip">("race", run.address);
  if (!dash) return null;
  const { candidates, round } = dash.current_round;
  const walk = dash.walk;
  const order = orderOf(candidates, walk?.ids ?? []);
  if (candidates.length === 0)
    return (
      <p className="waiting" role="status">
        {PHASE_DOING_WORDS[dash.phase]}
      </p>
    );
  return (
    <Section
      title={round === 0 ? "Your prompt, on your examples" : count(candidates.length, "new version")}
      aside={round === 0 ? undefined : "filled: right, hollow: wrong"}
    >
      <Lines label="Being tried now">
        {candidates.map((c) => {
          const { arm, end, own, samples, state } = c.reading;
          const asking = walk?.key.endsWith(`:${arm.key}`) || walk?.key.endsWith(`:${c.reading.sp_hash}`) ? (walk.ids[walk.cursor] ?? null) : null;
          return (
            <Line
              key={arm.key}
              faded={end !== null}
              title={<span className="clip">{c.reading.changes_description || (round === 0 ? "Exactly as you gave it" : versionName(arm.label))}</span>}
              sub={end ? ARM_END_PLAIN_WORDS[end] : samples.scored === null ? null : `${samples.scored} of ${samples.expected ?? "?"} asked`}
              value={own?.fitness?.point ?? (state === "proposed" ? "" : "…")}
              under={<Strip squares={squaresOf(c, order, asking)} label={`${samples.scored ?? "none"} of ${samples.expected ?? "?"} examples asked`} />}
              to={["version", `r${arm.round}/${arm.key}`]}
              side={
                end === null && state === "measuring" && round > 0 && run.may("skip-searchpoint") && dash.skip_refusal === "" ? (
                  <Button
                    disabled={skip.pending !== null}
                    aria-label={`Stop trying ${versionName(arm.label)}`}
                    onClick={() => void skip.run("skip", () => commands["skip-searchpoint"]({ address: run.address, candidate_id: arm.key }))}
                  >
                    Skip
                  </Button>
                ) : undefined
              }
            />
          );
        })}
      </Lines>
      <Failure failure={skip.failure} />
    </Section>
  );
}

const rowOf = (run: Run, v: HierarchyCandidate, leads: boolean): TrackRow => {
  const { reading } = v.facts;
  const vs = reading.vs_reference;
  const own = reading.own?.fitness ?? null;
  return {
    key: v.address,
    label: <span className="clip">{v.facts.standing === "origin" ? "Your prompt" : reading.changes_description || versionName(v.label)}</span>,
    sub: [
      versionName(v.label),
      leads && "what the run stands on",
      reading.end && ARM_END_PLAIN_WORDS[reading.end],
      run.seen.lens !== null && v.facts.lens_value_text,
      v.facts.lens_rank_move && v.facts.lens_rank_move !== "unchanged" && RANK_MOVE_INFO[v.facts.lens_rank_move].word,
    ]
      .filter(Boolean)
      .join(" · "),
    est: own,
    from: vs?.state === "read" ? vs.headline.rate_a : null,
    tone: sideTone(vs),
    to: ["version", below(v.address)],
    faded: reading.end !== null,
  };
};

/** Other ways to read the same measurements. Nothing here is asked anew, and nothing computed on the page. */
function Another() {
  const run = useRun();
  const { lens, samples, held } = useAddress();
  const parts = run.dash?.graded_parts;
  const shift = run.cycle.facts.deep?.lens_shift;
  const fork = run.cycle.facts.deep?.lens_fork;
  const lay = (text: string) => {
    const typed = text.trim();
    const served = run.dash?.composite_formula ?? null;
    patch({ lens: typed === "" || typed === served ? null : typed.includes(":") ? typed : parts ? `evaluator:${parts.composite}=${typed}` : typed });
  };
  return (
    <Fold title="Read them another way" open={lens !== null || samples !== null}>
      <Field
        label="What if they were scored by"
        value={lens?.replace(/^evaluator:[^=]*=/, "") ?? run.dash?.composite_formula ?? ""}
        onCommit={lay}
        hint="A formula over what was measured. Costs nothing."
      />
      {parts && parts.fitness !== parts.composite && <Button onClick={() => lay(parts.fitness)}>By right answers alone</Button>}
      <Field
        label="Only on these examples"
        value={samples?.join(", ") ?? ""}
        placeholder="all of them"
        check={(t) => (/^[\s\d,]*$/.test(t) ? null : "Numbers with commas between, like 3, 17, 40.")}
        onCommit={(t) => {
          const ids = t.split(",").map((x) => x.trim()).filter(Boolean).map(Number);
          patch({ samples: ids.length > 0 ? ids : null });
        }}
      />
      {shift && <Said {...shift.top} />}
      {shift?.moves.map((m) => <p key={m.key} className="quiet">{m.label} {m.value}</p>)}
      {fork && <Said {...fork.lede} />}
      {held.length > 0 && <p className="quiet">{count(held.length, "version")} held to compare.</p>}
    </Fold>
  );
}

export function VersionsSheet() {
  const run = useRun();
  const open = useOpen();
  const [only, setOnly] = useState<"all" | "line">("all");
  const { held } = useAddress();
  const leader = leaderOf(run);
  const line = new Set(leader?.facts.main_line.flatMap((s) => s.candidates));
  const rounds = run.cycle.children.filter((c) => c.entry_kind === "round").toReversed();
  const flying = run.dash?.live === true ? run.dash.current_round : null;
  const others = run.campaign.children.filter((c) => c.address !== run.address);
  const served = new Map(run.dash?.rounds.map((r) => [r.round, r]));
  return (
    <Sheet
      title={flying ? "Being tried now" : "Every version tried"}
      foot={
        held.length > 0 ? (
          <a className="btn main" {...open("compare")}>
            Compare {held.length + 1}
          </a>
        ) : undefined
      }
    >
      {flying && <Race />}
      {rounds.length > 0 && (
        <Choice
          label="Which versions"
          options={[
            { value: "all", label: "All" },
            { value: "line", label: "The ones it kept" },
          ]}
          value={only}
          onPick={setOnly}
        />
      )}
      {rounds.map((r) => {
        const shown = r.children.filter((v) => only === "all" || line.has(v.address));
        const advance = served.get(r.facts.round)?.advance;
        if (shown.length === 0 || r.facts.round === flying?.round) return null;
        return (
          <Section
            key={r.address}
            title={r.facts.round === 0 ? "The start" : `Round ${r.facts.round}`}
            aside={advance && r.facts.round > 0 ? ROUND_ADVANCE_PLAIN_WORDS[advance] : undefined}
          >
            <Track label={`Round ${r.facts.round}`} rows={shown.map((v) => rowOf(run, v, v === leader))} />
          </Section>
        );
      })}
      <Another />
      {others.length > 0 && (
        <Section title="Other searches from this start">
          <Lines>
            {others.map((c) => (
              <Line
                key={c.address}
                mark={c.state.status.glyph}
                title={c.facts.spawn?.said.label ?? c.label}
                sub={c.climb?.label}
                value={c.figures.find((f) => f.key === "bench")?.value}
                onPress={() => go({ run: c.address })}
              />
            ))}
          </Lines>
        </Section>
      )}
      {candidatesOf(run.cycle).length > 1 && leader && (
        <Button onClick={() => hold(leader.address)}>
          {held.includes(leader.address) ? "Let the best one go" : "Hold the best one to compare it with another run"}
        </Button>
      )}
    </Sheet>
  );
}
