import { CANDIDATES_EMPTY_WORDS, type CandidateFacts, type LensShift } from "@/lib/api/types";
import type { CandidateBar } from "@/lib/types";
import { fmtUnit, PLACEHOLDER } from "@/lib/format";

const MOVE_MARK: Record<NonNullable<CandidateFacts["lens_rank_move"]>, { glyph: string; cls: string }> = {
  up: { glyph: "▲", cls: "rank-up" },
  down: { glyph: "▼", cls: "rank-down" },
  unchanged: { glyph: "·", cls: "rank-flat" },
};

export function FitnessRankSummary({
  views,
  shift,
  criterion,
}: {
  views: CandidateBar[];
  // served: `CycleEntryFacts.lens_shift` — the top by composite, not the θ-elected round winner.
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
            <span className={shift.top_changed ? "rank-up" : "rank-flat"}>{shift.top.label}</span>
          </div>
          <div>
            <span className="rank-up">▲ {shift.moved_up}</span> moved up · <span className="rank-down">▼ {shift.moved_down}</span> moved down · <span className="rank-flat">· {shift.unchanged}</span> unchanged
          </div>
        </>
      )}
      <div className="rank-candidates">
        candidates: {views.map((b, i) => {
          const move = b.reading ? b.node.facts.lens_rank_move : null;
          const mark = move ? MOVE_MARK[move] : { glyph: PLACEHOLDER, cls: "rank-flat" };
          return (
            <span key={b.key}>
              {i > 0 && " · "}
              {b.label} {fmtUnit("score", b.reading?.own?.composite?.value)}→{fmtUnit("score", b.reading ? b.node.facts.lens_value : null)}{" "}
              <span className={mark.cls}>{mark.glyph}</span>
            </span>
          );
        })}
      </div>
    </>
  );
}
