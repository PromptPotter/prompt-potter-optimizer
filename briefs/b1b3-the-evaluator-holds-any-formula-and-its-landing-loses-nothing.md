# b1b3: the evaluator holds any formula, and its landing loses nothing

**You are chain b1b3. You repair and finish chain b1b2** ("a campaign's evaluator is one map of named parts") on
b1b2's own tip, before either lands. The two land together as ONE commit, so the landing step you repair has never run
on anybody's data, and every id you move is moved once.

**ROOT: the evaluator root**, as `briefs/b1b2.md` states it. b1b2 built the map, one compile and one closure id. An
unanchored critic ran it and found that the step deletes paid answers and wipes campaigns it was told to translate, that
several texts the design advertises crash or are refused, and that the compiler still knows function and binding names.
You close those. No part of the design is reopened.

**Rows:** none in `docs/specs/code-debt-cleanup.md` is closed by you alone. § Report names the lines you file.

`briefs/b1b2.md` (`B1` to `B21`, § The step) stays the decision text. Where this brief differs, this brief wins.
Paths are under `promptpotter/` unless rooted. Cites are defs, read at `828129711` (link 5); recount at your base.

## House rules
**Model: Opus. Four links, each pushed green on `wip/b1b3`.** `briefs/common.md` binds you, with these differences:

1. **BASE is b1b2's final tip `5bfb4ac3f`**, written `<BASE>` here: the head of `origin/arc/b1b2-2` (`origin/arc/b1b2` =
   `114d04fe1` lacks its step-only follow-up). It is not on `origin/release/next` (`common.md` asks for an ancestor: that
   check does not apply to you). Its own base is `cd194af15`. Record both shas.
2. **No new test function, no new fact.** The landing step's homes are data, not tests (L1.7).
3. **No designed red.** `gate.py --only offline-run` is green at `<BASE>` with the holdout patch applied, or you stop.
4. **The holdout is not yours.** `briefs/b1b-holdout.patch` carries over unchanged: every hunk still means what it says
   under this brief (its maps lay `fitness` and `objective`; its lenses lay `objective`). Apply it in your tree, never
   stage it: `git apply -R` before each commit, re-apply after. If it does not apply at `<BASE>`, b1b2 re-pointed a
   neighbouring line: fix the context in your copy, name it, go on.
5. **b1b2's rule 9, for you.** A moved choice is a stop; a print or a name a decision here commands is not.
   - **A choice:** which arm is elected, adopted, crowned, cut, kept or locked; an order; a round's ending or a stop
     reason; a score, level, lift, band, p or θ value; a scored, walked or degraded count; which call or cell is sent.
   - **A print or a name:** a key's name, an id, a unit word, a formula's text, a label.
   - `equals-main` is red on both, so never judge by its colour. Read both sides' `trace.json` and `requests/`, take out
     the accepted paths, compare the rest: equal, or stop.
   - Run it against `<BASE>`, not `cd194af15`: only your own moves then show.
6. **No lander file** (`CHANGELOG.md`, `roadmap.md`): their lines ride your report.
7. `briefs/b1b3-prototype.patch` is a working prototype of links 1 and 2, rebased on `<BASE>` (23 files, +1022/−815).
   Read it as an example of each shape below, never as finished code: it skipped the types, the docs and the generated
   files, and it predates the items marked "link 6" and link 3. On a copy of a real data home, `<BASE>` refuses the landing
   on `ruler.jsonl` (`scope.scorer`); `<BASE>` with the patch lands it (9,534 files proven; 250,397 archive rows, none
   dropped; 11 ruler lines carried, 459 emptied). Its one clash with link 6: `part_closures` still reports judges by
   fingerprint while the id hashes the judge instrument (L1.8 closes it).

**WAITS-ON** (at `<BASE>`; any false: stop, build nothing, say which)

| Guard | Check | Must print |
|---|---|---|
| b1b2 is whole | `git rev-parse origin/arc/b1b2-2` | `5bfb4ac3f…`; `report.md` on `origin/out/b1b2-report` says links 4, 5 and 6 are built |
| the map | `git grep -c "class EvaluatorFacts" <BASE> -- promptpotter/domain/scoring.py` | 1 |
| levels | `git ls-tree --name-only <BASE> promptpotter/domain/cell_fold.py` | nothing |
| part ids in the one-number records (link 6) | `git grep -c "def knob_part_ids" <BASE> -- promptpotter/application/scoring/formula/compiler.py` | 1 |
| the step is the tail | `STEPS[-1].why` starts `b1b:` and its to-key equals `landing_key.json`'s `key` | true |
| not landed | the tail step of `origin/release/next` does not start `b1b:` | true |

**File set** (a file outside it: name it in the report with its reason)
- **Link 1:** `application/maintenance/steps.py`, `domain/evaluator.py`, `application/scoring/formula/compiler.py`,
  `assets/datasets/defaults.yaml`, one new home under `tests/edges/step_homes/`; `application/maintenance/landing.py`
  (`plan_landing` reads kept answers), `domain/ruler.py`, `bench/difficulty.py`, `bench/held_out.py`,
  `views/measurement_log.py`, `domain/fitness_fold.py` (`cell_record` binds `cache_hit` and `node_rankings` as `{}`),
  `scripts/build_specs.py` (L1.8), and the served files `RulerScope` moves (`openapi.generated.json`,
  `types.generated.ts`, `served_contract.py`).
