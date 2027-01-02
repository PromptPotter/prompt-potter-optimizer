import { ChangeList } from "@/components/setting/Changed";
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
    return <Empty>This table needs two points of one search. Campaigns compare in the head-to-head.</Empty>;
  }
  return (
    <>
      <DataTable ariaLabel="Pairwise comparisons" columns={pairColumns(names)} rows={rows} getRowId={(row) => `${row.subject_a}|${row.subject_b}`} />
      <p className="note-lede">
        Each lift is the mean of <code>b − a</code> over the questions both subjects answered — pairing removes
        how hard each is rather than carrying it as noise.
      </p>
      <EvidenceSaid evidence={evidence} keys={(k) => k === "pairs"} />
      <p className="note-info">
        It does not correct across metrics. If you tried several and kept the tightest, the interval you are reading
        is optimistic by an amount nothing here can compute.
      </p>
      <p className="note-info">
        The interval is Student-t on the difference at each question, and each <code>p</code> names its own test.{" "}
        <code>p floor</code> is the smallest <code>p</code> an exact sign test can reach on the questions that differ: a <code>p</code> below it
        claims more than those questions can show.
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
  const num = (id: string, label: string, value: (lift: MeasuredLift) => string, width = "12ch"): Column<PairwiseComparison> => ({
    id,
    label,
    width,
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
    num("p", "p", (lift) => `${fmtPValue(lift.p_value)} · ${lift.test}`, "25ch"),
    num("p-holm", "p (Holm)", (lift) => fmtPValue(lift.family?.p_adjusted ?? null)),
    num("p-floor", "p floor", (lift) => lift.p_floor.toPrecision(2)),
    {
      id: "differs",
      label: "settings changed",
      width: "minmax(20ch, 1fr)",
      wrap: true,
      cell: (row) => <ChangeList changes={row.settings_changed} />,
    },
  ];
}
