# sc13: commits 41 to 47 of the second laying, each checked as it will stand

**The checker found no fault in any of the seven** (`faults.json` is empty): ruff, import, mypy, page types, hook and subject are green at each. `arc/sc13` = `17c919332`; its last tree is the pushed commit 47's, byte for byte.
**One real fault of the end state, which the checker cannot see: the gate's `surface-ledger` is red at commit 47**, so on `release/next` too (same tree).
Marks: ✔ I saw it in the code or by a run; ○ a helper reader found it, by `git show`/`git grep`, and I did not repeat it. Nothing was mended.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| **47** ✔ | **`gate.py --only surface-ledger` fails: `package_lines` 113,167, ceiling 113,164** (measured against `origin/main`) | the ceiling was written 3 lines short. As pushed, 43 to 46 are over theirs as well (112,933); the checker's `--rebaseline` cures those, but it skips the last commit | 47 carries 113167, its reason in the body; or three lines go |
| 20 → 44 ✔ | CHANGELOG "Evidence read with `graded_by` puts that subject first in each pair" is untrue from 20 to 43 | the code (`comparison.py::_pairwise`) comes in 44 | the line moves from 20 to 44 |
| 33 → 45 ✔ | `dspy-optimizer.md` "A compile that ends early says why" is untrue from 33 to 44 | `teleprompter.py` logs the reason only in 45 | that clause moves from 33 to 45 |
| 34 → 47 ✔ | a ledger row names `potter/upgraded` and `released_home`, which come in 47 | text laid too early | that half of the row moves from 34 to 47 |
| 40 → 41 ✔ | the R24 row says "a draft is one held object" (`HeldDraft`), which comes in 41 | text laid too early | the clause moves from 40 to 41 |
| 41 ✔ | CHANGELOG "its row names the fault" (an unreadable campaign or dataset): the rows print only "is unreadable" (sidebar: the fault on hover; dataset list: not at all). Still so at the end | wording | "its row is marked unreadable" |
| 43 ✔ | CHANGELOG "Limits, pause and Max speed … one set on the cycle it left is refused, naming the fork": `pause_refusal` names no fork. Still so at the end | wording | "a limit or Max speed set on the cycle it left is refused, naming the fork" |
| 41 ○ | R25's probe text in `code-debt-cleanup.md` names a nested-address walk this commit removes; the second hit is `LedgerIndex.ready`'s. Still so at the end | text not brought along | name `ready`'s line, in 41 |

## Passing states

By script: 5 added lines of 41 and 42 stand nowhere at the end (43 to 46: none), no hunk with ten or more. Four are lines that later grew. The fifth is a slip:
- **41 → 47** ✔ `offline-run.md`, row `rebased/`, ends in `; |`; 47 only corrects the `;` to `.`. The full stop goes into 41.

Looking the other way, at what these seven take out that an earlier commit laid and v0.9.2 never had:
- **34 → 47** ○ `offline_run.py::lost_launch`: a leg ended before its launch parks leaves the launch running, though 34's body says "a leg's process ends with it". 47 adds the watcher (`outlived`). That hunk goes into 34.
- **15 → 41** ○ `scope=campaign` takes a cycle's address in 15, and 41 refuses it. The refusal and its description go into 15.
- **11 → 44** ✔ formulas over `parent` come in 11; that an operator's arm has its parent's cells to read comes only in 44 (`_parent_blocks`, `tests_parent`). It fits 11, but 44's body claims it: your choice.
- **9 → 41** ○ a scoring part cleared on the form: 9 requires every part (`draft_build.py`), 41 lets one stand unset. It fits 9, but 41 can keep it.
- **9 → 45** ✔ the DSPy score is clamped to 0..1 in 9, and the page says so only in 45. The sentence goes into 9.
- **40 → 41** ○ 40 rewrites the lens's order in `mask-projection.md` and `divergence.py::_key`, and 41 takes both out: leave them out of 40. 40 also leaves R22 telling of `RunStanding.lift`, which it removes; 41 corrects it, so that hunk goes into 40.
- **43 → 47** ✔ 43 closes "A skip names no searchpoint", but lines 31 and 75 of the ledger still wait for it until 47. Those two edits go into 43.
- **6 → 43** ○ a second blank line in `application/CLAUDE.md`: drop it from 6.

## What belongs to another subject

- **41** ✔○ CHANGELOG "**Fields**" stands whole in 41, but most of its renames are 9's, others 2's, 4's, 7's, 14's, 15's, 16's and 40's. Lay each clause with its own commit; 41 keeps `held`, the two `effect_sd` and `vs_reference_name`.
- **44** ✔ CHANGELOG "A candidate stopped early no longer leads a round" is 28's (`is_leader_eligible`). Also in 44, and named nowhere: the order in which an origin's fault is said (`origin_said`) and the manifest's walk (`_walk`, `_reach`). Name them in the body.
- **42** ✔ `release_notice.py` (a door without a periodic step asks for the release itself) is in no line of the message.
- **47** ○ the legs `capo/worse-arm` and `gepa/worse-arm` are 28's subject, `potter/upgraded` is 2's, and the rule on `send_admitted` is 37's. If they stay, the body names them. About 290 lines of the debt ledger there are other commits' record.

## Messages to mend

- **41**, last line ○: true only of a delete with `--keep-results`. "A read of a campaign deleted with its results kept is refused by name, its figures still in the list."
- **44**, add: "An origin whose replies are all out of form says so first."
- **47**, add ○: "An operator's worse arm, a home v0.9.2 wrote and a cap past a coupon are legs too; every-adoption runs on potter alone." The last part is a cut in coverage that the body does not say.
- 42, 43, 45 and 46: every line is true at its commit; nothing tells of a state before or after.
- Small, in 47 ○: `ci.yml` and `offline-run.md` still say "a PR's" of a cache pushed branches now use too; `run_limits_moved` says "another process" ✔ but builds a second `Stores` in the same one.

## The list's last column

- **41**, true but vague: "forms send exactly what they show and name a field they refuse; one unreadable campaign hides no other; a scoring lens matches its fork"
- **42**, the coupon half is what the host notices, and only after a crash between two writes: "a shared link still opens after you sign in; an older campaign you resume and then delete no longer counts as a new one"
- **43**, wrong on skip (it does not follow a fork) and silent on the first thing noticed: "a judge that stops answering stops the run, stopping a comparison stops all its runs, and limits follow a run onto its fork"
- **44**: true, and what is noticed first. Keep.
- **45**, too mild, since in v0.9.2 every compile failed: "the DSPy optimizer works again: every compile failed in v0.9.2; one that ends early now says why"
- **46**: true. It could add that the wheel now holds the DB-LLM-Bench patches.
- **47**: "inside only" is true.

## Tests at commit 47

`--only pytest`: green (the rules and edges tiers, as that check runs them; run on both the pushed and the re-laid commit). `--only vitest`: green, 14 tests in 7 files. No red test. The journeys, the offline run and equals-main are outside this brief and were not run.

A weakness to be told apart: none beyond what the messages say themselves.
