# x13-health: a round's health is two readings, the pipeline's and the origin's, on one scale

BASE: `origin/release/next` at its tip when you start. It carries x13-walk (`00dfd9ff3`) and the reply-form landing
on it. SPEC: this brief, whose § The plan below is the planner's traced design (reads taken at `ae81b6bb0`), plus
`common.md`.

## What changed since the plan was traced
- x13-walk landed: the walk is a filed subject. `panel_precision` left the close for the fold, and
  `interventions` and `BABYSAT` are gone. `round_closed` lines already reshaped once, so this chain's reshape of
  `round_closed.health` wipes the same campaigns again.
- The reply form landed: the scorer's matcher declares the form a reply takes (`matchers.py::reply_form`, laid on
  the resolved chain), and an authored `answer_format` is refused where a matcher declares one. It reworded the next
  steps of two `round_health.py` cause rows, `origin_none_right`'s among them. You delete that row; carry its
  wording's substance (read one reply beside its truth; the form is the matcher's) onto the origin reading's words.
- Re-run the census below at your BASE; line numbers have moved.

## Why
`DegradationHealth.pipeline_clean` exists to un-count one cause from a grade that means pipeline health. An origin
read none-right *with holes* counts clean, so a later round's `prior_clean_rounds` counts a round that errored. The
origin reading is computed twice (`results_health.py::_grade` and `origin_said`), and `under_floor` is threaded
as a bool from `scoring/round_analysis.py`. Two facts share one grade: whether the pipeline ran clean, and how the
origin reads as a start. Each gets its own reading, stamped once by its owner.

## Owns (the owner and every holder; a holder your census finds beyond these is yours, say so)
- Owner: `domain/results_health.py::compute_round_health`, which stamps both readings. `Round` holds `health` and,
  on round 0, `origin: OriginReading`: `constant_floor`, `none_right`, `headroom`, and the scale's `unit` and
  `two_valued`, read off the filed basis (`domain/fitness_fold.py::FoldBasis` / `FoldBasisRecord`).
- Holders, by `git grep -nE "pipeline_clean|under_floor|origin_none_right|origin_said|none_right"`:
  `domain/results_health.py`, `domain/round_health.py`, `application/scoring/round_analysis.py`,
  `application/scoring/paired.py` (`under_floor`, `_floor_lift`), `application/origin.py` (the origin gate),
  `domain/dashboard_rows.py`, `application/views/render/phase.py`, `tests/test_archive.py`, `tests/test_scoring.py`.
- The scale: `domain/scoring.py::CellSheet` (drops the unit), `domain/cell_fold.py::CellFold` (keeps only the
  unit), `domain/fitness_fold.py`, and every `.two_valued` / `.fitness_unit` reader the grep finds. Both readers
  ask the basis; no new record.
- `domain/round.py`, wherever `Round` carries the readings.

## Lands beside
The private chain touches none of these files. Do not touch `CHANGELOG.md` or the `complexity_ledger.py` BASELINE.
The two rows x13-walk2 filed under § 03 (a cell filed twice in one walk; two standing-cell rules) are not yours.

## Done when
- The fact tests, red at BASE (show each), green at your tip:
  1. An origin read none-right with errored cells reads pipeline degraded and origin none-right, and a later
     round's `prior_clean_rounds` does not count it.
  2. A graded matcher's rate on label truths and a two-valued score formula each get an origin reading (both are
     unknown today).
- `git grep -cE "pipeline_clean|origin_none_right|under_floor" -- promptpotter` is 0, and the origin reading is
  computed in one def.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause.
- Equals-main against BASE: decisions UNMOVED per leg (or each move named with its cause). Derived moves are named,
  and digests and behaviour keys are given old -> new.
- `package_lines` is measured against BASE (+/-); the estimate is +45/-55. Justify growth line by line.
- Wipes are named, and the landing key moves.

"All checks green" alone is not done. Public repo: no box ids. NO backward compatibility, NO migration, NO reader
of two shapes.
Push `arc/x13-health` and the report as `out/x13-health-report`. The report lists rows closed, rows to file, and
symptoms (file::def), each with its suspected root.

## The plan (planner, traced; [U] = not verified, check it before building on it)

**Trace (d).**
- `domain/round_health.py::DegradationHealth.pipeline_clean` is `grade == "healthy" or cause == "origin_none_right"`
  (m, l.163-165). It exists to un-count one cause from a grade that means pipeline health, so an origin read
  none-right **with holes** counts clean in `results_health.py` l.552 and l.602 (m).
- The origin reading is computed twice: `results_health.py::_grade` l.328 (`under_floor and none_right`) and
  `origin_said` l.473-479, off `fold.fitness_unit`. `under_floor` is threaded as a bool from
  `scoring/round_analysis.py` l.58 through `compute_round_health` (m).
- The scale already has one **filed** carrier: `domain/fitness_fold.py::FoldBasis` holds `scorer_id`, `two_valued`
  and `fitness_unit` together and is filed as `FoldBasisRecord` (m, l.373-395; `walk.py` l.178-182). The split is
  in memory only: `CellSheet(scorer_id, two_valued, cells)` drops the unit, while `CellFold` keeps only the unit.
  So the scale needs no new record: both readers ask the basis.
- **Fact**: how the origin reads as a start, apart from whether the pipeline ran clean.
- **Owner**: `domain/results_health.py::compute_round_health` (stamps both). `Round` holds `health` and, on round
  0, `origin: OriginReading` (`constant_floor`, `none_right`, `headroom`, and the scale's `unit` and `two_valued`
  as read off the basis).
- **View field**: `dashboard_rows.py` (l.483) and `views/render/phase.py` (l.194) word the stamped reading. The
  gates that read a `critical` grade take the origin reading by name:
  - `application/origin.py` l.126 (`health.grade in ("degraded", "critical")`, the origin gate);
  - `dashboard_rows.py` l.676;
  - `views/render/phase.py` l.190.

  (m: found by grep, bodies not read [U].)
- **Deletes**: `pipeline_clean`, the `under_floor` parameter, the `HealthCause` `origin_none_right` and its info
  row, and `origin_said`'s recomputation. `+45 / -55` [est].
- **Wipes**: `round_closed.health` reshapes. The landing key moves again.
