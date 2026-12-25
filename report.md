# sc3: commits 22 to 28, checked each as it will stand

Series `f0790afc8` over `60157bdea`. Laid again as `arc/sc3` (`478c3fe01`), faults and all. `faults.json` holds the checker's output.
**No commit of the range passes the checker, but four texts in the plan cure all of it.** The suite is green at 28.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 22 to 28 | mypy: `lineage_queries.py:44` calls `campaign_cycles()` without its `campaign_id` | **Older than the range.** 15 (`d258e6a`) drops the parameter's default; the caller follows only in 42 (`6cf5570`). **It also breaks at run time from 15 to 41**: called directly at 28, `_Reads.cycles` raises `TypeError`, so `iter_family_cycles` fails for both its callers (`cycle_reads.py::open_family_ray`, `read_params.py`'s `folds`). No test sees it | The `campaign_cycles` hunk of `campaign_store.py` (signature, docstring, `hops` line) goes from 15 to 42, beside the caller's change. `cycle_hops`, which the old body needs, stands throughout |
| 22 to 28 | mypy: `dataset_access.py:28` takes `file_sig` from `read_model`, which no longer exports it | 22 moves `file_sig` to `io.py` and leaves this import. 37 (`8758f07`) drops the use. 23 to 28 only follow | In 22, `dataset_access.py` takes `file_sig` from `store.io`. No later text has it, so this is one new line in 22, which 37 then removes |
| 22 | ruff moved: `head_to_head_price.py`, two `from typing` lines | **Older than the range**: 20 (`343a8d5`) lays the second line; 23 has one again | In 20, `from typing import Literal, NamedTuple` |
| 23 | ruff moved: `launching.py`, `render/answers.py` (two wrapped imports, one split f-string) | 23 lays them wrapped though they fit one line | In 23, ruff's form, as `arc/sc3` has it |
| 24 to 28 | ruff moved: the same two files | Only follows from 23. In the series `launching.py` stays unformatted to 38 and `answers.py` to 40 | None beyond 23's |
| 23 | page types, and the hook's `tsc`: `served-values.generated.ts` | **No fault of the code.** 23 turns `criterion_reads` from a map into a text. The checker tries only the 12 nearest sheets, and none of them fits | `served-values.generated.ts` of `arc/sc3`'s commit 24 (`62e26e2a4`) goes to 23. Tried there: `tsc` has no error |

Tried: the first two cures laid on 28 in a scratch tree give `mypy`: "no issues found in 586 source files". They were not run on 15 to 27.
Import of the app, the generators, the subject's check and the rest of the hook: no fault in any commit.

## Passing states

No hunk of the range has ten or more added lines missing from commit 47. Lines missing per commit, 22 to 28: 8, 62, 0, 2, 53, 8, 0.
Nearly all are lines a later commit extended or reworded, as a feature grows. The smaller ones laid here only to be replaced:

- **26, `docs/concepts/l4.md`**: the four lines "A panel that judges an optimizer prompt spans benchmark families" are taken out by 40 (`6898174`). Leave them out of 26.
- **26, `inner/spawn.py::_refuse_arm`**: replaced by 33 (`bca0f47`). A small function; can stay.
- **26, `spend_book.py::unpriced_as` and `held_before` in `bench/line.py`**: replaced by 38 (`ef1e1e4`). Can stay, or go to 38 with the money text named below.
- **22, `scripts/gatehouse/graph.py`**: "Neither cap is raised since: r30m (12-23) … its Windows CI reading is owed" is replaced by 47. Leave it out of 22.
- **28, `matchers.py`**: rewords the comment over `_CLOSED_FORM` that 27 lays one commit before. It follows from what 28 does; fine.
- **26 and 27, `domain/arms.py`**: cites `potter/election.py::covered`, a name in no commit of the series. The dead citation is older than the range; gone at 47.

## Belongs to another commit's subject

- **26** carries money work its subject does not name: `SendWaiting.hold_id`, the new `SendAdmitted`, unpriced calls counted at their bound (`spend_rollup.py`, `spend_book.py`). It fits 38, "waits for the calls already out". I did not try the move; 26 and 38 share `spend_book.py`.
- **26, `CHANGELOG.md`** "Events: `scoring_locked` is gone, `evaluator_bound` … new": 9 (`c554ed5`) does that in the code. Only `send_admitted` is 26's.
- **23, `CHANGELOG.md`, refusal codes**: not true at 23 are `coupling_refused` renamed (goes in 33), `key_rejected` (comes in 34), `framing_over_budget` (36), `host_unlisted` (38), and `provider_unknown` / `provider_not_configured` gone (43). Each belongs to that commit.
- **23, `CHANGELOG.md`, step 6** (`money_book.jsonl`): the `"group"` lines end in 20 and `unpriced_parts` turns required in 18, so the step belongs to 20.
- **23, `docs/specs/roadmap.md`**: "Shortcut buttons for prompt ablation and A/B tests" (#128) has nothing to do with comparisons. Any docs commit.
- **27, `docs/specs/code-debt-cleanup.md`, row R06**: says `Stores` 534; the tree at 27 has 547 (534 is commit 47's). `type_cycles` 0 is also untrue there: the ledger script counts 5 at 27. Goes to 47.
- **28, `CHANGELOG.md`** "Fixed labels are read one way: `label_match` and `em_match` take the one label": 27 does that. The first sentence goes to 27, the one on example answers stays.

## Messages to mend

Subjects of 22, 23, 24, 25, 27 and 28 say what the diff does. I read the bodies against the diff, not every claim by a run.

- **22**, second line is about earned blocks, not files; suggested: "A start reads the rounds' earned prompt blocks off a kept fold, so many old campaigns no longer slow it."
- **26**, if the money text stays, add: "A send that waited names the hold it takes, and a call nothing priced counts at its bound."
- 23, 24, 25, 27, 28: nothing to mend.

## Tests at commit 28 (on `arc/sc3`)

`gate.py --only pytest,vitest`: both green (pytest 43 s, vitest 3 s). No red test, so none stands too early or too late.
No real fault of the end state found in this range.
