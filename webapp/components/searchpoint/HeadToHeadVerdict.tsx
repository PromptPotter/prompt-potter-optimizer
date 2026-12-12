import {
  COST_ABSENCE_WORDS,
  READING_STATE_INFO,
  STOP_REASON_INFO,
  type HeadToHead,
  type HeadToHeadRow,
} from "@/lib/api/types";
import { GuardBadge } from "./GuardBadge";
import {
  fmtBand,
  fmtCompact,
  fmtDuration,
  fmtEstimate,
  fmtLift,
  fmtMetric,
  fmtPValue,
  fmtUnit,
  fmtUsd,
  PLACEHOLDER,
  sideTone,
} from "@/lib/format";

import { liftOf, readPaired, refusalText } from "@/lib/derivations";
import { Badge, DataTable, Said, type Column } from "@/components/ui";

export function HeadToHeadVerdict({ h2h, scorerId }: { h2h: HeadToHead; scorerId: string }) {
  const line = h2h.verdict_line;
  return (
    <>
      <Said tone={line.tone} label={line.label} sub={line.sub} />
      <p className="ev-badges">
        <span role="group" aria-label="Comparability guard">
          <GuardBadge guard={h2h.guard} />
        </span>
        <span className="l4-dim">
          graded by <code>{scorerId}</code>
        </span>
      </p>
      {/* A declared arm that minted no campaign, by its key, with the refusal its job ended on. */}
      {h2h.refused_arms.map((arm) => (
        <Said
          key={arm.arm_key}
          tone={arm.said.tone}
          label={arm.said.label}
          sub={`${arm.refusal.code}: ${refusalText(arm.refusal)}`}
        />
      ))}
      {h2h.notes.map((note) => (
        <p key={note} className="note-info">
          {note}
        </p>
      ))}
      {h2h.rows.length > 0 && (
        <DataTable
          columns={ARM_COLUMNS}
          rows={h2h.rows}
          getRowId={(r) => r.subject}
          ariaLabel={`Each arm on the held-out bench, in ${h2h.headline}, and what it spent`}
        />
      )}
      {h2h.contrasts.length > 0 && (
        <DataTable
          columns={CONTRAST_COLUMNS}
          rows={h2h.contrasts}
          getRowId={contrastId}
          ariaLabel={`The arm × arm matrix on the bench rows every replicate scored, in ${h2h.headline}`}
        />
      )}
    </>
  );
}

// Each arm's selection on the bench: its level and lift over origin, what it was elected on, and its
// spend in every meter, its tokens the bill alone hides among them.
function BenchLevel({ row }: { row: HeadToHeadRow }) {
  const { bench } = row;
  const s = bench.selected;
  if (s === null) return <span title={READING_STATE_INFO[bench.status.state].sentence}>{PLACEHOLDER}</span>;
  const level = s[s.headline];
  return (
    <span>
      {fmtMetric(level)}{" "}
      <span className="l4-dim">
        {s.arm.label}
        {s.reelection === null ? "" : ` ↺ ${s.reelection.by.display}`} · {fmtBand(level) ?? PLACEHOLDER} · {s.n}/
        {bench.bench_size} rows
      </span>
    </span>
  );
}

function BenchLift({ row }: { row: HeadToHeadRow }) {
  const lift = readPaired(row.bench.vs_origin);
  if (!lift.read) return <span title={lift.sentence}>{lift.label}</span>;
  return <span className={sideTone(lift.lift.side)}>{fmtMetric(lift.lift.estimate)}</span>;
}

function LiftPerUsd({ row }: { row: HeadToHeadRow }) {
  const { lift_per_usd: per, absent } = row.bench.cost;
  const lift = liftOf(row.bench.vs_origin);
  if (absent !== null) return COST_ABSENCE_WORDS[absent];
  return per === null || lift === null ? PLACEHOLDER : `${fmtLift(lift.measurand.unit, per)} per $`;
}

function Spent({ row }: { row: HeadToHeadRow }) {
  const m = row.spend_metered;
  if (m === null) return PLACEHOLDER;
  return (
    <span>
      {m.bill}{" "}
      <span className="l4-dim">
        {m.rate_priced_line ? `${m.rate_priced_line} · ` : ""}incurred {fmtUsd(m.incurred_usd)} · against the
        cap {fmtUsd(m.metered_usd)} {m.buckets_line} · replayed {fmtUnit("rate", m.replay_share)}
      </span>
    </span>
  );
}

