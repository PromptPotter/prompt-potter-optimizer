# x12-origin: the origin's two readings are verdicts only in the unit they assume

BASE a3e2a239b (`origin/release/next`). SPEC is this brief, not a ledger section; `common.md` binds the rest.
Runs beside x12-reply (owns `domain/round_health.py`, `matchers.py`, `tests/test_archive.py`). Ships in v0.9.1.

## The root (a reviewer read it at 0291300fc; re-trace it)
1df4728b9 added two readings of an origin that assume fitness is a matcher's rate (0 = wrong, 1 = right):
- `domain/results_health.py` `none_right = bool(fitness) and max(fitness) <= 0.0` over `r.grade.fitness` (the
  active `per_sample` formula's value), and `application/scoring/paired.py::under_floor` pairs that fitness against
  `domain/scoring.py::ConstantAnswer.score` (1.0 / 0.0 by label match, whatever the formula's scale). Together they
  grade `critical / origin_none_right`, and under the default `origin_gate: strict`
  (`assets/datasets/defaults.yaml`) round 0 HALTS with "all N replies parse and none matches its truth".
- The same file serves "All N cells the origin scored are right, so no candidate can raise fitness" on
  `fold.fitness >= 1.0`.
- A formula is arithmetic (`scoring/formula/compiler.py`). A `per_sample` that is never above 0 by construction (a
  penalty, `match(...) - 1`) on truths that repeat halts a healthy origin with a false sentence; one that can exceed 1
  (a sum of terms) reads "all right" with wrong cells in it. No shipped dataset triggers either (each one's
  `per_sample` is one matcher's call); an author's formula can.
- The repo already tells the scales apart: `scoring/formula/matchers.py::fitness_scale_of` answers `rate` only where
  the formula IS one matcher's call, else `score`, and the fold carries it (`CellFold.fitness_unit`). Neither reading
  asks it, nor `rows.two_valued`.
- Also: the new `origin_none_right` row ranks above `origin_incomplete` and excludes only `no_result`, so an origin
  asked 40 cells that ran 34, all parsed and none right, grades `origin_none_right`, says "all 34 replies parse", and
  nothing says 6 cells never ran (v0.9.0 said `origin_incomplete`: "Re-score the origin before spending a round on top
  of it"). With errored cells in place of unsent ones, later rounds count that origin's pipeline clean.
  `none_right` is taken over every scored row, `under_floor` over the rows with a ground truth: one population.

## Single change
Both readings are a verdict only where the unit is the matcher's rate (or the formula is two-valued); elsewhere they
read unknown and say so (honest traces: the unobserved is unknown, never a default). An origin's missing or errored
cells are named whatever else it reads, and `none_right` and `under_floor` read one population.

## Facts, red first (`tests/test_scoring.py`, beside 1df4728b9's origin facts)
1. A `per_sample` of `match(...) - 1` on a label set, every reply right: no `origin_none_right`, no halt. Red today.
2. A `per_sample` summing two terms that can exceed 1, a mean >= 1 with wrong cells: no "all ... are right".
3. An origin of 40 asked, 34 ran, none right, under the floor: the reading names the 6 that never ran.
4. 1df4728b9's own facts stay green (the rate case).

## Owns
`domain/results_health.py`, `application/scoring/paired.py` (`under_floor`), `tests/test_scoring.py`.
Not yours: `domain/round_health.py`, `scoring/formula/matchers.py`, `tests/test_archive.py` (x12-reply); if the
fix needs one, build what you can and report the rest. Also not yours: `tests/{test_spend,test_gate,test_identity,
test_world_edges}.py`, `scripts/*`, `webapp/**`, `CHANGELOG.md`, `behaviour_keys.json` by hand, `complexity_ledger.py`
BASELINE (report the numbers). Public repo: no box campaign or job id anywhere.
