import { DataTable, Empty, type Column } from "@/components/ui";
import { measured } from "@/components/measurements/columns";
import type { Evidence, MeasuredLift, PairwiseComparison } from "@/lib/api/types";
import { readPaired } from "@/lib/derivations";
import { PLACEHOLDER, fmtPValue } from "@/lib/format";
import { EvidenceSaid } from "./EvidenceSaid";

export function PairwisePanel({ evidence }: { evidence: Evidence }) {
  const rows = evidence.metric.pairwise;
  const names = new Map(evidence.subjects.map((s) => [s.key, s.label]));
  if (rows.length === 0) {
    return (
      <Empty>
        {evidence.subjects_read < 2
          ? "One subject read — a pairwise comparison needs two."
          : "Fewer than two subjects here carry a cell this metric scored, so there is no pair to list. A metric only some of them carry leaves the rest with none."}
      </Empty>
    );
  }
  return (
    <>
      <DataTable ariaLabel="Pairwise comparisons" columns={pairColumns(names)} rows={rows} getRowId={(row) => `${row.subject_a}|${row.subject_b}`} />
      <p className="note-lede">
        Each lift is the mean of <code>b − a</code> over the cells both subjects scored — pairing removes cell
        difficulty rather than carrying it as noise.
      </p>
      <EvidenceSaid evidence={evidence} keys={(k) => k === "pairs"} />
      <p className="note-info">
        It does not correct across metrics. If you tried several and kept the tightest, the interval you are reading
        is optimistic by an amount nothing here can compute.
      </p>
      <p className="note-info">
        The interval and <code>p</code> are Student-t on the per-cell differences. <code>p floor</code> is the
        smallest <code>p</code> an exact sign test can reach on the cells that differ: a <code>p</code> below it
        claims more than those cells can show.
      </p>
    </>
  );
}

const liftOf = (row: PairwiseComparison): MeasuredLift | null => {
  const pair = readPaired(row.reading);
  return pair.read ? pair.lift : null;
};

function pairColumns(names: ReadonlyMap<string, string>): Column<PairwiseComparison>[] {
  // A pair names served subjects; a key the roster lacks is shown whole.
  const subject = (key: string) => <code title={key}>{names.get(key) ?? key}</code>;
  const num = (id: string, label: string, value: (lift: MeasuredLift) => string): Column<PairwiseComparison> => ({
    id,
    label,
    width: "12ch",
    align: "end",
    cell: (row) => {
      const lift = liftOf(row);
      return <span className="l4-num">{lift ? value(lift) : PLACEHOLDER}</span>;
    },
  });
  return [
    {
      id: "pair",
      label: "pair",
      width: "minmax(16ch, 1fr)",
      cell: (row) => (
        <>
          {subject(row.subject_a)} → {subject(row.subject_b)}
        </>
      ),
    },
    measured("lift", (row) => ({ reading: row.reading, reference: null }), "b − a · 95% CI"),
    measured("cells", (row) => {
      const pair = readPaired(row.reading);
      return pair.read ? pair.cells : null;
    }),
    num("p", "p", (lift) => fmtPValue(lift.p_value)),
    num("p-holm", "p (Holm)", (lift) => fmtPValue(lift.family?.p_adjusted ?? null)),
    num("p-floor", "p floor", (lift) => lift.p_floor.toPrecision(2)),
  ];
}