- **Link 2:** `application/scoring/formula/` (`compiler`, `functions`, `matchers`), `application/scoring/` (`paired`,
  `closed_rounds`), `application/bench/` (`difficulty`, `node_context`), `application/initialization/` (`open_cycle`,
  `wiring`), `application/intelligence/rasch.py`, `application/mask/load.py`, `application/datasets/draft_patch.py`,
  `application/pipeline_resolve.py`, `application/session.py`, `domain/` (`campaign_config`, `cell_bindings`,
  `dashboard_rows`, `evaluator`, `fitness_fold`, `scoring`), `tests/rules/test_search_point.py`.
- **Link 2, not prototyped:** `domain/l4/` (`proxies`, `cells`), a connector's `cell_bindings`,
  `scripts/function_verdicts.py`, `scripts/gatehouse/faults.py` (its row `_row_binder.bind_rows::(BindingAbsentError,
  NameError)` names a def that moves), the webapp's `Criterion.tsx`, `CandidatesPane.tsx`, `PinMask.tsx`, the docs of L2.9.
- **Link 3:** `domain/` (`fitness_fold`, `scoring`, `arm_reading`, `narration`, `dashboard_fold`, `round` only if its
  scoreboard read moves), `application/scoring/formula/functions.py` (`SERIES_ROWS`: the one table sits in `domain/`),
  `application/intelligence/rasch.py`, `application/bench/line.py` (`own_level`), `application/mask/load.py`,
  `application/pipeline_resolve.py`, `application/views/` (`readout.py`, `measurement_log.py`, `hierarchy_listing.py`,
  `render/phase.py`, `render/candidate.py`, `render/primitives.py`, `render/ansi.py`), `application/inner/tasks.py`,
  `shared/composite.py`, `optimizers/potter/dispatch/injections/panels.py` (a request site: byte-equal), the webapp's
  `RoundFileView.tsx`.
- **Link 4:** `assets/datasets/justlogic/family.yaml`. **Every link:** the generated files of § Keys.

**You amend that one `Step`; you add none.** Its from-key stays. Its to-key is your tip's landing key.

**Start:** `git fetch origin && git checkout -B arc/b1b3 <BASE>`. Print at base: the landing key, `SERVED_CONTRACT`,
`behaviour_keys.json`, `--digests`, `BASELINE`.

**Census first, one line per item below:** run its red case at `<BASE>`. Links 5 and 6 may have closed some. A closed
item is named and dropped. Known closed: a map-valued part compiles (link 5); `contract_revisions` is gone (link 6).

## Link 1: everything the landing files [L]
Size in the prototype: `steps.py` +292 / −178; the ids about +40 / −30.

**L1.1 One frozen text is wrong (new, link 5).** The step's round parts spell `error_rate: average(error)`; the shipped
defaults say `average(errored)` (`_B1B_ROUND_PARTS`, `for x in ("error", "degraded")`). So the step writes a map nobody
ships into every whole holder and archive stamp, and no migrated id equals a compiled one. Fix the pair. **Then prove the
class of bug gone:** probe P1 asserts the frozen map equals `defaults.yaml`'s.

**L1.2 The ids at rest**, in `domain/evaluator.py::closure_id`, `compiler.py::_part_id` and the step's copy, together:
- The `judges` and `bound` clauses are hashed only when they hold something. An empty dict is not said.
- A text is hashed as Python spells it (`ast.unparse`): `f(a,b)` and `f(a, b)` are one id.
- The rank pair's source is the ranking row and its revision, `"rr/1"`, or `"backend_rank"` where no part ranks. It is no
  longer another part's id.
- A judge's clause is `judge_instrument({term: spec})`, not `Judge.fingerprint(spec)`. A campaign's cells already file
  that value (`bank_partition.cell_identity[<node>]["judge_instrument"]`), so the step reads it and holds no rubric.
  This replaces b1b2's four frozen rubrics and its "a mismatch is untranslatable". A campaign with two judges gets an id
  no compile gives: its ruler starts cold and nothing else is lost. Name it in the report. Chain b2 deletes the clause.

**L1.3 A map need not write its own `objective` and `hit`.** This is the lead's rule "a role left unset means the
`fitness` role's part, and `hit` compares with the part's top".
- `defaults.yaml` loses the lines `objective: fitness` and `hit: fitness >= 1`. Its `graded_parts` line stays whole: a
  code default for a knob raises at import (`refuse_code_defaults`), so the unset thing is the TEXT, not the knob.
- One def in the compiler adds the two texts where the knob names `objective` / `hit` and the map lays none:
  `objective` = `<fitness part>`; `hit` = `<fitness part> >= <its derived top>`, spelled `1`, never `1.0`; with no finite
  top, `hit` = `<fitness part>` and the role check refuses it.
- Every other name the knob holds and the map lacks is refused, as now: that is the typo guard.
- A map that writes the two texts and one that does not get equal ids. The step never writes them into a whole holder. A
  partial holder keeps `objective: fitness`, which clears an inherited composite.
- Red at `<BASE>`: `accuracy: clamp(1 - label_match(predicted, ground_truth))` with `graded_parts.fitness: accuracy`. A
  right answer reads fitness 0.0, composite 1.0, hit 1.0. Wanted: 0.0, 0.0, 0.0.

**L1.4 The step loses nothing it was told to keep.** b1b2's § The step items 1, 2, 3 and 5 are the text. The step does not
follow them in these places:

