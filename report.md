# ln28: the seven chains joined on checkpoint 18

Base `2f30c5239f74110230ab2e500c8385ba96b1d7c5`. Arc tip `2fbe1c606` (`arc/ln28`). `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100.

**Joined, all seven, by cherry-pick:** `lg2` (3 + its fourth with item A), `gw1`, `fc1`, `cb1`, `cp1`, `hd1` + its judge patch, `pe1`. **Left out:** `gw1`'s `5f2269fe8` alone, empty here, since `lg2` had removed the row it removes.

**Gate at the tip** (`--py --web --against <base>`): 32 checks, 31 green; `equals-main` red on the moves below and nothing else.

**Item A: built** (`3d6cfb077`). Each ask is stated at its widest text, conditions ignored, and the row takes one hold for all of them. Both graders-capped legs and `grade-late` are green, holdout hunks identical to `lg2`'s. It needed one file past the two and their callers: `spend_book.py::summed`.
**Held more than before** (off the legs' `money_book.jsonl`): one-grader legs, nothing (ratio 1.0). `graders-capped` and its twin: $0.1442 held against $0.0837 while the first ask is out (1.72×), and 0.5% over the $0.1434 both asks came to before.

**Moved legs**

| legs | chain | what |
|---|---|---|
| `capo`, `diverged`, `pressed`, `pressed-resumed`, `resumed`, `skipped`, `skipped-resumed`, `unhealed`, `warm` (all capo) | `fc1` 6 | decisions, on purpose: the race settles one block later |
| `controlled/lone`, 3 arms each of `controlled` and `controlled-bare` | `fc1` 6 | the same; the gepa and potter arms move only in shared cells and requests |
| `capo/worse-arm`, `gepa/worse-arm`, `potter/every-judge`, `potter/graded-fitness-resumed` | `lg2` | the scenario itself changed: other arms, a yes/no grader, now pressed |
| `capo/replicated`, `levi/skipped`, `levi/skipped-resumed`, 7 `potter/l4-*` | `gw1` | one readout word: the pass line names its part |
| 4 new legs, 4 `capo-pobb` legs gone | `lg2` | |

**Requests:** no template or shipped text moves. Requests do differ in `capo/unhealed` and `controlled*`, which follow from `fc1`'s crowns (another parent is crossed over), and in `lg2`'s relaid legs.

**New keys**
- behaviour: capo `abde02f5ca3fcfe5`, capo-pobb `69368eace38354b5`, gepa `98cd559cebbe9067`, potter `37537b71ec7022d6`; levi and the estimator stand.
- treatment: capo `bf5c287a`→`2a4cb4ef`, capo-pobb `9dab8ccc`→`81e2bdf5`, gepa `64f078c2`→`d66c2e15`, potter `dd18630f`→`0a73d0ad`; levi stands.
- landing `86077977bc698602`→`f4712b7e651f7d08` (a pass's cells keep what their grade awaited, the verify line's `part`, the coupon's file): run data written before needs the operator's reset; accounts and money stay. Served contract `c6cdf9067ed5c8c1`.

**Across the chains**
1. A cell's evaluator: one way, `pipeline_resolve.py::resolved(...).evaluator`; a kept round reads its walk's.
2. A cell's price: one, `sample_measurement.py::node_figures`. `NodeFigures.cell` summed by hand beside `summed`; folded (−7).
3. The floor: one, `elimination_n_min` or the whole panel. `lg2`'s refusal names no second.
4. The untold task: one refusal, `mint.py::refuse_untasked`, for start, fork, embedded and seat.
5. Nothing else lost its last caller.

**Closed with one edit:** the evaluator's docstring, § 0009's sentence, named tuples in the TS types, the verify line's part, `null` over a dataset's value (kept: it clears it, in both doors).

**Hunks to look at**
- `views/measurement_log.py::_cycle_cells`; `compiler.py::_role_closure` with checkpoint 18's `_compiled(config.evaluator)`
- `sample_measurement.py`: `CellBill`, and the provider choice in `_reported_usage`, which closes `hd1`'s own "row to file"
- `domain/money_admit.py`: checkpoint 18's share and `cb1`'s reserve in one `admit`
- `connectors/dspy_module.py`: `hd1`'s patch, shortened
- `domain/layer_fold.py::fold_layers(one_act=)`: new parameter; it splits "keep nulls" from "refuse nodes typed for the optimizer this act leaves"
- `tests/rules/test_arms.py`: one builder states `part`

**Net lines against the base:** package +307 (`fc1` +120, item A +97, `cp1` +56, `hd1` with the patch +38, my closes +9, `cb1` +2, `pe1` −6, `gw1` −9), against the brief's ~170 without item A or the patch · tests +19 · scripts +124 (`lg2`'s legs) · docs −121 · generated −74.
Ceilings: `package_lines` 113046, `test_lines` 16907, `test_facts` 232, `p_unread_fields` 0; `domain_any_maps` 51 already stood at the base. The split in the ceilings' own commit body is wrong; the tip's commit body corrects it.

**Rows filed:** two under R32 (`fc1`'s), one under R27 (catalogues' "from the origin down"). **Cut:** R16's grader row, to its `overshoot` half. **Closed:** every row the chains closed; R07, R14, R18 and R35 left whole, R15 and R28 hold no row.

**Paper:** `paper/bbeh-comparison/bbeh_potter_runner.py` imports `cell_billing`, which is gone. Left alone; no check imports that folder.
