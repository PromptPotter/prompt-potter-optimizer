import { useMemo } from "react";
import { commands } from "@/lib/api";
import { HEALTH_CAUSE_INFO, PRECISION_VERDICT_ADVICE, ROUND_ADVANCE_INFO, THETA_CAVEAT_INFO, type ServedDashboard } from "@/lib/api/types";
import { refusalText, servedArm, stopNote } from "@/lib/derivations";
import { fmtDuration } from "@/lib/format";
import { useCommand } from "@/lib/hooks/useCommand";
import { useRound } from "@/lib/hooks/useRound";
import { navigate, openDoc, pickCandidate, setViewKeys, useAt } from "@/lib/state/workspace";
import { useViewedLineage } from "@/lib/state/lineage";
import { Button, FailureLine, Fold, Rows, Said, type RowItem } from "@/components/ui";
import type { Column } from "@/components/picture/columns";
import type { Scene } from "@/components/picture/useScene";
import { movesOf } from "./Candidate";
import { Doc, Pair, Part, Prompt } from "./parts";
import { GradeBench } from "./Verify";

const columnItem = (scene: Scene, c: Column): RowItem => {
  const parent = scene.columns.find((p) => p.address === c.parent);
  const moves = parent ? movesOf(scene, c, parent) : null;
  return {
    key: c.address,
    mark: c.lead ? "★" : c.reading.state === "cut" ? "–" : "",
    label: c.round === 0 ? "Where the run started" : c.reading.changes_description || "Being written…",
    value: c.level?.point ?? (c.live ? "measuring" : "–"),
    note: `${c.label}${parent ? ` from ${parent.label}` : ""}${moves && moves.gained.length + moves.lost.length > 0 ? ` · ${moves.gained.length} fixed, ${moves.lost.length} broken` : ""}${c.reading.state === "cut" ? " · stopped early" : ""}`,
    on: c === scene.picked,
    onPress: () => pickCandidate({ round: c.round, arm: c.arm }),
  };
};

// What came out, how sure, and the way there.
export function RunDoc({ scene }: { scene: Scene }) {
  const { cycle, dash, lead, columns, address } = scene;
  const at = useAt();
  const start = columns.find((c) => c.round === 0) ?? null;
  const round = useRound(lead ? address : null, lead?.round ?? null);
  const first = useRound(start ? address : null, start ? 0 : null);
  const prompts = lead ? servedArm(round.arms, lead.arm)?.prompts : null;
  const was = start ? servedArm(first.arms, start.arm)?.prompts : null;
  const standing = cycle?.facts.standing ?? null;
  const bench = cycle?.facts.bench ?? null;
  const spine = columns.filter((c) => c.spine);
  const cut = columns.filter((c) => c.reading.state === "cut").length;
  const { tree } = useViewedLineage();
  const stubs = tree?.facts.deep?.deletable_stubs;
  const cleanup = useCommand<"cleanup-empty-cycles">("lineage-cleanup", tree?.address ?? null);
  const kin = useMemo(() => (tree?.children ?? []).filter((c) => c.address !== address), [tree, address]);

  return (
    <Doc title={!lead ? (dash?.live ? "First, how good the start is" : "Nothing has been decided") : lead === start ? (dash?.live ? "Nothing beats the start yet" : "Nothing beat the start") : bench?.state === "read" ? "Did it get better?" : "Is it getting better?"}>
      {bench && lead && lead !== start && (
        <section>
          {bench.state === "read" ? (
            <Pair pair={bench.vs_origin} from="at the start" to="now" />
          ) : (
            standing && standing.selection && <Pair pair={standing.vs_origin} from="at the start" to="now" />
          )}
          <p className="quiet">
            {bench.state === "read"
              ? "These examples were held out: neither the optimizer nor the race ever saw them."
              : standing?.selection ? "This is read on examples the race used, so it can flatter. Held-out examples settle it." : null}
          </p>
          <GradeBench />
        </section>
      )}
      {!lead && <p>{refusalText(dash?.admission.refusal ?? null) ?? "Every candidate is held against it. They appear in the picture as they are written, and each answer as it lands."}</p>}
      {lead && lead !== start && prompts && (
        <Part title={`The best prompt so far, ${lead.label}, and what changed since the start`}>
          <Prompt prompts={prompts} before={was} />
        </Part>
      )}
      {spine.length > 1 && (
        <Part title="How it got there">
          <Rows items={spine.map((c) => columnItem(scene, c))} />
        </Part>
      )}
      <Part title="Where the run stands">
        {dash?.stop && at === null && <p>{stopNote(dash.stop, dash.admission.stop_acts)}</p>}
        {cycle?.climb && <p><Said said={cycle.climb} full /></p>}
        {cycle?.state.intervened && <p className="quiet">Somebody steered this run by hand, so it cannot be repeated exactly.</p>}
        <Rows
          items={[
            { key: "tried", label: "Candidates tried", value: columns.length, note: cut > 0 ? `${cut} stopped early, once the race had seen enough` : null },
            { key: "rounds", label: "Rounds closed", value: standing?.rounds_closed ?? "–", note: standing && standing.rounds_closed > 0 ? `${standing.improved} found a better candidate, ${standing.advanced} beyond doubt` : null },
            { key: "spent", label: "Spent", value: dash?.spend_metered.billed_usd_text ?? "–", onPress: () => openDoc("bill") },
            { key: "worked", label: "Worked", value: fmtDuration(standing?.worked_s ?? null) },
          ]}
        />
      </Part>
      {kin.length > 0 && (
        <Part title="Other branches of this run">
          <Rows items={kin.map((c) => ({ key: c.address, label: c.label, value: c.state.status.label, note: c.climb?.label ?? c.facts.mint, onPress: () => navigate({ cycle: c.address }) }))} />
          {tree && stubs !== undefined && stubs > 0 && (
            <Button disabled={cleanup.pending !== null} onClick={() => void cleanup.run("cleanup-empty-cycles", () => commands["cleanup-empty-cycles"]({ address: tree.facts.root }))}>
              Delete {stubs === 1 ? "the branch" : `the ${stubs} branches`} that never ran
            </Button>
          )}
          <FailureLine failure={cleanup.failure} />
        </Part>
      )}
    </Doc>
  );
}

