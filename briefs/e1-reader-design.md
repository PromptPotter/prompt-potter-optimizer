# E1: how `_Reader` reaches a cell's values (design, at B1 `df33c3038`)
## Facts (file:line at df33c3038)
- `Evaluator.graded` (`domain/evaluator.py:111`) builds `CellSheet(self.facts, …)`: a sheet holds `EvaluatorFacts`
  (`scoring.py:420-428`, "what a sheet off a filed record reads with no `Evaluator`"), never the map.
- `Grade.parts` (`scoring.py:449`) files every cell-scope part (`compiler.py:823-852`; a charged error's knob parts at
  `lo`). `arm_fold` (`fitness_fold.py:269-310`) reads a name as the filed part, else `cell_record(facts, _rank(grade),
  nodes)` (`bound`, l.278-281), and a rows fold off `PartFacts` (l.288-291).
- `_Reader` (`paired.py:349-372`): GRADE reads the filed role part; CHANNEL/EXPR compile the key (l.361) over
  `cell_channels_of(…, fitness=)` (l.368): every other part is absent. In-run pairs and `read_arms` are GRADE only
  (`cycle.py:162`, `held_out.py:137`, `line.py:427,759`, `head_to_head.py:547`); CHANNEL/EXPR come only from
  `comparison.py:50-68 metric_measurand` (a third compile, l.55).
- `cell_channels` (`metric_catalogue.py:40-52`) keys by `query`, meaning its rows; `read.py:656 _score_cells` reads it;
  `subject_evidence` holds `grader.evaluator` (l.368). Gates reach the map via `Target.graded` (`node_context.py:468`;
  `race.py:295,519`). Replays: pure over `ReplayContext` (`decision.py:20-32`), on sheets `resume.py:63-71` regrades.

## Design
1. **A read needs the sheet alone; a proof needs the `Evaluator`.** Every name a text reads is filed on the sheet the
   reader holds: parts in `Grade.parts`, bindings in the facts, folds in `PartFacts`, ids in `sheet.evaluator`. So no
   holder gains an `Evaluator`: not `CellSheet`, `MemberRows`, `RoundPairs`, `ReplayContext`, nor any call.
