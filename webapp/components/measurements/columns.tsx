import type { ReactNode } from "react";
import { EstimateText, Term, type Column } from "@/components/ui";
import { PairedLift } from "@/components/searchpoint/PairedLift";
import {
  BENCH_COLUMN_INFO,
  HIT_SPREAD_LABELS,
  type CellRow,
  type Estimate,
  type HitSpread,
  type MeasurandUnit,
  type PairedReading,
} from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";
import { Fitness, Verdict } from "./OpenedCell";

// What each measured column draws from: a surface hands its record's value, never a cell.
interface Values {
  rank: number | null;
  sample: number;
  candidate: { label: string; title?: string };
  // A cell's verdict with its grade, a sample's mean over its graded cells, or an arm's estimate;
  // a cell of unknown unit draws nothing, a sample without a mean its spread's word.
  fitness:
    | { cell: Pick<CellRow, "status" | "fitness" | "fitness_text">; unit: MeasurandUnit | null }
    | { mean: number | null; text: string | null; graded: number; spread: HitSpread; unit: MeasurandUnit | null }
    | { estimate: Estimate | null | undefined };
  // `reference` is said beside the lift where the column's rows do not share one.
  lift: { reading: PairedReading | null; reference: string | null };
  // The cells a reading stood on: a pair's shared cells, a subject's own; null where none was read.
  cells: number | null;
}

type Spec<V> = { label: ReactNode; width: string; cell: (value: V) => ReactNode };

// One declaration per measured column: its word, its track and its cell.
const SPECS: { [K in keyof Values]: Spec<Values[K]> } = {
  rank: { label: "#", width: "3rem", cell: (rank) => rank },
  sample: { label: "Sample", width: "7ch", cell: (position) => `s${position}` },
  candidate: {
    label: "Candidate",
    width: "minmax(10ch, 2fr)",
    cell: ({ label, title = label }) => <span title={title}>{label}</span>,
  },
  fitness: {
    // The role's word: a sample's cells may be several campaigns', each graded by its own part.
    label: BENCH_COLUMN_INFO.fitness.label,
    width: "6.5rem",
    cell: (v) => {
      if ("estimate" in v) return <EstimateText estimate={v.estimate} />;
      if ("cell" in v) return v.unit === null ? null : <Verdict cell={v.cell} />;
      if (v.mean === null || v.unit === null) return <span className="ms-dim">{HIT_SPREAD_LABELS[v.spread]}</span>;
      return (
        <>
          <Fitness value={v.mean} text={v.text} /> <span className="ms-dim">of {v.graded}</span>
        </>
      );
    },
  },
  lift: {
    label: (
      <Term content="The candidate's blocked lift over the adopted, the last crowned candidate, with its 95% interval. Whether it separates them is its test's to say, never the interval's: the exact sign test where each cell is right or wrong, else Student-t.">
        Lift
      </Term>
    ),
    width: "minmax(35ch, 2fr)",
    cell: ({ reading, reference }) => (
      <>
        {reading === null ? PLACEHOLDER : <PairedLift reading={reading}>{({ estimate }) => <EstimateText estimate={estimate} />}</PairedLift>}
        {reference && <span className="ms-dim"> {reference}</span>}
      </>
    ),
  },
  cells: { label: "Cells", width: "7ch", cell: (n) => n ?? PLACEHOLDER },
};

// A surface picks a column by its id and hands it the value its record holds; `label` names the part
// or metric a level is read under, or what a lift is over, where it is not the adopted.
export function measured<K extends keyof Values, T>(id: K, valueOf: (row: T) => Values[K], label?: ReactNode): Column<T> {
  const spec: Spec<Values[K]> = SPECS[id];
  return { id, label: label ?? spec.label, width: spec.width, cell: (row) => spec.cell(valueOf(row)) };
}
