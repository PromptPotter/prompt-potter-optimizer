import { DataTable, Term, type Column } from "@/components/ui";
import type { HeldDraft } from "@/lib/api/types";
import { PLACEHOLDER } from "@/lib/format";

type PreviewRow = HeldDraft["sample_preview"][number];

// A check-in has no `datasets/{slug}/` until Start, so `/cells` cannot answer.
export function DatasetPreview({ held }: { held: HeldDraft }) {
  const { sample_preview: rows, headers } = held;
  if (rows.length === 0 || headers.length === 0) return null;

  const roleOf = (h: string) =>
    h === held.column_query ? " (input)" : h === held.column_ground_truth ? " (target)" : "";

  // Keyed by position: an unnamed header is `""`, and two can be.
  const columns: Column<PreviewRow>[] = headers.map((h, i) => ({
    id: String(i),
    label: `${h}${roleOf(h)}`,
    width: "minmax(10ch, 280px)",
    cell: (row) => {
      // NOT `?? ""`: a ragged row lacks trailing keys, and a missing cell is not an empty value.
      const v = row[h];
      return v === undefined ? (
        <Term content="This row carries no value for this column.">{PLACEHOLDER}</Term>
      ) : (
        <span title={v}>{v}</span>
      );
    },
  }));

  return (
    <div>
      <p className="ds-preview-caption">
        First {rows.length} of {held.n_samples.toLocaleString()} rows
        {held.given_away.length > 0 &&
          `, less the ${held.given_away.length.toLocaleString()} your starting prompt quotes: the run asks none of them`}
        {held.shown.length > 0 &&
          `; the check-in has read ${held.shown.length.toLocaleString()}: the final check asks none of them`}
      </p>
      <DataTable
        ariaLabel="Dataset preview"
        columns={columns}
        rows={rows}
        getRowId={(row) => String(rows.indexOf(row))}
        maxHeight="220px"
      />
    </div>
  );
}