2. **The reads are the text's one parsed record's:** `CompiledExpression.cells(rows, **sel) -> {key: float}`,
   `.read(rows, **sel) -> PartReading`, selections as sheets by name. A standing cell reads `filed_record(cell, ())` =
   `{**cell_record(facts, _rank(grade), ()), **grade.parts}` (`arm_fold`'s `bound`, lifted); a mapped text is refused
   first, a cell's raise reads absent; no chain is bound (`cache_hit`, `node_rankings` absent). The `Evaluator` proves.
3. **Channels:** a gate's `Parts` over `Target.graded(walk)`; a replay, the regraded round; `RoundPairs`, `member.sheet`
   (GRADE stays a filed-part lookup, no parse); evidence, `compiled.cells(point.sheet)`. `Measurand.parts` as today.

## Defs E5 edits / deletes
- **New:** `CompiledExpression.{cells, read}`, `fitness_fold.py::filed_record`. **Deleted:** `paired.py::_Reader`,
  `read.py::_score_cells`, `cell_channels_of`'s `fitness=`. **Edited:** `RoundPairs.read` (`shared` = held ∩ held),
  `read_arms.scored`, `arm_fold`, `metric_measurand` (no second compile; pins `names & facts.parts`),
  `metric_catalogue.py::{compile_metric, resolve_metric, catalogue_for}` (Fitness = `graded_parts.fitness`),
  `read.py::{_reading_row, _winner_chain, _winner_chain_point}`; `subject_evidence`'s `available` (l.400: channels ∪
  the grader's parts) and `resolve_metric` call; `_read_subject` (l.520 tests `bool(sheet)`, as `_answers` l.515).
- `cell_channels` (no `fitness=`) stays for `_cell_means` and `available`'s channels. E12's `ReplayContext`: the line only.

## Key moves
- **L, P, B, T:** none. B hashes decisions, requests and the unrun AST of member + toolkit files (`offline_run.py:3553-
  3617`; `_toolkit` l.3611); none of the three files is toolkit and every value read is equal. `--digests` not run.
- **SC:** no shape; compare values move: cells key by `GradedCell.key`, not meaned `query` (`EvidenceCharts.tsx:58`);
  `namespace` lists parts; `fitness` reads the part of that name (moves under a non-default `graded_parts.fitness`); a
  non-finite cell reads absent where `_Reader` raised. **Open, the lead's:** an errored row binds `on_error` names only
  (`cell_record` l.138), so a connector's `cell_report` keys (`rounds`, `final_lift`) go absent on it; if a halted L4
  seed (`HALTED` is charged) files them, the compare loses them. Recommend: accept here, and give connector terms an
  `on_error` statement (`CellBinding.on_error`) under their own root, never a second namespace in the reader.

## B2 overlap
- Tabled: `RoundPairs.read` (E1 the values' source; B2's J14 `unscored` should ask `measurand.parts`),
  `subject_evidence` (E1 its `available` and `resolve_metric` lines). Add `compiler.py::CompiledExpression` to E1's
  column. B2's `Grade.awaits` reads absent unedited; B2 names `fitness_fold`, `comparison`, `metric_catalogue` nowhere.
  **B2 l.302-303 re-points:** "onto `Evaluator.cells` / `read`" → "onto `CompiledExpression.cells` / `read`".

## Amendment to E1's brief (exact text)
- **E5, l.156-165** →
  > **E5. Reading a knob's text.** A read needs the sheet alone; a proof, the `Evaluator`. The reads are
  > `compiler.py::CompiledExpression.read(rows, …) -> PartReading{…}` and `.cells(rows, …) -> {cell key: value}`, over
  > each standing cell; each takes the reader's rows and, by name as sheets, every selection the text names. A cell's
  > names are `fitness_fold.py::filed_record(cell, nodes)`, `arm_fold`'s `bound` lifted; a text passes no nodes, so E8
  > refuses one naming `cache_hit` or `node_rankings` ("name a part that reads it"). No holder carries an `Evaluator`
  > to a reader; a text is proven where it enters, by E8's walk or `resolve_metric` against `grader.evaluator`.
- **E5, l.172-175** →
  > `paired.py::_Reader` and `read.py::_score_cells` go. `RoundPairs.read` and `read_arms` read `cells` of each
  > measurand's text over the member's sheet; a GRADE measurand reads its role's filed part. `_reading_row` and
  > `_winner_chain(_point)` read `compiled.cells(<point>.sheet)`. `metric_measurand` takes `resolve_metric`'s
  > `CompiledExpression` and pins each part it names. `cell_channels_of` loses `fitness=`; the namespace is the core
  > channels and the grader's parts, and Fitness names `graded_parts.fitness`.
- **E12, l.239-240:** "gains `evaluator`, … reads absent" → "gains the line; a replay reads the filed text over the
  regraded sheets, absent where it no longer parses or names a part no longer filed." **l.381:** "over
  `Evaluator.read` and `.cells`" → "over the text's `cells` and `read`, on `Target.graded`'s sheets".
- **l.366-369, add:** `fitness_fold.py::{arm_fold, filed_record, cell_channels_of}`, `comparison.py::metric_measurand`,
  `metric_catalogue.py::{resolve_metric, catalogue_for}`, `read.py::_read_subject`. **l.388, probe →** `\.evaluate\(|
  \.number\(|_Reader|_score_cells|fitness=fitness` over the three files and `comparison.py` (`compile_expression` parses).

## Prototype
- **Patch:** `C:\Users\dsacc\AppData\Local\Temp\claude\s\165293479498\scratchpad\e1-reader\prototype.patch` (183 lines):
  `filed_record` + `arm_fold` on it, `CompiledExpression.cells`, `_values` for `_Reader`. `git apply --check` clean at
  df33c3038; ruff + mypy clean on a copy; `pp-land-r21e` untouched (`git status` empty).
- **`compare.py`, base vs new (`out-*.json`):** equal: GRADE `fitness`, `fitness - 0.05*target_prompt_chars/120` (0.95,
  −0.05, −0.05 charged), `latency`, GRADE over `NO_CELLS` (no raise). Moved: non-role part `quality` absent ×3 →
  0.75 / 0.25 / absent (the gap closed); `rounds` on the charged cell 3 → absent. **Not built:** `.read`, selections,
  the evidence files, E8's refusal; no repo test run.
