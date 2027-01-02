import { CANDIDATES_EMPTY_WORDS, RANK_MOVE_INFO, type LensShift } from "@/lib/api/types";
import type { CandidateBar } from "@/lib/types";
import { cx } from "@/lib/cx";
import { PLACEHOLDER } from "@/lib/format";

// What the formula asked moves: each candidate as run, then under it.
export function FitnessRankSummary({
  views,
  shift,
}: {
  views: CandidateBar[];
  // served: `CycleEntryFacts.lens_shift` — the top under the formula, not the arm its round elected.
  shift: LensShift | null;
}) {
  const arms = views.filter((v) => v.reading !== null);
  if (arms.length === 0) return <span className="empty">{CANDIDATES_EMPTY_WORDS.no_registry}</span>;
  return (
    <>
      {shift && (
        <>
          <div>
            <span className={cx("rank-mark", `tone-${shift.top.tone}`)}>{shift.top.label}</span>
          </div>
          <div>
            {shift.moves.map((m, i) => (
              <span key={m.key}>
                {i > 0 && ", "}
                <span className={cx("rank-mark", `tone-${m.tone}`)}>{m.label}</span> {m.value}
              </span>
            ))}
          </div>
        </>
      )}
      <div className="rank-candidates">
        {arms.map((b, i) => {
          const move = b.node.facts.lens_rank_move;
          return (
            <span key={b.key}>
              {i > 0 && ", "}
              {b.label} {b.reading.own?.fitness?.point ?? PLACEHOLDER}→{b.node.facts.lens_value?.point ?? PLACEHOLDER}{" "}
              {move ? <span className={cx("rank-mark", `tone-${RANK_MOVE_INFO[move].tone}`)}>{RANK_MOVE_INFO[move].glyph}</span> : PLACEHOLDER}
            </span>
          );
        })}
      </div>
    </>
  );
}
