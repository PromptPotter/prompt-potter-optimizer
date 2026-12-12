import { memo, useMemo } from "react";
import type { Estimate, Evidence, SubjectReading, WinnerChainPoint } from "@/lib/api/types";
import { maskedSubject } from "@/lib/api/reads";
import { DataTable, Empty, Plot, PlotRows, type Column, type PlotRow, type PlotSeries } from "@/components/ui";
import { cx } from "@/lib/cx";
import { paddedDomain, plotAxis } from "@/lib/derivations";
import { fmtBand, fmtCells, fmtMetric, PLACEHOLDER } from "@/lib/format";
import { seriesVar } from "@/lib/theme";

export type CompareView = "grouped" | "overlaid" | "lines" | "merged";

// How a view arranges the subjects' marks on the cell axis: bars side by side, stacked on one
// another (the view its picker calls Stacked), or a line each.
const VIEW_MARK: Record<Exclude<CompareView, "merged">, PlotSeries["mark"]> = { grouped: "bar", overlaid: "stack", lines: "line" };

export const EvidenceCharts = memo(function EvidenceCharts({
  evidence,
  view,
}: {
  evidence: Evidence;
  view: CompareView;
}) {
  const cells = evidence.metric.covered_cells;
  const { spec } = evidence.metric;
  // A cell is keyed by its whole query, which no part of names alone: the axis counts cells in
  // served order, and the reading line names the one at the cursor.
  const axis = useMemo(() => plotAxis(cells.map((cell, i) => ({ key: cell, round: null, label: `#${i + 1}`, ahead: false }))), [cells]);

  // Merged before the empty guard: it needs no shared cell.
  if (view === "merged") {
    return <Merged evidence={evidence} />;
  }

  if (cells.length === 0) {
    return (
      <Empty>No selected subject reached a cell under this metric, so there is nothing to plot.</Empty>
    );
  }

  const series = evidence.subjects.map((s, i): PlotSeries => ({
    key: s.key,
    label: s.label,
    // `SeriesLegend` names each subject's ink, beside its mask and its ruler.
    named: false,
    ink: seriesVar(i),
    unit: spec.unit,
    grain: "slot",
    mark: VIEW_MARK[view],
    // A cell a subject did not reach draws blank, never 0.
    values: cells.map((cell) => s.values[cell] ?? null),
  }));
  const said = (i: number) => {
    const cell = cells[i];
    if (cell === undefined) return "";
    return `${cell} · ${evidence.subjects.map((s) => `${s.label} ${fmtMetric({ ...spec, value: s.values[cell] })}`).join(" · ")}`;
  };

  return (
    <Plot
      axis={axis}
      hint="Hover, press or ← → the lane to read a cell."
      lanes={[{ key: "cells", label: spec.axis_label, sub: `${cells.length} cells`, series, axisLabels: true, current: null, said, reading: said }]}
    />
  );
});

export function Coverage({ evidence }: { evidence: Evidence }) {
  const cells = evidence.metric.covered_cells;
  const gaps = evidence.subjects.some(
    (s) => s.unscorable_cells.length > 0 || s.n_cells === null || s.n_cells < cells.length,
  );
  if (!gaps || cells.length === 0) return null;
  const columns: Column<SubjectReading>[] = [
    {
      id: "subject",
      label: "subject",
      width: "minmax(10ch, 18ch)",
      cell: (s) => (
        <span className="cmp-coverage-name" title={s.key}>
          {s.label}
        </span>
      ),
    },
    ...cells.map(
      (cell): Column<SubjectReading> => ({
        id: cell,
        label: "",
        width: "1.1rem",
        cell: (s) => {
          const scored = s.values[cell] !== undefined;
          const mark = scored ? "" : s.unscorable_cells.includes(cell) ? "x" : "?";
          return (
            <span
              className={cx("cmp-coverage-cell", scored && "is-scored")}
              title={`${cell}: ${
                scored ? "scored" : mark === "x" ? "measured, unreadable here" : "not measured"
              }`}
            >
              {mark}
            </span>
          );
        },
      }),
    ),
  ];
  return (
    <div className="cmp-coverage">
      <p className="l4-subtle">
        Cell coverage — <code>?</code> not measured by this subject, <code>x</code> measured but
        unreadable under this metric. Never a zero.
      </p>
      <DataTable
        ariaLabel="Cell coverage"
        className="cmp-coverage-grid"
        columns={columns}
        rows={evidence.subjects}
        getRowId={(s) => s.key}
      />
    </div>
  );
}

function Merged({ evidence }: { evidence: Evidence }) {
  const rows = evidence.subjects;
  const domain = paddedDomain(
    [...rows, ...rows.flatMap((r) => r.winner_chain ?? [])].flatMap(({ estimate: e }) =>
      e === null ? [] : [e.ci_lo ?? e.value, e.value, e.ci_hi ?? e.value],
    ),
  );
  if (domain === null) {
    return (
      <Empty>No subject in this selection could be read under this metric.</Empty>
    );
  }
  return (
    <PlotRows
      className="ov-interval-rows"
      domain={domain}
      rows={rows.flatMap((r, i) => [
        mergedRow(r.key, r.label, r.key, r, seriesVar(i), cx(r.comparable === false && "cmp-row-muted")),
        ...(r.winner_chain ?? []).map((p: WinnerChainPoint) =>
          mergedRow(`${r.key}|${p.round}|${p.candidate_id}`, `r${p.round} ${p.label}`, p.candidate_id, p, seriesVar(i), "cmp-row-nested"),
        ),
      ])}
    />
  );
}

// A subject, or a winner of its chain, as one lane of the rotated plot.
function mergedRow(
  key: string,
  label: string,
  title: string,
  row: { estimate: Estimate | null; n_cells: number | null },
  ink: string,
  className: string,
): PlotRow {
  const value = fmtMetric(row.estimate);
  const interval = fmtBand(row.estimate) ?? PLACEHOLDER;
  const cells = fmtCells(row.n_cells);
  return {
    key,
    className,
    label,
    title,
    value: (
      <>
        {value}
        <span className="l4-subtle">
          {" "}
          {interval} · {cells}
        </span>
      </>
    ),
    point: row.estimate?.value ?? null,
    lo: row.estimate?.ci_lo ?? null,
    hi: row.estimate?.ci_hi ?? null,
    ink,
    said: `${label}: ${value} ${interval} over ${cells}`,
  };
}

export function SeriesLegend({
  evidence,
  masking,
  onMask,
}: {
  evidence: Evidence;
  masking: string | null;
  onMask: (address: string) => void;
}) {
  return (
    <ul className="cmp-legend">
      {evidence.subjects.map((s, i) => {
        const address = maskedSubject(s, {});
        return (
          <li key={s.key} className={cx(s.comparable === false && "cmp-row-muted")}>
            <span
              className="cmp-swatch"
              style={{ background: seriesVar(i) }}
              aria-hidden="true"
            />
            <code title={s.key}>{s.label}</code>
            <span className="l4-dim">{s.kind}</span>
            {s.mask?.lens && <span className="cmp-tag">masked</span>}
            {s.mask?.samples && (
              <span className="cmp-tag">{s.mask.samples.length} samples</span>
            )}
            {s.comparable === false && <span className="cmp-tag">not comparable</span>}
            {s.comparable === null && <span className="cmp-tag">ruler unknown</span>}
            {s.kind === "cycle" && (
              <button
                type="button"
                className="cmp-link"
                aria-expanded={masking === address}
                onClick={() => onMask(address)}
              >
                mask
              </button>
            )}
          </li>
        );
      })}
    </ul>
  );
}
