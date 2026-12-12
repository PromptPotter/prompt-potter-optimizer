import { useState } from "react";
import { Button, Empty, Matrix, Said, Select, type MatrixCell } from "@/components/ui";
import type { Evidence, Estimate, FactorReading } from "@/lib/api/types";
import { fmtBand, fmtCells, fmtMetric, PLACEHOLDER } from "@/lib/format";
import { EvidenceSaid } from "./EvidenceSaid";

function clip(value: string, width: number): string {
  return value.length <= width ? value : `${value.slice(0, width - 1)}…`;
}

// JSON, not a delimiter: a level is arbitrary operator text, so no separator is safe.
function cellKey(row: string, col: string): string {
  return JSON.stringify([row, col]);
}

// The marginal row and column: keys no level can take, as a level is a JSON string's content.
const MARGIN = "\u0000margin";

function FactorPicker({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: FactorReading[];
  onChange: (key: string) => void;
}) {
  return (
    <label className="l4-factor-pick">
      <span>{label}</span>
      <Select
        value={value}
        options={options.map((f) => ({
          value: f.key,
          label: `${f.key}${f.confounded_with.length > 0 ? " (aliased)" : ""}`,
        }))}
        onChange={onChange}
      />
    </label>
  );
}

const estimateCell = (what: string, estimate: Estimate | null, tail = ""): MatrixCell => ({
  label: `${what}: ${fmtMetric(estimate)} ${fmtBand(estimate) ?? PLACEHOLDER}${tail}`,
  mark: `${fmtMetric(estimate)}${tail}`,
});

export function FactorGrid({ evidence, grid, onGrid }: { evidence: Evidence; grid: string; onGrid: (grid: string) => void }) {
  const factors = evidence.factors;
  // Served separable first (`application/evidence/grid.py::factors`), so the first two open the grid.
  const [rowKey, setRowKey] = useState<string>(() => factors[0]?.key ?? "");
  const [colKey, setColKey] = useState<string>(() => factors[1]?.key ?? "");
  const served = evidence.grid;

  const cross = (row: string, col: string) => {
    setRowKey(row);
    setColKey(col);
    if (grid && row && col && row !== col) onGrid(`${row},${col}`);
  };

  if (factors.length === 0) {
    return (
      <Empty>
        Nothing varies across these subjects — they ran the same way on the same dataset, which makes them
        replicates rather than a grid. The spread between them is the noise reading.
      </Empty>
    );
  }

  const sameAxis = rowKey === colKey;
  const row = factors.find((f) => f.key === (served?.row_key ?? rowKey));
  const col = factors.find((f) => f.key === (served?.col_key ?? colKey));
  const at = new Map((served?.cells ?? []).map((c) => [cellKey(c.row, c.col), c]));
  const rowLevels = new Map((row?.levels ?? []).map((lv) => [lv.level, lv]));
  const colLevels = new Map((col?.levels ?? []).map((lv) => [lv.level, lv]));

  return (
    <>
      <p className="note-lede">
        {factors.length} factor(s) vary across {evidence.subjects.length} subject(s), read on{" "}
        {evidence.metric.spec.axis_label}. Cross two to see which COMBINATION leads; the marginals answer which
        level leads on average.
      </p>
      <div className="l4-factor-controls">
        <FactorPicker label="rows" value={rowKey} options={factors} onChange={(k) => cross(k, colKey)} />
        <FactorPicker label="columns" value={colKey} options={factors} onChange={(k) => cross(rowKey, k)} />
        <Button disabled={sameAxis || !rowKey || !colKey} onClick={() => onGrid(`${rowKey},${colKey}`)}>
          Cross them
        </Button>
      </div>
      {sameAxis && (
        <Said
          tone="warn"
          label="The same factor is on both axes, so only the diagonal could hold a subject. Pick a second one."
        />
      )}
      {!served ? (
        <p className="note-info">
          No pair crossed yet. The cells are pooled on the server, so this is a read of its own rather than a
          regrouping of what is already on screen.
        </p>
      ) : (
        <>
          {served.note && <Said tone="warn" label={served.note} />}
          <EvidenceSaid evidence={evidence} keys={(k) => k === "aliased"} />
          <Matrix
            ariaLabel={`${served.row_key} by ${served.col_key}`}
            corner={`${served.row_key} \\ ${served.col_key}`}
            rows={[
              ...(row?.levels ?? []).map((lv) => ({ key: lv.level, label: clip(lv.level, 22), title: lv.level })),
              { key: MARGIN, label: "column marginal" },
            ]}
            columns={[
              ...(col?.levels ?? []).map((lv) => ({ key: lv.level, label: clip(lv.level, 22), title: lv.level })),
              { key: MARGIN, label: "row marginal" },
            ]}
            cell={(r, c) => {
              if (r === MARGIN && c === MARGIN) return null;
              if (r === MARGIN) {
                const lv = colLevels.get(c);
                return lv ? estimateCell(`${c}, marginal`, lv.estimate) : null;
              }
              if (c === MARGIN) {
                const lv = rowLevels.get(r);
                return lv ? estimateCell(`${r}, marginal`, lv.estimate) : null;
              }
              const cell = at.get(cellKey(r, c));
              return cell
                ? estimateCell(`${r} × ${c}`, cell.estimate, ` · ${fmtCells(cell.n_cells)}, ${cell.subjects.length} subj`)
                : { label: `${r} × ${c}: no subject in this selection ran that combination`, mark: "—" };
            }}
          />
          <EvidenceSaid evidence={evidence} keys={(k) => k === "marginalised"} />
        </>
      )}
    </>
  );
}
