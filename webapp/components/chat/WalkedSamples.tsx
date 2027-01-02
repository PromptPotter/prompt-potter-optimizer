import { useState } from "react";
import { type CellsResponse, HIT_SPREAD_LABELS, WALK_PLACE_LABELS, type WalkPlace } from "@/lib/api/types";
import { cx } from "@/lib/cx";
import { PLACEHOLDER } from "@/lib/format";
import { useViewedDashboard } from "@/lib/state/dashboard";
import { sampleRows, type SampleRow } from "@/lib/hooks/useSampleRows";
import { choose } from "@/lib/state/workspace";
import { answerOf } from "@/components/measurements/SamplesTable";
import { Said } from "@/components/ui";

const LINES = 3;

// Each served place's mark: layout, never a word.
const MARKS: Record<WalkPlace, { glyph: string; cls: string }> = {
  measured: { glyph: "✓", cls: "is-done" },
  just_measured: { glyph: "✓", cls: "is-done" },
  now: { glyph: "▶", cls: "is-now" },
  next: { glyph: "·", cls: "is-next" },
  queued: { glyph: "·", cls: "is-next" },
};
const AT_REST = { glyph: "·", cls: "is-next" };

// The samples in the chat, three lines, always: while a run scores, the one being scored with those beside it in the order
// it walks them; at rest the first as ranked. Its arrows step along, and its counts open them all. A question's text is a
// hover: some are a page long.
export function WalkedSamples({ roster }: { roster: CellsResponse }) {
  const { dash } = useViewedDashboard();
  const walk = dash?.walk ?? null;
  const held = walk ? (dash?.held_call ?? null) : null;
  const rows = sampleRows(roster);
  const rowOf = new Map(rows.map((row) => [row.position, row]));
  const ids = walk?.ids ?? rows.map((row) => row.position);

  // Stepped away from the run until the next candidate is walked.
  const walked = dash?.observed?.address;
  const [stepped, setStepped] = useState<{ on: string | undefined; to: number } | null>(null);
  const last = Math.max(0, ids.length - LINES);
  const followed = walk ? Math.min(last, Math.max(0, walk.cursor - 1)) : 0;
  const away = stepped !== null && stepped.on === walked;
  const from = away ? Math.min(last, stepped.to) : followed;
  const step = (to: number) => setStepped(to === followed ? null : { on: walked, to });

  return (
    <div className="walk">
      <div className="walk-steps">
        <Step label="Earlier samples" glyph="▲" to={from > 0 ? from - 1 : null} onStep={step} />
        {away && <Step label={walk ? "Back to the sample being scored" : "Back to the first"} glyph="◉" to={followed} onStep={step} />}
        <Step label="Later samples" glyph="▼" to={from < last ? from + 1 : null} onStep={step} />
      </div>
      <ol className="walk-lines" aria-label={walk ? "The samples this run walks" : "The samples, most telling first"}>
        {ids.slice(from, from + LINES).map((position, i) => {
          const place = walk?.places[from + i] ?? null;
          const row = rowOf.get(position);
          const { glyph, cls } = place ? MARKS[place] : AT_REST;
          return (
            <li key={`${from + i}:${position}`}>
              <button type="button" className={cx("walk-line", cls)} title={row?.item.query} onClick={() => openAnswer(row)}>
                <span className="walk-mark" aria-hidden="true">{glyph}</span>
                <span className="walk-id">#{position}</span>
                <Rate item={row?.item} />
                <span className="walk-place">
                  {place === "now" && held !== null ? (
                    <Said tone={held.tone} label={held.label} detail={held.detail} />
                  ) : place ? (
                    WALK_PLACE_LABELS[place]
                  ) : (
                    `rank ${row?.item.hard_sample_rank ?? PLACEHOLDER}`
                  )}
                </span>
              </button>
            </li>
          );
        })}
      </ol>
      <button type="button" className="walk-counts" title="Open every sample" onClick={() => choose(ALL)}>
        {roster.measured_samples > 0
          ? roster.hit_spreads.map(({ spread, n }) => (
              <span key={spread} className={`is-${spread}`}>
                <strong>{n}</strong> {HIT_SPREAD_LABELS[spread]}
              </span>
            ))
          : `${rows.length} samples, none measured here yet`}
      </button>
    </div>
  );
}

const ALL = { kind: "questions", of: "" } as const;
// Its newest answer, beside the chat; one that has none opens every question.
function openAnswer(row: SampleRow | undefined): void {
  const cell = row && answerOf(row, null);
  choose(cell ? { kind: "question", of: cell.answer } : ALL);
}

// A walk may name a sample the read lists nothing of yet.
function Rate({ item }: { item: SampleRow["item"] | undefined }) {
  if (item?.mean_fitness_text == null) return <span>{HIT_SPREAD_LABELS.unmeasured}</span>;
  return (
    <span className={`is-${item.hit_spread}`}>
      {item.mean_fitness_text} of {item.n_measured} {item.n_measured === 1 ? "try" : "tries"}
    </span>
  );
}

function Step({ label, glyph, to, onStep }: { label: string; glyph: string; to: number | null; onStep: (to: number) => void }) {
  return (
    <button type="button" className="quiet-btn" aria-label={label} title={label} disabled={to === null} onClick={() => to !== null && onStep(to)}>
      {glyph}
    </button>
  );
}