type Round = ServedDashboard["rounds"][number];

function Health({ round }: { round: Round }) {
  const { reading, origin } = round.health;
  if (!reading && !origin) return null;
  const cause = reading ? HEALTH_CAUSE_INFO[reading.cause] : null;
  return (
    <Part title="Something went wrong here">
      {origin && <p><Said said={origin} full /></p>}
      {cause && <p><b>{cause.title}.</b> {cause.remedy}</p>}
    </Part>
  );
}

export function RoundDoc({ scene, round }: { scene: Scene; round: number }) {
  const own = scene.columns.filter((c) => c.round === round);
  const served = scene.dash?.rounds.find((r) => r.round === round) ?? null;
  const last = Math.max(...scene.columns.map((c) => c.round), 0);
  const notes = served?.optimizer_facts ?? [];
  return (
    <Doc
      title={round === 0 ? "The start was measured first" : !served ? `Round ${round} is under way` : `Round ${round}: ${ROUND_ADVANCE_INFO[served.advance ?? "unread"].label}`}
      lead={
        <>
          {round > 0 && served && <p>{ROUND_ADVANCE_INFO[served.advance ?? "unread"].sentence}</p>}
          {served?.decided_on && <p>{served.decided_on}</p>}
          <div className="acts">
            {round > 0 && <Button onClick={() => openDoc("steps", String(round))}>What the optimizer did before it</Button>}
            <Button variant="plain" onClick={() => openDoc("bill", String(round))}>What it cost</Button>
          </div>
        </>
      }
    >
      {served && <Health round={served} />}
      {served?.crown && (
        <Part title="Its best against the one it had to beat">
          <Pair pair={served.crown} from="before" to="with the change" />
          {served.hold_up && <p>Read on every example the two have met since: <b>{served.hold_up.text}</b>.</p>}
          {served.hold_withheld && <p className="quiet">{THETA_CAVEAT_INFO[served.hold_withheld].label}</p>}
        </Part>
      )}
      <Part title={round === 0 ? "The start" : `Its ${own.length} candidates`}>
        <Rows items={own.map((c) => columnItem(scene, c))} empty="Its candidates are still being written." />
      </Part>
      {notes.length > 0 && (
        <Fold title="The optimizer's own notes on this round">
          {served?.panel_precision_verdict && <p>{PRECISION_VERDICT_ADVICE[served.panel_precision_verdict]}</p>}
          {notes.filter((f) => f.kind === "note").map((f) => <pre key={f.key} className="raw">{f.text}</pre>)}
          <Rows items={notes.filter((f) => f.kind === "stat").map((f) => ({ key: f.key, label: f.label, value: f.text }))} />
        </Fold>
      )}
      <nav className="doc-nav" aria-label="Neighbours">
        <Button variant="plain" disabled={round <= 0} onClick={() => setViewKeys({ round: round - 1 })}>‹ {round <= 1 ? "Start" : `Round ${round - 1}`}</Button>
        <Button variant="plain" disabled={round >= last} onClick={() => setViewKeys({ round: round + 1 })}>Round {round + 1} ›</Button>
      </nav>
    </Doc>
  );
}