| Red case at `<BASE>` | Wanted |
|---|---|
| an errored `sample_scored` line of category `SERVER`, columns 0.0 and 0.0, becomes `parts {fitness 0, hit 0, objective 0}` | `parts: {}`. Decide on the line's `error_category` against a frozen literal: `CLIENT`, `PARAMETER_REFUSED`, `PIPELINE`, `HALTED`, `UNKNOWN` |
| an archive row stamped with `dials` or `fields_match` is deleted | every row stays: translated, or under the defaults' map, counted by reason. **A row is the answer somebody paid for** |
| `max(0.0, min(1.0, env_reward))`, a judge's term, `rr(ground_truth_rank)`, `agent_step_turns`: the campaign is wiped | translated. A binding the frozen table lacks is a judge's term, a `*_step_turns` column (`turn`), or an `observation`: the criterion compiled when it ran, so its table held it |
| `dials`, a lock: the campaign is wiped, then its mint command refuses the landing | b1b2's rules: one factor a dial, `keep(x, w, median(x, rows=origin))` or the unit form; the root's `scoring_locked` becomes `evaluator_bound`, each value read off the realized `per_cell` text (`/ max(<anchor>, <term>)`) |
| `fields_match(predicted, ground_truth)`, `field_hits` | `average(fields)` and the `fields` part; `parts.fields` |
| a command or a draft no rule translates refuses the landing | the ask goes with its acks, the draft drops whole, both counted by reason. Only an account's own `dataset.yaml` or `family.yaml` may refuse |
| a kept campaign forked from a wiped one refuses the landing (`_wipe_campaigns`) | the wiped set is first closed over the parent edges, both ways |
| `unscored` is filed under every name of the map | under the parts the roles read, as a live grade files it |
| a part's unit is the one filed (`rr`, `list_rr` filed `rate`, live `score`; `1.0 if label_match(…) else 0.0` filed `score`, live `rate`) | the unit the frozen table derives, as for the other parts: one campaign never reads "40%" beside "0.40" |
| `node_recall: {}` and `cache_hit_rate: {}` on every cell of a chain with no ranking or cache node | the binding is left out where no such node runs, on the step's cells and on live ones |
| a held-out answer whose payload names its campaign by prefix finds no map (`_b1b_commands`): it stays untranslated | it finds its campaign's map |
| a verify or held-out ack whose campaign is gone (deleted earlier, or wiped by this step: `_wipe_campaigns` leaves command rows) keeps `scorer_id` and no `parts`, counted nowhere; the proof passes (`CommandAckRecord.answer` is `dict[str, Any]`), then `dispatcher.py::kept_answer` raises `ValidationError` on a retry or a host read | an ack the step cannot place drops with its command, counted (as `_commands_of_kind_dropped` does). **The proof reads every kept answer:** `application/maintenance/landing.py::plan_landing` reads each applied ack's `answer` by `dispatcher.py::kept_answer_shape` of its ask's kind, so no untranslated answer passes again |
| a held-out ack is re-id'd under the campaign's DECLARED map (`HeldOutPayload` names no cycle): under a mint override (`per_cell: "fitness * 0.5"`) the ledger's `bench_scored` files `evaluator_aebace4b`, the ack `evaluator_455b41a1` | the step reads the command row's filed `subject` (`cycle:{campaign}/{cycle}`: the live holder for a held-out, the leaf for a descend) and takes that cycle's map. This also closes the prefix row. A subject whose cycle the step holds no map for is the row above's drop |
| `_b1b_sample_folds` writes `parts: {}` ("reads no part") on an old fold row, a value nobody measured | the translator goes: `archive sample_fold` is `Fate.CACHE` with `drops_rows`, so the landing drops each such row and counts it, and the reader refolds |
| an account `family.yaml` whose panel says one `scoring:` line gets all 12 parts written (`_b1b_authored` sends `panel.inner_campaign.scoring` through `_b1b_inner`): a pin no later defaults change reaches | a layer translates only the keys it holds (b1b2 § The step item 1): both holders (the account file and `resolved_run.experiment`) take the layer, `_b1b_layer(inner.pop("scoring"))`, and `_b1b_inner`'s whole-map form goes: a whole map in the record against a layer at the next launch reads as a moved panel |

- **A fork's own lock translates; it is not a reason to wipe.** b1b2 calls it untranslatable, since its anchors are the
  fork's, not the origin's. The wipe takes the campaign and every fork. Instead lay the fork's REALIZED text (literal
  anchors) in its start and drop the lock line. Never file its anchors under `median(x, rows=origin)`: there they read as
  the root's (the case tried: 812.5 against the root's 945).
- **What is still untranslatable:** a key outside the five, a dial on an unknown term, one part laid twice, text that does
  not parse, `fields_match` on other arguments, two different ranking rows.
- **One known gap:** the step hashes a whole holder's `hit` as `fitness >= 1`. A fitness whose text tops out below 1
  (`0.5 * fields_match(…)`) compiles to another threshold, so its filed id is no live id. Count and name such campaigns.

