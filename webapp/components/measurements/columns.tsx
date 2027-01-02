import type { ReactNode } from "react";
import { EstimateText, Term, type Column } from "@/components/ui";
import { PairedLift } from "@/components/searchpoint/PairedLift";
import {
  type Estimate,
  type PairedReading,
} from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";

// What each measured column draws from: a surface hands its record's value, never a cell.
interface Values {
  rank: number | null;
  candidate: { label: string; title?: string };
  fitness: Estimate | null | undefined;
  // `reference` is said beside the lift where the column's rows do not share one.
  lift: { reading: PairedReading | null; reference: string | null };
  // The cells a reading stood on: a pair's shared cells, a subject's own; null where none was read.
  cells: number | null;
}

type Spec<V> = { label: ReactNode; width: string; cell: (value: V) => ReactNode };

// One declaration per measured column: its word, its track and its cell.
const SPECS: { [K in keyof Values]: Spec<Values[K]> } = {
  rank: { label: "#", width: "3rem", cell: (rank) => rank },
  candidate: {
    label: "Candidate",
    width: "minmax(10ch, 2fr)",
    cell: ({ label, title = label }) => <span title={title}>{label}</span>,
  },
  fitness: { label: "Fitness", width: "6.5rem", cell: (estimate) => <EstimateText estimate={estimate} /> },
  lift: {
    label: (
      <Term content="The candidate's blocked lift over the adopted, the last crowned candidate, with its 95% interval. Whether it separates them is its test's to say, never the interval's: the exact sign test where each answer is right or wrong, else Student-t.">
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
  cells: { label: "Questions", width: "12ch", cell: (n) => n ?? PLACEHOLDER },
};

// A surface picks a column by its id and hands it the value its record holds; `label` names the part
// or metric a level is read under, or what a lift is over, where it is not the adopted.
export function measured<K extends keyof Values, T>(id: K, valueOf: (row: T) => Values[K], label?: ReactNode): Column<T> {
  const spec: Spec<Values[K]> = SPECS[id];
  return { id, label: label ?? spec.label, width: spec.width, cell: (row) => spec.cell(valueOf(row)) };
}
