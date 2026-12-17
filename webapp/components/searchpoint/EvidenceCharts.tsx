import { memo, useMemo } from "react";
import type { Estimate, Evidence, SubjectReading, WinnerChainPoint } from "@/lib/api/types";
import { Empty, Matrix, Plot, PlotRows, type PlotRow, type PlotSeries } from "@/components/ui";
import { cx } from "@/lib/cx";
import { paddedDomain, plotAxis, roundLabel } from "@/lib/derivations";
import { fmtCells, fmtPlotted, PLACEHOLDER } from "@/lib/format";

export type EvidenceView = "grouped" | "lines" | "merged";

// How a view lays the subjects' marks on the cell axis: bars side by side or a line each, never
// stacked: one subject's value on another's is a sum nobody measured.
const VIEW_MARK: Record<Exclude<EvidenceView, "merged">, PlotSeries["mark"]> = { grouped: "bar", lines: "line" };

// A subject's ink, its place in Leader's roster.
export type InkOf = (subjectKey: string) => string;

export const EvidenceCharts = memo(function EvidenceCharts({
  evidence,
  view,
  inkOf,
}: {
  evidence: Evidence;
  view: EvidenceView;
  inkOf: InkOf;
}) {
  const cells = evidence.metric.covered_cells;
  const { spec } = evidence.metric;
  // A cell is keyed by its whole query, which no part of names alone: the axis counts cells in
  // served order, and the reading line names the one at the cursor.
  const axis = useMemo(() => plotAxis(cells.map((cell, i) => ({ key: cell, round: null, label: `#${i + 1}`, ahead: false }))), [cells]);

  // Merged before the empty guard: it needs no shared cell.
  if (view === "merged") {
    return <Merged evidence={evidence} inkOf={inkOf} />;
  }

  if (cells.length === 0) {
    return (
      <Empty>No selected subject reached a cell under this metric, so there is nothing to plot.</Empty>
    );
  }

  const series = evidence.subjects.map((s): PlotSeries => ({
    key: s.key,
    label: s.label,
    // The roster names each subject's ink, beside its mask and its ruler.
    named: false,
    ink: inkOf(s.key),
    unit: spec.unit,
    grain: "slot",
    mark: VIEW_MARK[view],
    // A cell a subject did not reach draws blank, never 0.
    values: cells.map((cell) => s.values[cell] ?? null),
  }));
  const said = (i: number) => {
    const cell = cells[i];
    if (cell === undefined) return "";
    return `${cell} · ${evidence.subjects.map((s) => `${s.label} ${fmtPlotted(spec.unit, s.values[cell], spec.form)}`).join(" · ")}`;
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
  const byKey = new Map<string, SubjectReading>(evidence.subjects.map((s) => [s.key, s]));
  return (
    <>
      <p className="l4-subtle">
        Cell coverage — <code>?</code> not measured by this subject, <code>x</code> measured but
        unreadable under this metric. Never a zero.
      </p>
      <Matrix
        ariaLabel="Cell coverage"
        rows={evidence.subjects.map((s) => ({ key: s.key, label: s.label, title: s.key }))}
        columns={cells.map((cell, i) => ({ key: cell, label: `#${i + 1}`, title: cell }))}
        cell={(subject, cell) => {
          const s = byKey.get(subject);
          if (!s) return null;
          const scored = s.values[cell] !== undefined;
          const unreadable = !scored && s.unscorable_cells.includes(cell);
          return {
            label: `${s.label}, ${cell}: ${scored ? "scored" : unreadable ? "measured, unreadable here" : "not measured"}`,
            mark: scored ? "" : unreadable ? "x" : "?",
            ...(scored ? { tone: "success" as const } : {}),
          };
        }}
      />
    </>
  );
}

function Merged({ evidence, inkOf }: { evidence: Evidence; inkOf: InkOf }) {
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
      rows={rows.flatMap((r) => [
        mergedRow(r.key, r.label, r.key, r, inkOf(r.key), cx(r.comparable === false && "ev-row-muted")),
        ...(r.winner_chain ?? []).map((p: WinnerChainPoint) =>
          mergedRow(`${r.key}|${p.round}|${p.candidate_id}`, `${roundLabel(p.round)} ${p.label}`, p.candidate_id, p, inkOf(r.key), "ev-row-nested"),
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
  const value = row.estimate?.point ?? PLACEHOLDER;
  const interval = row.estimate?.band ?? PLACEHOLDER;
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