**L1.5 The ruler.** `projects/*/ruler.jsonl` (and an inner tree's) is a RUN file the step never walks, so any home holding
one refuses the landing: `scope.scorer: Extra inputs are not permitted`.
- **A ruler is keyed by the closure id of the part it reads: the composite part.** At `<BASE>` `RulerScope` keys on the
  whole evaluator id (`bench/difficulty.py::session_ruler_scope`, `views/measurement_log.py`) while it reads one number,
  so editing a round part such as `mean_latency` splits the tenant's δ scale; `restamped(...
  objective_id=stamp.scope.evaluator)` misnames it too. Link 6's own rule ("every key that reads one number reads its
  part's id") decides it. **Accepted move:** campaigns whose maps differ only in parts the composite does not read now
  share one ruler. A choice that moves on a leg by it still stops you.
- `RulerScope.evaluator` becomes `RulerScope.part`: the composite part's closure id, its docstring with it.
  `flat_ruler_id` reads it; `judging_ruler`'s `objective_id` goes (callers `difficulty.py`, `held_out.py`,
  `measurement_log.py`). `RulerScope` is served, so SC moves at link 1 by this alone: accepted.
- While the ledgers are mended, note per campaign its old id → its composite part's new closure id, in the def that
  re-keys the one-number records (`_b1b_reid`). Each ruler line takes the id its own campaign noted for the line's old
  `scope.scorer` (bound and unbound differ), else the id any campaign noted for it. `_b1b_reid`'s `scope` branch files
  that part id where it now files `evaluator_id`, on ledger stamps too. A ruler stamp's `"flat:<scorer id>"`, wherever it
  is filed, becomes `"flat:<that part id>"`.
- A line of an id no ledger files keeps its place (a version is a count of lines) and gives up its rows, counted. The
  prototype carried 11 lines and emptied 459 on a real home under the evaluator-id key: recount under the part key.

**L1.6 The L4 seats that will be bought again** (not prototyped). b1b2's report says its step does not do this. Count and
name them as b1b2's § The step item 6 says: a bank row whose `source_pin.kind` is `seat`, its `instrument`, and its inner
campaign's billed cost, or "cost unknown" where that campaign is gone, as `did` lines, counted only on the walk that translates the seat's
outer cycle's ledger (a second walk counts nothing). Link 6 moved every L4
`cell_key` (the shipped seat `cb3f1f46b87a74ae` → `d12be0b0488ba58b`, map unchanged): the key now always carries the
`{part: closure id}` dict where the parent left an empty revision dict out. Your ids of L1.2 move it once more; one
landing, one re-buy.

**L1.8 The freeze compares what the id hashes.** `scripts/build_specs.py::map_freeze` records texts, revisions and
judges, while `closure_id` also hashes each binding's source, the bound values and the `named` bit; `part_closures`
re-derives `_part_id`'s inputs beside it. Red: composite moved from `objective` to `score` moves `objective`'s id with its
recorded inputs equal, so the freeze refuses a legitimate move and the only way past is hand-editing a generated file.
`closure_id` exposes what it hashes (its `said`); the freeze files and compares all of it, and compiles each shipped map
with its connector's bindings, so the ids it files are the ones runs file (the freeze files promptpotter-self's
`fitness` as `part_1b1e5604`, its connector bindings unbound; a run compiles `part_04bdf1cc`). Land L1.2 and L1.8 in one
regeneration of `function-verdicts.generated.json`: L1.2 alone moves every id under the inputs the old freeze records,
which that freeze refuses.

**L1.7 Step homes** (not prototyped as committed files). A home is written by the code at a key, never by hand: check out
`cd194af15` in a scratch worktree and run its own leg,
`offline_run.py --child potter --criteria --rows=40 --rounds=1`, under `child_env() | leg_env(…)`. Its data root, 30
seconds later, holds at the key the step leaves: a dials campaign, its lock, its archive stamps, its commands and a
two-line ruler. Trim it to what the loader needs. Add to it, by editing single lines of that home:
- one `sample_scored` line of category `SERVER` and one of `CLIENT`;
- one campaign on `max(0.0, min(1.0, env_reward))` with its archive stamp;
- one ruler line of an id no ledger files;
- a verify ack and a held-out ack whose campaign is kept, one whose campaign is gone, and one under a mint override;
- an old `sample_fold` row, which the landing (not the step) drops and counts. At `<BASE>` no home walks the
  kept-pass-reading branch.

If the home would raise `test_lines` or a file cap, say so; it is not a test function.

**Probes, link 1.** The prototype proved links 1 and 2 together, never link 1 alone. The compiler at `<BASE>` still refuses the
shapes of L2.4's first row, so at link 1 P1 covers every shape `<BASE>` compiles; name the others. **P1 closes whole at
link 2.** The step translates all of them at link 1, and the `env_reward` campaign sits in the home from the start: if the
landing's proof compiles its map and refuses it there, add that campaign to the home in link 2.
- **P1, ids and facts.** For each shape below, the step's translation and the compile give one evaluator id, one id a part
  and equal facts: `label_match`, `em_match`, the 0.75 form (`P if P else 0.75 * label_match("false", ground_truth)`), the
  `floored` form of the `promptpotter` connector, `env_reward`, a `per_cell` with a literal length factor, dials unbound
  and bound, `rr(ground_truth_rank)` alone and with a `per_cell`, a judge's term, `agent_step_turns`, `fields_match`,
  `matcher`, null, `per_cell: null`. In the prototype all are equal, but for two facts of the 0.75 form nobody reads (its
  value set, and `hit`'s `reads_right`): file one line, do not build it.
- **P2, landed equals native. The strongest check here.** The `--criteria` leg run at `cd194af15` and landed by your tip,
  against the same leg run at your tip: each ledger's sequence of evaluator ids (unbound, then bound), its `evaluator_bound`
  values, its levels and its ruler scopes are equal. They were in the prototype.
- **P3.** The new home lands, twice, the second time counting nothing, and the counts it prints name all five cases (outage,
  dials stamp, dials campaign with its command, `env_reward`, ruler). `tests/edges/test_step_homes.py` alone is green.
  The prototype's step also landed one real data home in a dry run: 250,397 archive rows, none of them dropped.
- **P4.** `git grep -c "archive row(s) dropped" -- promptpotter/application/maintenance/steps.py`: 1 → nothing.

**Stop-ifs, link 1:** an id the step files differs from the compile's for a P1 shape `<BASE>` compiles; a home's second walk moves a byte; an
archive cell row count falls; a choice moves on a leg.

## Link 2: the evaluator [no L expected beyond the ids of link 1]
Size in the prototype: +719 / −632 over the compiler, functions, matchers, bindings and their readers.

**L2.1 One parsed expression.** `_MapPart`, `_parsed_part`, `_evaluated`, `compile_expression` and `_row_binder` each parse
or evaluate and word their own errors. They become one cached record: source, text, tree, code, the names it reads, the
functions it calls, its `rows=` aggregates; with "evaluate on a record", "as one number" and "with these values bound".
Channel measurands (`evidence/metric_catalogue.py::compile_metric`, `scoring/paired.py::_Reader`) keep calling
`compile_expression`. They do not become parts of a map here: a `_Reader` holds sheets of several campaigns, each with its
own map, and reading a text over such a sheet is chain e1's `Evaluator.cells` / `read`. In `_Reader`, catch
`BindingAbsentError` alone: today a wrong expression reads as "no data" (not prototyped).

**L2.2 A function row states what it answers.** `Function.value_set` goes. In its place `answers`, a callable from its
arguments' ranges to its own, and `many`, for a row answering a list or a map. A range is a value set or none, `lo` and
`hi` that may be infinite, and a unit or none.
- `clamp` [0, 1]; `min` / `max` combine one-sided bounds; `keep` [0, 1], and it refuses a weight outside 0..1; `rr` and
  `list_rr` [0, 1]; matchers and `same` {0, 1}; `field` answers its first argument; `average` and `median` their
  argument's; `abs`, `exp`, `sqrt`, `bool` theirs.
- A binding's row states its unit; `_unit_of` and every branch on a function's name in the range walk go.
- No division and no power in the walk: `potter/criteria/halved` would rescale its θ.
- `Function` is a published plug-in contract: say so in `docs/developer/stable-api.md` if it names `value_set`.

**L2.3 A binding row states what the compiler asks of it** (`CELL_BINDINGS`, `domain/l4/proxies.py`, a connector's):
- what it holds: one number, text, or many values;
- what it tells of: the answer, the label, the rank, or neither;
- whether an errored cell measures it.

`_RUN_VALUED`, `_MEASURED_ON_ERROR`, `_LABEL_TERM`, `_PREDICTED` and the inline name lists go. (A field named `holds`
collides with the method `CellBinding.holds`.) The rows in `l4/proxies.py` and in connectors are not prototyped.

**L2.4 What the compile refuses, by name, and what it now takes**

| Text | At `<BASE>` | Wanted |
|---|---|---|
| `max(0.0, min(1.0, env_reward))`, `fitness * keep(tokens, 0.1, median(tokens, rows=origin))`, `rr(ground_truth_rank)`, `list_rr(…)` as a role's part | refused: "no derived bottom: write `clamp` or `max`" | compiles |
| `(fitness + hit) / 2`, `fitness ** 2`, `round(fitness, 2)`, `max(0, fitness - 0.1 * n_turns)` as a role's part | refused with advice that does not work | refused: "write `clamp(...)` around its text"; that text then compiles |
| a role's part with no finite top, or with one value on every cell | `UnrangedResponseError` after a paid origin | refused at compile; the error and `graded_response` go |
| `average(tokens, latency, rows=origin)`, `max(tokens, 5, rows=origin)` | binds the first argument, says nothing | refused |
| `clamp(tokens, rows=origin)`, `keep(…, rows=origin)`, `median(rows=origin)` | compiles, `TypeError` / `IndexError` at the origin's close | refused: `rows=` belongs to a series row over exactly one one-number argument, no other keyword |
| a part named `average`, `label_match`, `min`, `"my part"`, or like a binding or a keyword | `RecursionError`, or accepted | refused |
| a generator looping over a bound name | shadows it | refused |
| two parts calling `rr` | refused | compiles; only two DIFFERENT ranking rows are refused |
| a part misspelling a binding | filed as `unscored` on every cell | refused at check-in, for every part (`proven_evaluator`), not the roles' alone |
| `objective: fitness` over a `fitness` that reads `rate` | fitness "50%", composite "0.50" | one unit: a name's unit is its part's |
| `median(tokens * 2)`, `median(1 - errored)` | one value a cell | a fold over rows. As a level it must be written as a part of its own; the refusal says so |
| `graded_parts.fitness: mrr` with `mrr: clamp(rr(ground_truth_rank))`, or `mrr: list_rr(predicted, ground_truth)` as a mere observation | raw `KeyError: 'mrr'` (`_part_id`'s `ids[rank_part]`: `recall_at` can come first) | compiles: the ranking part takes its id first, as the step already sorts it |
| a round-level part over more than one fold: `1 - average(errored)`, `average(tokens) / average(latency)`, `mean_cost * 1000`, `max(average(tokens), 1)` | refused (`_rows_fold`) | compiles: the expression is evaluated over the folded values. This is "any formula" |
| an observation named `cache_hit`, `node_rankings`, `error_rate` or `recall_at` | the first two refused as a bare `ValueError` | refused by name, worded like every other refusal |

**L2.5 A cell.**
- **An errored cell is graded by its closure.** A role's part whose closure reads a binding the cell lacks is its `lo` where
  the error is charged, absent where not. Red: `clamp(0.5 * fitness + 0.5 * (1 - degraded))` on `CLIENT` gives composite
  0.5 (wanted 0.0); `0.0 if errored else fitness` on `SERVER` gives 0.0 (wanted absent).
- **A role's column is the cells that hold it**, with its own n. The all-or-none raise (`UngradedCellError`) goes. Red:
  three answered cells, one without a price, under `clamp(fitness * keep(cost, 0.1, 0.002))`: `fold_cells` and
  `responses_of` raise. Wanted: n = 2.
- **A part no role reads never stops a run.** It files `unscored` where it raises. Red: `speed: 1 / latency` at latency 0.
- `CellSheet.hit` and `dashboard_rows.py::sample_status` read the `hit` part as it is: the second `>= 1.0` goes.
- `NO_CELLS` names a part `"-"` its facts lack, so `fold_cells(NO_CELLS)` raises `KeyError` (not prototyped; one line).

**L2.6 One bind.** `Resolution.over_origin(cells)`: the resolution with every pending `rows=origin` aggregate at its value
over *cells*, one reading another's part after it.
- It refuses by name, before anything is filed: an aggregate a role's part reads that no unerrored cell gives a value, and
  a value that breaks that part on those very cells (`median(cost, rows=origin)` = 0 under `keep`).
- Its rank pair is bound in the record the aggregate reads: `median(ground_truth_rank, rows=origin)` has a value.
- An aggregate no role reads and no cell gives stays absent. It refuses nothing.

| Caller | Cells | Files |
|---|---|---|
| the origin's close (`node_context.py::_bind_origin`), at the ROOT's round 0 only | the read's | `evaluator_bound`, once |
| every launch (`wiring.py::bind_resolution`), where something is pending and the root's origin closed | the root's round 0 off the archive | `evaluator_bound` on that run's ledger, beside `record_resolved_run` |
| a lens (`mask/load.py`) | the same | nothing |

`read_laid_spans` keeps each ledger's LAST bound record, so a record states every value its own span holds.
- **Proof in the real loop** (a scratch copy of `run_forked_origins`, never committed): two forks laying
  `clamp(fitness * keep(<x>, 0.1, median(<x>, rows=origin)))`, for `tokens` and for `cost`. At `<BASE>` the first binds
  1279.0, its own prompt's median, after its read; the second files 0.0, then stops on a raw `ScoringFormulaError`. In the
  prototype the first bound 945.0, the root's, before any read; the second is refused by name with nothing filed.
- **The lens** `evaluator:objective=clamp(fitness * keep(tokens, 0.1, median(tokens, rows=origin)))` on the criteria leg's
  campaigns: composite `None` → a number. A lens naming no part of the map is refused, listing the parts it may name.

**L2.7 A draft** (`draft_patch.py::_drafted_evaluator`). It keeps the running rows while they grade the new bank's every
truth (red: `em_match` re-drafted to `label_match` on a re-upload). Where no row fits and every truth is a JSON object, it
drafts `clamp(average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth)))`; today such an upload
cannot start.

**L2.8 The webapp's lens field** (not prototyped). `Criterion.tsx`'s placeholder is built from the served
`graded_parts.composite` and `.fitness` its two callers (`CandidatesPane.tsx`, `PinMask.tsx`) already hold; with none
served, no placeholder.

**L2.9 Dead.** `matchers.py::contract_rows(formula)` and `parsed_formula`. Re-point `tests/rules/test_search_point.py`
(`reply_form` takes row names), the docstring in `domain/l4/cells.py` and `docs/concepts/l4.md`.
**Docs:** `docs/concepts/scoring-and-memory.md` (its `keep` example is now accepted: say which bottom it gets),
`docs/methods/verdict-resolution.md` (it cites `graded_response`), the layer `CLAUDE.md`s that name a def you move. No page
names `rank_within`, `in_ranking`, `node_rankings`, `mean_latency` or the rows scope yet: `scoring-and-memory.md` does.

**Probes, link 2**

| Check | At `828129711` | After |
|---|---|---|
| `git grep -nE "_MapPart\|_parsed_part\|_evaluated\(\|_unit_of\|_RUN_VALUED\|_LABEL_TERM\|_MEASURED_ON_ERROR\|graded_response\|UnrangedResponseError" -- promptpotter docs ':!*.generated.*'`, matching lines | 42 at `<BASE>` (3 with the prototype: the files it did not reach) | 0 |
| `git grep -nE "parsed_formula\|def contract_rows\(formula" -- promptpotter tests` | 3 | 0 |
| every row of L2.4 and L2.5, as a printed throwaway | the "at `<BASE>`" column | the "wanted" column |
| P1 whole, every shape | the shapes of link 1 equal | all equal: the walk now states units and bounds, so the step's frozen facts must follow |

**What moved on the prototype,** against `828129711`: potter's straight run, its `--charged` run and the L4 smoke run,
evaluator ids alone, no request, no choice; the criteria leg, nothing. No other leg was run. 18 test files that touch these defs passed as they stand (one re-pointed).

**Stop-ifs, link 2:** a request moves; a choice moves; a P1 shape's id or facts part from the step's.

## Link 3: one level reader, and every printer reads it [SC]
Not prototyped. It reads link 5's arm fold; each red case ran at `828129711`.
- **One reader.** `fitness_fold.py::arm_fold` and `level_of` disagree. Red: `clamp(1 - tokens / 1000)` with one answered
  cell and one uncharged server error that filed a bill gives 0.6 on n=2 from `arm_fold` while its `total` is 1, and 0.3
  from `level_of`. The scoreboard ranks on the first (`domain/round.py`), so an order can move. Under
  `clamp(fitness * keep(cost, 0.1, 0.002))` with one answered cell unpriced, `arm_fold` gives a level while `level_of`,
  `own_level`, `responses_of` and `mask_reading` raise `UngradedCellError` (the live line, `narration.py`, and the mask
  read the raising one). **Wanted, as L2.5's column:** 0.6 on n=2 from every reader (the cells holding the role's part);
  `total` stays 1. The fold does not move; `level_of`, the column and `responses_of` do (they feed θ: `race.py`,
  `ruler_rows`), so a θ or a rank that moves on a leg stops you. One def reads a role's level and states its own n;
  `level_of`, the fold and L2.5's column all call it. `pooled_band` / `level_band` / `_keyed` fold into it, and the
  series rows are one table, not three (`_SERIES`, `SERIES_ROWS`, `ROWS_FOLD_ROWS`).
- **The served n is the fold's.** `domain/arm_reading.py` wraps the level again with `n=fold.total`. Red: three cells, two
  unpriced: composite 1.0 on n=1 in the fold, served as 1.0 on n=3. Pass the fold's level itself.
- **A ranker that ran and found nothing is a miss.** Red: 10 answered cells, one ranked first, nine whose ranker returned
  one candidate or none: `recall_at` 0.1 before link 5, now `Recall: top-1=100% top-5=100%` on n=1, beside
  `node_recall` 0.1 on n=10. Where a ranking node ran, an empty ranking binds as a miss. A cell with no ranking node
  stays unmeasured.
- **Every keyed level prints under its own name, with its unit and n.** `phase.py` and `render/candidate.py` ask for
  `recall_at` and `fields` by name. Red: the same map part named `by_field` has levels and prints nothing. The
  justlogic line prints `mean_cost=0.000` for $0.0002, and tokens twice. One loop prints each level's own text and n,
  in the webapp too (`RoundFileView.tsx`; `criterion_reads` serves the level, not a bare number). A mean whose binding is
  already printed is not printed again.
- **The readout's reference.** `views/readout.py` asks `reference_level("objective")`; the keys are the role words, so it
  is always `None`. It asks for `"composite"`.
- **A true/false observation has a level.** `_scalar` drops booleans: `pass_rate: average(passed)` over True/False gives
  none. A bool binds as `float(value)`.
- **A stored answer is graded with its nodes.** `pipeline_resolve.py` compiles with `nodes=()`, so the sample page and the
  archive read `node_recall` and `cache_hit_rate` as empty where the run read values. Pass the filed configuration's nodes.
  The nodes half is yours; `filed_evaluator`'s connector-bindings half stays b2's. Its callers: `measurement_log.py` and
  the sample page.
- **An L4 seat's own fitness part.** `inner/tasks.py::_laid` clears the seat's map to the defaults but not its
  `graded_parts`: a seat with `graded_parts.fitness: accuracy` raises "the evaluator names no part". Clear both.
- **These print into L1 requests and stay byte-equal on every leg:** `shared/composite.py::render_composite_block` /
  `_pairs` / `extract_level_names` (`panels.py::_r_measurand` prints `fold.values()` through them), the keys and values of
  `ArmFold.levels`, `paired_reading.py::level_text` (`panels.py::_edit_row`, `layer_state.py`), `level_band`
  (`panels.py`), `arm_reading.py::fold_fitness_text` (the L4 outer's cell transcript, `inner/transcript.py::_arm_line`),
  and the order of `Round.ranked()` (`bundle.py::election_table_rows`). A deduplicated mean is a printer rule, never a
  level dropped from the fold. `SHORT_NAMES` reaches the readout alone: drop `source_recall` and `candidate_recall`.

**Accepted moves, link 3:** `SERVED_CONTRACT` (`criterion_reads` serves a level; run `gate.py --web`); printed lines; the
`recall_at` level where a ranking node ran and returned nothing; a level that the one reader now reads off an errored cell
that filed a bill, or off an unpriced answered one.
**Stop-ifs, link 3:** a request moves; a choice moves; a level moves on a leg other than by an accepted move (print its
cells). Link 3 may be dropped whole and links 1 and 2 stand without it: then each bullet above goes to the report's
"to file" list.

## Link 4: the justlogic map says its length once
`assets/datasets/justlogic/family.yaml` spells one length factor three times. A commit of its own, last:
```yaml
    length: clamp(keep(tokens, 0.08, 692))
    objective: clamp(length * (0.2 + 0.8 * fitness))
