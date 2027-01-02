import { READING_STATE_INFO, type ArmReading, type CellRow, type DatasetItem, type MeasuredLift, type SubjectReading } from "@/lib/api/types";
import { liftOf } from "@/lib/derivations";
import { useCells } from "@/lib/hooks/useCells";
import { useLeaderEvidence } from "@/lib/hooks/useLeaderEvidence";
import { failureOf, readyData, shownData } from "@/lib/hooks/useRead";
import { cx } from "@/lib/cx";
import { DataTable, FailureLine, HoverCard, Term, type Column } from "@/components/ui";
import { PLACEHOLDER, fmtSampleTag } from "@/lib/format";

// Which answers turned against the start's, on the questions both answered: each row that did, behind its count. Where
// neither has one right, as where a cell is a score and no answer, what the score did.
export function SubjectFlips({ of }: { of: string }) {
  const { read, roster } = useLeaderEvidence();
  const evidence = readyData(read);
  const vsOrigin = evidence?.metric.pairwise.find((p) => p.subject_a === roster[0]?.subject && p.subject_b === of);
  if (!evidence || !vsOrigin) return null;
  const readingOf = (key: string) => evidence.subjects.find((s) => s.key === key) ?? null;
  const after = readingOf(of);
  if (vsOrigin.hit.state !== "read") {
    const { label, sentence, fault } = READING_STATE_INFO[vsOrigin.hit.state];
    return fault && <div className="subject-flips"><Term content={sentence}>against the start: {label}</Term></div>;
  }
  const { headline: hit } = vsOrigin.hit;
  const { coverage, headline } = hit.rate_a === 0 && hit.rate_b === 0 && vsOrigin.reading.state === "read" ? vsOrigin.reading : vsOrigin.hit;
  const left = [
    ...(coverage.excluded_unscored > 0 ? [`${coverage.excluded_unscored} unscored`] : []),
    ...(coverage.excluded_faulted > 0 ? [`${coverage.excluded_faulted} faulted`] : []),
  ];
  const running = after?.status === "proposed" || after?.status === "measuring";
  const said = [
    `On the ${coverage.scored} questions both answered${left.length > 0 ? ` (left out: ${left.join(", ")})` : ""}.`,
    ...(running ? [`So far it answered ${after.n_cells} of ${after.expected_samples ?? "?"}.`] : []),
  ];
  return <Flips lift={headline} against="the start" said={said.join(" ")} rows={{ ...vsOrigin, arms: { before: readingOf(vsOrigin.subject_a), after } }} />;
}

// The same as its round read it, against the one it was judged by: counts, whose rows no read names.
export function RoundFlips({ reading: { vs_reference } }: { reading: ArmReading }) {
  const lift = liftOf(vs_reference);
  const against = vs_reference?.state === "read" ? vs_reference.a.address.arm : null;
  if (lift === null || against === null) return null;
  return <Flips lift={lift} said={`Against ${against.round === 0 ? "the start" : against.label}, on the ${lift.estimate.n} questions of its round, which both answered.`} />;
}

// The two points whose cells the flips are read off, each where it ran.
type FlipArms = { before: SubjectReading | null; after: SubjectReading | null };

const cellsOf = (s: SubjectReading | null) =>
  s && { address: s.cycle.address, candidateId: s.candidate_id, round: s.round, scope: "cycle" as const };

interface Flip {
  key: string;
  item: DatasetItem | undefined;
  was: CellRow | undefined;
  now: CellRow | undefined;
}

// "∅" is an answer read empty; a cell not read, its read loading or failed, is the placeholder.
const answered = (cell: CellRow | undefined) => (cell === undefined ? PLACEHOLDER : cell.predicted || "∅");

const FLIP_COLUMNS: readonly Column<Flip>[] = [
  { id: "sample", label: "sample", width: "6ch", cell: (f) => (f.item === undefined ? "#—" : fmtSampleTag(f.item.position)) },
  { id: "was", label: "start", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => answered(f.was) },
  { id: "now", label: "now", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => answered(f.now) },
  { id: "want", label: "want", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => f.item?.ground_truth ?? "—" },
];

function Flips({ lift: { flips, measurand }, against, said, rows }: { lift: MeasuredLift; against?: string; said: string; rows?: { gained: string[]; lost: string[]; arms: FlipArms } }) {
  const turned = (kind: "gained" | "lost", label: string) => {
    const counted = (
      <span className={cx("subject-flip-line", `is-${kind}`, rows && "is-listed")}>
        <strong>{flips[kind]}</strong> {label}
      </span>
    );
    return rows && rows[kind].length > 0 ? (
      <HoverCard className="subject-flip-card" content={<FlipList keys={rows[kind]} arms={rows.arms} />} focusable>
        {counted}
      </HoverCard>
    ) : (
      counted
    );
  };
  return (
    <div className="subject-flips">
      {against && <span>against {against}</span>}
      {turned("gained", measurand.binary ? "now right" : "scored higher")}
      {turned("lost", measurand.binary ? "now wrong" : "scored lower")}
      <Term content={said}>{flips.unchanged} the same</Term>
    </div>
  );
}

function bySlot(cells: readonly CellRow[]): Map<number, CellRow> {
  return new Map(cells.map((c) => [c.position, c]));
}

// Mounted only while the card is open, so the two reads cost nothing until a hover asks.
function FlipList({ keys, arms }: { keys: string[]; arms: FlipArms }) {
  const was = useCells(cellsOf(arms.before));
  const now = useCells(cellsOf(arms.after));
  const wasBody = shownData(was.read);
  const nowBody = shownData(now.read);
  const item = new Map(
    [...(wasBody?.samples ?? []), ...(nowBody?.samples ?? [])].map((it) => [it.sample_key, it]),
  );
  const wasAt = bySlot(wasBody?.cells ?? []);
  const nowAt = bySlot(nowBody?.cells ?? []);
  return (
    <>
      <FailureLine
        failure={failureOf(was.read) ?? failureOf(now.read)}
        lead="Could not read the flipped cells."
      />
      <DataTable
        ariaLabel="The rows that changed hands"
        columns={FLIP_COLUMNS}
        rows={keys.map((key): Flip => {
          const it = item.get(key);
          return { key, item: it, was: it && wasAt.get(it.position), now: it && nowAt.get(it.position) };
        })}
        getRowId={(f) => f.key}
      />
    </>
  );
}
