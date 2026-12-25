import { useState } from "react";
import { Badge, DataTable, EstimateText, FailureLine, type Column } from "@/components/ui";
import { measured } from "@/components/measurements/columns";
import { MeasurementsPane } from "@/components/measurements/MeasurementsPane";
import { DISPLAY_METRIC_INFO, type ServedArm } from "@/lib/api/types";
import { fmtSigned, PLACEHOLDER } from "@/lib/format";
import { failureOf, readyData } from "@/lib/hooks/useRead";
import { useRound } from "@/lib/hooks/useRound";
import type { CyclePath } from "@/lib/ids";

// A round FILE is the checkout of a served round: it renders that round, and the file only as raw text.
const SCOREBOARD: readonly Column<ServedArm>[] = [
  measured("rank", (r: ServedArm) => r.rank),
  measured("candidate", ({ reading: s }: ServedArm) => ({
    label: s.changes_description || s.arm.label,
    title: s.changes_description,
  })),
  measured("fitness", ({ reading: s }: ServedArm) => ({ estimate: s.own?.fitness })),
  {
    id: "composite",
    label: DISPLAY_METRIC_INFO.composite.label,
    width: "6rem",
    cell: ({ reading: s }) => <EstimateText estimate={s.own?.composite} />,
  },
  // Each row names the reference its lift was read against.
  measured("lift", ({ reading: s }: ServedArm) => ({ reading: s.vs_reference, reference: s.vs_reference_name })),
  {
    id: "win",
    label: "Win",
    width: "3rem",
    cell: ({ reading: s }) => (s.election.selected ? <span className="pass">win</span> : ""),
  },
];

export function RoundFileView({
  path,
  round,
  raw,
}: {
  path: CyclePath;
  round: number;
  raw: string;
}) {
  const [showRaw, setShowRaw] = useState(false);
  const { read } = useRound(path, round);
  const doc = readyData(read);
  const failure = failureOf(read);
  const headline = doc?.headline ?? null;
  const election = doc?.election ?? null;
  const own = headline?.own;

  return (
    <div className="round-file-view">
      <div className="round-file-summary">
        <div className="round-file-summary-row">
          <Badge className="round-file-badge">round {round}</Badge>
          {own && (
            <>
              <span>
                fitness <EstimateText estimate={own.fitness} />
              </span>

              {Object.entries(headline.criterion_reads).map(([name, value]) => (
                <span key={name}>
                  {name} {fmtSigned(value, 3)}
                </span>
              ))}
              <span>composite {own.composite?.point ?? PLACEHOLDER}</span>
              <span>n {own.n}</span>
            </>
          )}
          {/* A round ending on its origin adopted it: it neither selects nor holds. */}
          {election &&
            headline?.role !== "origin" &&
            (election.ending === "crowned" ? (
              <span className="pass">selected</span>
            ) : (
              <span className="round-file-dim">held</span>
            ))}
        </div>
        {election?.reelection && (
          <div className="round-file-summary-row round-file-dim">
            re-elected by {election.reelection.by.display}: {election.reelection.reason}
          </div>
        )}
        <FailureLine failure={failure} />
      </div>

      {doc && doc.candidates.length > 0 && (
        <>
          <div className="round-file-summary-row">
            <strong>Scoreboard</strong>
            <Badge>{doc.candidates.length}</Badge>
          </div>
          <DataTable
            columns={SCOREBOARD}
            rows={doc.candidates}
            getRowId={(r) => r.reading.arm.key}
            ariaLabel={`Round ${round} scoreboard`}
          />
        </>
      )}

      {headline && (
        <MeasurementsPane
          preset={{ path, round, scope: "cycle", candidateId: headline.arm.key, groupBy: "none" }}
        />
      )}

      <details
        className="round-file-raw"
        open={showRaw}
        onToggle={(e) => setShowRaw((e.target as HTMLDetailsElement).open)}
      >
        <summary>Raw JSON ({raw.length.toLocaleString()} chars)</summary>
        <pre>{raw}</pre>
      </details>
    </div>
  );
}
