# x13-fold: each fact a fold reads has one builder and one rule

BASE: `origin/release/next` at its tip when you start (it carries x13-form, `703ebaedc`). SPEC: this brief, the four
`docs/specs/code-debt-cleanup.md` rows it names (read each in full at BASE: its root and re-test are the spec), and
`common.md`.

## Why
The walk, health and form chains filed their facts as data. Each left a reader that builds the fact a second time,
or a second rule beside the first. Four links, one decision each, in this order:

1. **§ 03 "A walk's cell can be filed twice in one walk".** A re-proposed parent read as the reference continues
   its panel walk's ordinal and files each cell again under the same `(walk, draw="own")`. capo-pobb does this on
   60 lines of rounds 2–4. Decide: is that read its own walk, or does it file no line for a cell its walk holds?
   Pick the one where the filed fact stays true. Fact: no arm's lines hold one `(walk, draw, cell)` twice in any
   offline leg; red at BASE on capo-pobb.
2. **§ 03 "Two rules choose an arm's standing cell".** `domain/cycle_state.py::_take` (last line wins, moved to the
   end) and `domain/scoring.py::CellSheet.filled_from` (by rank, position kept) feed `StandingArm.cells` and
   `StandingArm.rows`. One fold, one rule. Fact: a case where the two rules pick different cells today reads one
   cell through both. Show it red at BASE.
3. **§ 03 "The overlap read builds the decision pair a second time".** `runner/measure.py::measure_overlap` spells
   `RoundPairs`' fields inline beside `Cycle.pairs`, so it reads `Cycle.pairs`.
4. **§ 04 "A level takes a unit its sheet carries".** `domain/fitness_fold.py::pooled_band` and `level_band` read
   their grade's unit off the `CellSheet`, so no caller threads it again. `panels.py::_r_answer_distribution`'s
   `"score"` for a rate is the fact to show red.

## Owns
Each row's owning def, plus every holder from your census at BASE:
- link 1: the reference read in `bench/` that files the lines; grep `draw="own"` and the walk ordinal;
- link 2: `_take`, `filled_from`, `StandingArm`, every reader of `.cells` / `.rows`;
- link 3: `measure_overlap`, `RoundPairs`, `Cycle.pairs`;
- link 4: `pooled_band`, `level_band`, every caller passing a unit (`git grep -nE "level_band\(|pooled_band\("`).

A holder your census finds beyond these is yours; say so. Never leave one as "the open half" of a row.
Another chain, the integrator's, may rebase over `infrastructure/llm/spend_book.py`, `jobs/*` and
`domain/money_fold.py`: you have no reason to touch them; if a census leads there, report it instead.

## Done when
- Each link's fact is red at BASE (show it) and green at your tip.
- Each row's own re-test holds, and the row is deleted from `code-debt-cleanup.md` in its link.
- The full `scripts/gate.py` (`--web` included) is green, or each red is named with its cause. The HoverCard and
  `test_security` parallel flakes are known (§ 14 rows); name them if they show.
- Equals-main against BASE: decisions per leg, UNMOVED or each move named with its cause; digests and behaviour
  keys old -> new.
- `package_lines` against BASE (+/-) per link. These links should shrink the package; justify any growth line by
  line.
- Wipes are named, and so is the landing key's move.

"All checks green" alone is not done. Not yours: `CHANGELOG.md`, the `complexity_ledger.py` BASELINE. Public repo:
no box or desk campaign, cycle or job ids. NO backward compatibility, NO migration, NO reader of two shapes.
Push `arc/x13-fold` and the report as `out/x13-fold-report`. The report lists links (sha, +/-), red-then-green
facts, rows closed, rows to file, and symptoms (`file::def`), each with its suspected root.
