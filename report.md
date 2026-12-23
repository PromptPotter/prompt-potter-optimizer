# sg1: a seat is graded by its own dataset's grader

**One link, proven.** `arc/sg1` off `cc3418ad0` (ln6's wip, not in `release/next`; the brief names it). `origin/main` is `60157bd`, Fri Dec 18 12:00 2026.
No paid call, no wipe, no step (the landing key stands).

**Done.** The family's `evaluator` line, `_laid`'s clearing and the "declare `evaluator`" refusal are gone. The measurand left `tasks.py::_lever`: `InnerCells.owners` compared it, so it would have refused a panel of two graders. Its other readers read the seat's already.

**Lines.** `inner/tasks.py` 13+/19-, `matchers.py` one comment; `package_lines` 116050 → 116044, `test_lines` 17524 → 17512, `test_facts` 239 → 239. No fact added. `test_mint`'s one-measurand fact keeps only its ladder half. LEAN: yes.

**Gate** `--py --web --against cc3418ad0`: 33 checks, 1 red, `equals-main`, as the brief allows. It moves these eight legs and no other (all seat `justlogic`, `label_match` now): `nested/potter/l4`, `potter/l4-authored`, `l4-forked-in-walk`, `l4-forked-resumed`, `l4-pin`, `l4-renamed-rows`, `l4-replayed`, `l4-seat-refused`. Decisions, outer and inner requests moved in them; capo, capo-pobb, gepa and levi moved nothing.

**Digests**, base → tip: estimator `e51e39f5409ce5e6` → `8e0f93fb1eac1c34`; five treatments unmoved. `behaviour_keys.json` was stale at base: its five optimizer keys regenerate to the same values there and here. ln6 owes them too.

**Two graders in one panel**, a throwaway (no leg does it): the `pin` outer over `justlogic/d234` and `trec-coarse-8b` ended SUCCESS; its outer rounds read +1.00 and +0.50 on justlogic, +0.25 and 0.00 on trec.

**Refusal:** "the panel's `inner_campaign` names `evaluator`: a seat is graded by its own dataset's, declared in that dataset's `campaign:` block" (`pipeline_config_invalid`).

**For the lead**
1. `justlogic` grades fitness by `label_match`, 0 or 1, so no stop. Its `objective` holds a token-length cost (at most 8%), which now reaches its seats' inner search; `em_match` over the defaults hid it. The held-out lift reads fitness alone.
2. `graded_parts` in a panel is refused beside `evaluator`: it picks which part is fitness, so it was a second override.
3. A materialized panel on a live box that names an evaluator is refused by name after this lands. Not checked: I did not read the box.

**CHANGELOG:** "In a self-optimization run, each seat is now graded as its own dataset is."

## Census: seat datasets
Every fitness is `clamp(<matcher>)`, value set {0, 1}; none sends a judge. Before, every seat was sent `em_match`.

| dataset | panels | own matcher | moves |
|---|---|---|---|
| hotpotqa-distractor | run, dev, wide | em_match | no |
| trec-coarse-8b | trec | em_match | no |
| justlogic/d234 | run, dev, wide, pin, smoke | label_match (defaults) | yes |
| legalbench-fods | run, dev, wide | label_match (defaults) | yes |
| bbh-word-sorting-8b | sort, sort-wide | label_match (defaults) | yes |
| bbh-multistep-arithmetic-8b | multistep, multistep-wide | gsm8k_match | yes |
| bigbench-multistep-arithmetic-two/8b | multistep-gen | gsm8k_match | yes |

Forms: `em_match` "... as the exact span the source states — e.g. **Arthur's Magazine**."; `label_match` "... e.g. **TRUE**."; `gsm8k_match` "End with the final number on its own line as '#### 42'." On a closed label set the first two send one text, naming the labels.

## Seats, base beside tip (stand-in banks, seed 1)
The form is the solver node's `reply_form`; I read it off the resolved node, not off a sent arithmetic request. Treatment `9d1f75cbba74` in all.

| seat | grader | form | cell key | parts that differ |
|---|---|---|---|---|
| bigbench arithmetic | em_match → gsm8k_match | Arthur's Magazine → `#### 42` | `947a58e3cc520478` → `0855d004296143ae` | root cycle id, fitness, objective, hit |
| justlogic/d234 | em_match → label_match | same (FALSE, TRUE, Uncertain) | `7a2b78bb83ceff59` → `fefccf061f44edeb` | root cycle id, fitness, objective, hit |
| trec-coarse-8b | em_match | same | `4549d01e415e4455`, same | none |
| hotpotqa-distractor | em_match | same | `e14f9c9622f778b8`, same | none |

## Rows closed
None names this.

## Rows to file
None.

## Shared defs touched
`tasks.py::InnerTasks.resolve_cells`, `InnerTasks._laid`, `cell_optimizer`, `_lever`; `matchers.py::_BUILTIN` (one comment, not `reply_form`, rf2's); `family.yaml::panel`. Regenerate at the join: `behaviour_keys.json`, `estimator_corpus.json`, `served-values.generated.ts`, `function-verdicts.generated.json`.

## Holdout
No hunk in `tests/journeys`, `scripts/offline_run.py`, `scripts/gatehouse` or `scripts/gate.py`.

## Symptoms
- `assets/datasets/justlogic/family.yaml:90`: "An L4 inner cell ignores it — its drawn rows are its whole bank" is false: a seat's panel lays a bench of 100. Root: a comment older than the held-out area.
