# sc15: commits 10 to 15 of the third laying

Checked `origin/regroup/2026-12-25-check3` (`9259b9007`), 10 to 15, relaid as `arc/sc15` (`f4d94ef24`).
**One fault, on all six commits, and its cause is commit 9.** Import, mypy, page types, hook and subjects are green on each.
The checker ran as given, unmended. Nothing in the series was changed by hand.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 10, 11, 12, 13, 14, 15 | ruff takes out one line of `promptpotter/application/jobs/registry.py`: the unused `from itertools import count` (F401) | Commit 9 takes out the only `count()` loop and leaves its import; commit 20 takes the import out. In check2 the loop and the import went together, in its 19 | Move the line `-from itertools import count` from commit 20 to commit 9 |

By reading, the same line stands unused in 9 and in 16 to 19 too. The one move cures all eleven. Nothing else follows from it.

## Tests, at commit 15 as relaid

`gate.py --only pytest --only vitest`, one call: both green (vitest: 7 files, 14 tests). No red test to explain.

## Passing states

| Commits | Where | What | Change of the plan |
|---|---|---|---|
| 10 to 20 | `docs/specs/code-debt-cleanup.md`, row "A round file's fitness terms carry no served word" | It says `RoundFileView.tsx` prints `fitness_terms`; commit 10 renames that to `criterion_reads`. Commit 21 deletes the row | In 10, write `criterion_reads` in the row |

Otherwise nothing. I compared the added and removed lines of each commit in check2 and check3, generated files left out:

- 10: one reader of a level (`role_level`), `object_share`, the `gsm8k_match` currency sign, the sliders' `onDials`. They belong there, and the names exist there.
- 13: the `every-judge` and `graded-fitness-resumed` legs come with their rows in `offline-run.md`, and both name `SHIPPED_GRADERS`.
- 11, 12, 14, 15: only wording, one local rename, and ledger rows.
- New lines that a later commit replaces (`CHANGELOG.md`; `role_level`'s callers at 42; `object_share` at 27) are true at their own commit, and the later commit changes what they describe. None is a fix of a fix.

## Messages

No line found false at its commit. One is loose: 11's "every read answers in one envelope" is an inner type (`read_params.py::ReadEnvelope`), and streams and files do not pass through it. If mended: "refactor(api): one envelope decides what is unchanged, and a refusal's code names its kind".

## The list's last column

| # | True? | Wording |
|---|---|---|
| 10 | **Too wide**: only where length or cost counts did a wrong answer keep a fifth (`MISS_COST_SHARE` in v0.9.2). A reply with one of three fields right still scores a third | grading is one `evaluator:` map page sliders can write; a dataset saying `scoring:` is edited once; where length or cost counts, wrong answers score 0 |
| 11 | **First half false**: the JSON on the wire does not change. The generated `openapi.generated.json` is the same, byte for byte, at 10 and 11, and v0.9.2's refusals already carry a code. The rest is true | over MCP a host lists tools only, no resources; an export names the optimizer that ran; a run that adopted nothing counts as its origin |
| 12 | True. It concerns only people with their own optimizer manifest or settings | none |
| 13 | True | none |
| 14 | **Loose**: in v0.9.2 an outer run could already vary a prompt's layout. New are the election and race settings (`epsilon`, `stops_on`, `next_parent`) | a self-optimization run can also vary how candidates are elected and when a race stops, not only prompts and their layout |
| 15 | True | none |

On 10: "score 0" holds for the usual `fitness * …`; a formula that subtracts a cost gives what it says. `CHANGELOG.md` has this right.
On 14: the line in `CHANGELOG.md` ("not only its prompts") is loose in the same way.

## Not done

The offline run and equals-main are not part of this check, and I did not run them.