```
Keep its comment block; correct the two sentences describing the old spelling. The masthead's criterion falls from 194
characters to 37.
- **Accepted:** the evaluator's and the composite's ids, and the text of potter's `formula:` line in the L1 requests
  (three on the straight run). The scores are equal, and in the prototype's straight run nothing else moved.
- **The cost, for the report:** a justlogic campaign the step translates keeps the long text, so it no longer shares the
  shipped map's id, and a new campaign starts its ruler cold.
- **Stop-if:** a choice moves, or a score differs at bit level. Drop the link then; links 1 to 3 stand without it.

## Keys
- **L:** moves only if a filed model moves. The step's to-key follows; print why. In the prototype it moved
  `245eb6d2…` → `92baf8ad…` by the `commands/resolve-origin` digest alone, through the new `CellBinding` fields.
- **T:** every banked L4 seat's `cell_key`, by the ids of L1.2. Link 6 moves it already, so in one landing it is one re-buy.
- **Behaviour keys:** all may move, by the deltas named above. **SC:** moves at link 1 by `RulerScope` alone (accepted); unmoved by links 2 and 4; link 3 moves it.
- Regenerate, once a link: the freeze table (`scripts/build_specs.py`), the step homes' expectations, the generated specs,
  `behaviour_keys.json`, `estimator_corpus.json`, `function-verdicts.generated.json`, `BASELINE` with its reasons.

`package_lines`: expect a net rise of about 200, over half of it the step's translations (the prototype: 112,613 →
112,822). That is the fix's substance: raise the row and say so. The prototype also passed `model_copy_updates` (131 of
130) and `p_record` (12 of 11): reach the shape without them, or raise each with its reason.

## What chains b2 and e1 share with you
Both are briefed on b1b2's names. List in your report each def they cite that you renamed or merged:

| Theirs | Yours |
|---|---|
| b2 removes `closure_id`'s judge clause and re-keys only its readers | that is L1.2's "said only when it holds something" |
| b2 J6: `_range` "gains one branch" for `score_of`'s table | the row's `answers`, and a branch for the dict literal beside the list's |
| b2 rewrites `_cell_reader`, `evaluator_of`, `Grading`, `filed_evaluator` | you keep their names; `filed_evaluator`'s poorer compile (a filed answer graded without its connector's bindings) stays b2's |
| e1 adds to `ROW_SELECTIONS`, `validate_ast`, `compile_evaluator` (`over=`) and a `PAIR_ROWS` table with bounds | bounds are a row's `answers` |
| e1 E5: `Evaluator.cells(text, rows)` and `read(text, rows)` | L2.1 leaves channel measurands for them |

Both guard on `EvaluatorFacts`, `reads_right`, `ROW_SELECTIONS`, `graded_parts` and a tail step starting `b1b:`. Keep those.

## Stop, and name it
- `<BASE>` lacks a guard, or a file here has another owner's uncommitted reshaping.
- A decision here contradicts the tree. Never redesign it.
- An archive row, a cell or a campaign is lost that § L1.4 does not name.
- The same link fails its proof twice.

## Report (`report.md` on `out/b1b3-report`; `common.md`'s form, this first)
- Each item of L1, L2 and link 3: `TAKEN`, `ALREADY GONE at <BASE>`, or `STOPPED: <why>`.
- P1 and P2 printed whole. What the landing says over the new homes.
- Every digest move, old → new: the landing key, `SERVED_CONTRACT`, each behaviour key, the estimator, the shipped L4
  seat's `cell_key`. b1b2's commits named none of them.
- Lines + / − per link, and `package_lines`' reason.
- **To file, one line each** (you build none): the 0.75 form's two filed facts; `theta_caveat` reads the fitness part while θ
  is fit on the composite; `mask/tree_lens.py::FITNESS` prints in the catalogue's unit, not the part's; the candidates
  toolbar's hover text says how a lens is laid, not what for; a formula field lists none of the names it may read; the
  setup step's titles read `fitness (fitness)`; `Grade.reading(key)` answers the first part's reading and does not say whose;
  the step drops old per-node recall where no node was filed (a real ranking chain loses it); grading 150 cells went from
  15 to 30 ms; second owners of a part's number (`phase.py`'s `Degradation:` beside `degraded_rate`, `round_analysis.py`'s
  own `error_rate` and top-k, `row_diagnostics.py`'s cache test beside `cache_hit`); `Walk.scores` folds on every access;
  `scripts/offline_run.py`'s `ROUND` and `ROW` picks name `objective` and `fitness` literally, where they should read the
  fold's own `graded_parts` (every leg is right today); r16e2's re-bill (`steps.py::_outer_row_billed`) left the 13 L4 folds
  above the cells it marked unknown with their old `mean_cost` / `mean_tokens`, which the step carries as the only record of
  a paid bill; `build_specs.py::_LEG_MAPS` restates `offline_run.py`'s `CRITERION_DIALS` / `CRITERION_HALVED` and
  `served_leg.py::NESTED_LENSES` by hand; `compiler.py::_unbound` duplicates `pipeline_resolve.py::filed_evaluator`;
  the pair `{evaluator.part(role): evaluator.role(role).id}` is spelled six times (one `Evaluator` method);
  `comparison.py::metric_measurand` compiles an expression its caller already holds; `OriginBenchPairedRecord.part` is
  filed and read by nothing; `paired.py::_reads_as_filed` misses a new ranking part; `build_specs.py::shipped_maps` keys
  family layers with backslashes on Windows; a translated fold files no `levels.hit` where a live fold does (its n is
  unknown).
