import { CANDIDATES_EMPTY_WORDS, RANK_MOVE_INFO, type LensShift } from "@/lib/api/types";
import type { CandidateBar } from "@/lib/types";
import { cx } from "@/lib/cx";
import { PLACEHOLDER } from "@/lib/format";

export function FitnessRankSummary({
  part,
  views,
  shift,
  laid,
  criterion,
}: {
  // The part each level here is read under, by its served name.
  part: string | null;
  views: CandidateBar[];
  // served: `CycleEntryFacts.lens_shift` — the top by that part, not the arm its round elected.
  shift: LensShift | null;
  // The address carries a lens.
  laid: boolean;
  // served: `CycleDeep.lens_criterion`: null under a lens naming no part (`abort:`), which re-scores nothing.
  criterion: string | null;
}) {
  if (views.length === 0) {
    return (
      <span className="empty">{CANDIDATES_EMPTY_WORDS.no_registry}</span>
    );
  }
  if (criterion === null) {
    return (
      <span className="empty">
        {laid
          ? "This lens re-scores no candidate: it re-decides the elections alone."
          : "No criterion yet: pull a dial above, or type one in Expression mode."}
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
        {part ?? PLACEHOLDER} by candidate: {views.map((b, i) => {
          const move = b.reading ? b.node.facts.lens_rank_move : null;

          return (
            <span key={b.key}>
              {i > 0 && " · "}
              {b.label} {b.reading?.own?.composite?.point ?? PLACEHOLDER}→{(b.reading ? b.node.facts.lens_value?.point : null) ?? PLACEHOLDER}{" "}
              {move ? <span className={cx("rank-mark", `tone-${RANK_MOVE_INFO[move].tone}`)}>{RANK_MOVE_INFO[move].glyph}</span> : PLACEHOLDER}
            </span>
          );
        })}
      </div>
    </>
  );
}
