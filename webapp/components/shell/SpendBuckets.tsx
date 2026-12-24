import { DataTable, Term, type Column } from "@/components/ui";
import {
  METERED_FIGURE_WORDS,
  SPEND_HEADING_WORDS,
  type MeteredSpend,
  type ServedDashboard,
  PREFIX_STATE_TITLES,
  type PrefixReading,
} from "@/lib/api/types";
import { spendLines } from "@/lib/derivations";

interface BucketRow {
  key: string;
  label: string;
  usd: Pick<MeteredSpend, "billed_usd_text" | "rate_priced_usd_text" | "incurred_usd_text">;
  // The provider's prefix cache on this kind's sends; null on the total.
  prefix: PrefixReading | null;
  total: boolean;
}

const usd = (r: BucketRow, text: string) => (r.total ? <strong>{text}</strong> : text);

const COLUMNS: readonly Column<BucketRow>[] = [
  {
    id: "bucket",
    label: SPEND_HEADING_WORDS.bucket,
    width: "minmax(10ch, 1fr)",
    cell: (r) =>
      r.total ? (
        <strong>{r.label}</strong>
      ) : (
        <>
          {r.label}{" "}
          {r.prefix?.badge ? (
            <Term content={PREFIX_STATE_TITLES[r.prefix.state]}>cache {r.prefix.share_text ?? "?"}</Term>
          ) : null}
        </>
      ),
  },
  {
    id: "billed",
    label: METERED_FIGURE_WORDS.billed,
    width: "9ch",
    align: "end",
    cell: (r) => usd(r, r.usd.billed_usd_text),
  },
  {
    id: "priced",
    label: METERED_FIGURE_WORDS.rate_priced,
    width: "9ch",
    align: "end",
    cell: (r) => usd(r, r.usd.rate_priced_usd_text),
  },
  {
    id: "incurred",
    label: METERED_FIGURE_WORDS.incurred,
    width: "9ch",
    align: "end",
    cell: (r) => usd(r, r.usd.incurred_usd_text),
  },
];

// The one breakdown of a cycle's spend: by bucket, then the served metered line with any cap line
// beside it (`ServedDashboard.metered_line` / `cap_lines`, the CLI's stop line), then each kind no cap counts.
export function SpendBuckets({
  metered,
  meterLines,
}: {
  metered: MeteredSpend;
  meterLines: Pick<ServedDashboard, "metered_line" | "cap_lines">;
}) {
  const lines = spendLines(metered);
  // Billed whole, the three figures are one.
  const split = [metered, ...lines.map((l) => l.kind)].some((k) => k.billed_usd_text !== k.incurred_usd_text);
  return (
    <div className="spend-buckets">
      <DataTable
        ariaLabel="Spend by bucket"
        columns={split ? COLUMNS : COLUMNS.filter((c) => c.id === "bucket" || c.id === "billed")}
        rows={[
          ...lines.map((l) => ({
            key: l.key,
            label: l.label,
            usd: l.kind,
            prefix: l.kind.sent ? l.kind.prefix : null,
            total: false,
          })),
          { key: "total", label: SPEND_HEADING_WORDS.total, usd: metered, prefix: null, total: true },
        ]}
        getRowId={(r) => r.key}
      />
      {metered.replay_line !== null ? <p className="spend-buckets-replay">{metered.replay_line}</p> : null}
      {[meterLines.metered_line, ...meterLines.cap_lines].map((line) => (
        <p key={line} className="spend-buckets-total">
          {line}
        </p>
      ))}
      {lines.filter((l) => !l.kind.counted).map((l) => (
        <p key={l.key} className="quiet">{l.label}: {l.kind.metered_usd_text}, beside the cap</p>
      ))}
    </div>
  );
}
