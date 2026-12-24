import { useViewedLineage } from "@/lib/state/lineage";
import { searchpointText } from "@/lib/derivations";
import { useRound } from "@/lib/hooks/useRound";
import { pickCandidate, useAt, useViewedListing } from "@/lib/state/workspace";
import { Button, Copy, Said } from "@/components/ui";
import type { Scene } from "@/components/picture/useScene";

// What came out and how sure, in one sentence composed of served figures, and the prompt that did it. `still` draws no control.
export function Headline({ scene, still = false }: { scene: Scene; still?: boolean }) {
  const { lead, columns, cycle, dash, address } = scene;
  const start = columns.find((c) => c.round === 0) ?? null;
  const bench = cycle?.facts.bench ?? null;
  const standing = cycle?.facts.standing ?? null;
  const { readUnder } = useViewedLineage();
  const round = useRound(lead ? address : null, lead?.round ?? null);
  const cfg = lead ? round.cfg(lead.arm, lead.label) : null;
  const listing = useViewedListing();
  const at = useAt();
  const task = cycle?.facts.task ?? listing?.label ?? "This run";
  const own = standing?.vs_origin.state === "read" ? standing.vs_origin.headline : null;
  const grade = bench?.state === "read" && bench.vs_origin.state === "read" ? bench.vs_origin.headline : null;
  const read = grade ?? own;
  const n = grade && bench?.vs_origin.state === "read" ? bench.vs_origin.coverage.shared : null;
  const better = read?.side === "above";
  // Only a rate is a share of right answers; a run that measures whole runs has a score.
  const right = lead?.level?.unit === "rate" ? " right" : "";

  return (
    <header className="head">
      <h1>
        {read && lead ? (
          <>
            {better ? <em>{read.rate_b_text}{right}</em> : `${read.rate_b_text}${right}`}
            {read.rate_a_text === read.rate_b_text ? ", as at the start" : `${better ? ", up from " : read.side === "below" ? ", down from " : ", from "}${read.rate_a_text}`}
          </>
        ) : start?.level ? (
          start.level.unit === "rate" ? `The start gets ${start.level.point} right` : `The start scores ${start.level.point}`
        ) : columns.length > 0 ? (
          "Measuring where it starts"
        ) : (
          task
        )}
      </h1>
      <p>
        {grade ? (
          <>
            On {n} examples nothing had seen before. {better ? "The gain holds: " : read?.side === "below" ? "It got worse: " : "It may still be chance: "}
            {grade.estimate.text}.
          </>
        ) : read && lead ? (
          <>
            {better ? "Ahead by more than chance, " : read.side === "below" ? "Behind the start, " : "It may still be chance, "}
            {read.estimate.text}, on the examples of the race.
          </>
        ) : dash?.live ? (
          `${columns.length} candidate${columns.length === 1 ? "" : "s"} so far. Each answer appears below as it lands.`
        ) : (
          "Nothing has beaten the start."
        )}
        {readUnder && at === null && <> <Said said={readUnder} /></>}
      </p>
      {!still && <div className="acts">
        {cfg && lead && (
          <>
            <Copy data={searchpointText(cfg)} variant="primary">{lead === start ? "Copy its prompt" : "Copy the best prompt"}</Copy>
            <Button onClick={() => pickCandidate({ round: lead.round, arm: lead.arm })}>Read it</Button>
          </>
        )}
        {!lead && start && <Button onClick={() => pickCandidate({ round: start.round, arm: start.arm })}>Read the start</Button>}
      </div>}
    </header>
  );
}