function Tokens({ row }: { row: HeadToHeadRow }) {
  if (row.spend === null) return PLACEHOLDER;
  return Object.entries(row.spend.by_kind).map(([kind, b]) => (
    <span key={kind} className="l4-dim">
      {kind}: {fmtCompact(b.reasoning_tokens)} reasoning · {fmtCompact(b.cache_write_tokens)} cache write
      {b.incurred_unpriced_tokens > 0 ? ` · ${fmtCompact(b.incurred_unpriced_tokens)} at no price: cost unknown` : ""}{" "}
    </span>
  ));
}

const ARM_COLUMNS: readonly Column<HeadToHeadRow>[] = [
  {
    id: "arm",
    label: "arm",
    width: "minmax(12rem, 2fr)",
    wrap: true,
    cell: (r) => (
      <span className="ev-badges">
        {r.member.purpose.kind === "compare" ? r.member.purpose.arm.arm_key : r.optimizer}
        <GuardBadge guard={r.guard} />
        {r.member.bench_set === null && <Badge>no headline</Badge>}
        {r.status.stop_reason !== null && STOP_REASON_INFO[r.status.stop_reason].outcome === "failed" && (
          <Badge tone="danger">{STOP_REASON_INFO[r.status.stop_reason].label}</Badge>
        )}
      </span>
    ),
  },
  { id: "bench", label: "bench level", width: "minmax(12rem, 2fr)", wrap: true, cell: (r) => <BenchLevel row={r} /> },
  { id: "lift", label: "lift over origin", width: "minmax(8rem, 1fr)", cell: (r) => <BenchLift row={r} /> },
  {
    id: "elects",
    label: "elected on",
    width: "minmax(8rem, 1fr)",
    wrap: true,
    cell: (r) => `${r.elects_on ?? PLACEHOLDER}${r.swapped_in.length > 0 ? ` · swapped in ${r.swapped_in.join(", ")}` : ""}`,
  },
  { id: "per-usd", label: "lift / USD", width: "minmax(8rem, 1fr)", cell: (r) => <LiftPerUsd row={r} /> },
  { id: "spent", label: "spent", width: "minmax(14rem, 3fr)", wrap: true, cell: (r) => <Spent row={r} /> },
  { id: "tokens", label: "tokens beside the bill", width: "minmax(12rem, 2fr)", wrap: true, cell: (r) => <Tokens row={r} /> },
  { id: "worked", label: "worked", width: "7rem", align: "end", cell: (r) => fmtDuration(r.worked_s) },
  { id: "calls", label: "calls", width: "5rem", align: "end", cell: (r) => r.calls ?? PLACEHOLDER },
];

type ArmContrast = HeadToHead["contrasts"][number];
type ContrastArm = ArmContrast["a"];

const armLabel = (arm: ContrastArm) =>
  `${arm.optimizer}·${arm.treatment_digest.slice(0, 6)} ×${arm.replicates.length}`;
const contrastId = (c: ArmContrast) => `${c.a.treatment_digest}>${c.b.treatment_digest}`;

const CONTRAST_COLUMNS: readonly Column<ArmContrast>[] = [
  {
    id: "contrast",
    label: "arm b − a",
    width: "minmax(12rem, 2fr)",
    cell: ({ a, b }) => `${armLabel(a)} → ${armLabel(b)}`,
  },
  {
    id: "lift",
    label: "shift, row-clustered",
    width: "minmax(10rem, 2fr)",
    cell: ({ lift }) =>
      lift ? (
        <span className={sideTone(lift.side)}>{fmtEstimate(lift.estimate)}</span>
      ) : (
        <span className="l4-dim">under two rows</span>
      ),
  },
  {
    id: "n",
    label: "rows",
    width: "4rem",
    align: "end",
    cell: ({ differences }) => Object.keys(differences).length,
  },
  {
    id: "deff",
    label: "design effect",
    width: "6rem",
    align: "end",
    cell: ({ design_effect }) =>
      design_effect === null ? PLACEHOLDER : design_effect.toFixed(2),
  },
  {
    id: "holm",
    label: "Holm",
    width: "8rem",
    cell: ({ lift }) => fmtPValue(lift?.family?.p_adjusted ?? null),
  },
  {
    id: "bh",
    label: "BH q",
    width: "8rem",
    cell: ({ q_value }) => fmtPValue(q_value),
  },
  {
    id: "guard",
    label: "guard",
    width: "minmax(8rem, 1fr)",
    cell: ({ guard }) => (
      <span className="ev-badges">
        <GuardBadge guard={guard} />
      </span>
    ),
  },
];
