import { CANDIDATES_EMPTY_WORDS, RANK_MOVE_INFO, type LensShift } from "@/lib/api/types";
import type { CandidateBar } from "@/lib/types";
import { cx } from "@/lib/cx";
import { fmtUnit, PLACEHOLDER } from "@/lib/format";

export function FitnessRankSummary({
  views,
  shift,
  criterion,
}: {
  views: CandidateBar[];
  // served: `CycleEntryFacts.lens_shift` — the top by composite, not the arm its round elected on θ.
  shift: LensShift | null;
  // The address carries a lens, not "are tiles ticked": Expression mode builds a criterion with no tiles.
  criterion: boolean;
}) {
  if (views.length === 0) {
    return (
      <span className="empty">{CANDIDATES_EMPTY_WORDS.no_registry}</span>
    );
  }
  if (!criterion) {
    return (
      <span className="empty">
        No criterion yet — tick a tile above, or type one in Expression mode.
      </span>
    );
  }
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
                {i > 0 && " · "}
                <span className={cx("rank-mark", `tone-${m.tone}`)}>{m.label}</span> {m.value}
              </span>
            ))}
          </div>
        </>
      )}
      <div className="rank-candidates">
        candidates: {views.map((b, i) => {
          const move = b.reading ? b.node.facts.lens_rank_move : null;

          return (
            <span key={b.key}>
              {i > 0 && " · "}
              {b.label} {fmtUnit("score", b.reading?.own?.composite?.value)}→{fmtUnit("score", b.reading ? b.node.facts.lens_value : null)}{" "}
              {move ? <span className={cx("rank-mark", `tone-${RANK_MOVE_INFO[move].tone}`)}>{RANK_MOVE_INFO[move].glyph}</span> : PLACEHOLDER}
            </span>
          );
        })}
      </div>
    </>
  );
}
