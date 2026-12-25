import type { PairwiseComparison, CellRow, DatasetItem } from "@/lib/api/types";
import { useCells } from "@/lib/hooks/useCells";
import { failureOf, shownData } from "@/lib/hooks/useRead";
import { cx } from "@/lib/cx";
import { DataTable, FailureLine, HoverCard, type Column } from "@/components/ui";
import { PLACEHOLDER, fmtSampleTag } from "@/lib/format";

// A point whose cells a flip is read off, on the cycle that measured it.
export interface FlipPoint {
  address: string;
  round: number;
  key: string;
}

export function SubjectFlips({
  vsOrigin,
  partial,
  before,
  after,
}: {
  vsOrigin: PairwiseComparison | null;
  partial: { scored: number | null; expected: number | null } | null;
  // The two points whose cells the flips are read off, each where it ran.
  before: FlipPoint | null;
  after: FlipPoint | null;
}) {
  if (!vsOrigin || vsOrigin.hit.state !== "read") return null;
  const { flips: counts } = vsOrigin.hit.headline;
  const { coverage } = vsOrigin.hit;
  const { gained, lost } = vsOrigin;
  const arms = { before, after };
  return (
    <div className="subject-flips">
      <span className="subject-flip-ref">vs origin</span>
      <FlipSep />
      <span className="subject-flip-total">
        {coverage.scored} both measured
        {coverage.excluded_unscored + coverage.excluded_faulted > 0
          ? ` (left out: ${coverage.excluded_unscored} unscored, ${coverage.excluded_faulted} faulted)`
          : ""}
        {partial
          ? ` — scoring, ${partial.scored ?? "?"}${partial.expected === null ? "" : ` of ${partial.expected}`} so far`
          : ""}
      </span>
      {gained.length > 0 ? <FlipKeys label="now right" kind="gained" keys={gained} arms={arms} /> : null}
      {lost.length > 0 ? <FlipKeys label="now wrong" kind="lost" keys={lost} arms={arms} /> : null}
      <FlipSep />
      <span className="subject-flip-same">
        {gained.length + lost.length === 0
          ? "no row changed hands — the lift is elsewhere"
          : `${counts.unchanged} unchanged`}
      </span>
    </div>
  );
}

// Carried by the segment that FOLLOWS it, so a segment rendering nothing takes its separator along.
function FlipSep() {
  return (
    <span className="subject-flip-sep" aria-hidden="true">
      ·
    </span>
  );
}

type FlipArms = { before: FlipPoint | null; after: FlipPoint | null };

const cellsOf = (p: FlipPoint | null) =>
  p && { address: p.address, candidateId: p.key, round: p.round, scope: "cycle" as const };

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
  { id: "was", label: "origin", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => answered(f.was) },
  { id: "now", label: "now", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => answered(f.now) },
  { id: "want", label: "want", width: "minmax(8ch, 1fr)", wrap: true, cell: (f) => f.item?.ground_truth ?? "—" },
];

function FlipKeys({
  label,
  kind,
  keys,
  arms,
}: {
  label: string;
  kind: "gained" | "lost";
  keys: string[];
  arms: FlipArms;
}) {
  return (
    <>
      <FlipSep />
      <HoverCard className="subject-flip-card" content={<FlipList keys={keys} arms={arms} />} focusable>
        <span className={cx("subject-flip-line", `is-${kind}`)}>
          <strong>{keys.length}</strong> {label}
        </span>
      </HoverCard>
    </>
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
