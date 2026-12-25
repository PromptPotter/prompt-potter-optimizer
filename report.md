# sc25: commits 29 to 35 of `regroup/2026-12-25-check5` (`acf01950b`)

**No commit of the range has a fault.** All seven were laid by `check_range.py`; the laid branch is `arc/sc25` (`28b87bb99`). `faults.json` is empty. The script ran as pushed, its newest part (legs and journeys) too; nothing in it was mended.

| # | commit | laid as | result |
|---|---|---|---|
| 29 | `86f6cdeb7` candidates race in step | `72e06c535` | ok, 115 s |
| 30 | `59728324a` the reply form is seen | `cda26f759` | ok, 100 s |
| 31 | `079374717` 1,200 characters a row | `68fda0766` | ok, 89 s |
| 32 | `7f104bb83` a fork's candidates kept | `a0662e4a5` | ok, 86 s |
| 33 | `c71167bd7` a draft is shown whole | `1ca511806` | ok, 90 s |
| 34 | `4aa03ef55` an inner start waits | `1de7b030c` | ok, legs and journeys too, 551 s |
| 35 | `6f8a31135` a recorded answer is found | `28b87bb99` | ok, legs and journeys too, 540 s |

## Tests at commit 35
`pytest`, `vitest`, `offline-run`, `journeys`: green. The last two ran inside the checker, at 34 and at 35, and were not run again.

## Changes of the plan (no fault, your choice)
| commit | what | cause | change |
|---|---|---|---|
| 34 | `scoring/turns.py::next_turn` calls `ask_ready()` after it seats a walk, with its comment | `ask_ready` comes with 13, and there a walk can already end on errors while a later walk's rows are back unasked, so 34 mends 13. Found by reading; the stall was not reproduced at 13 | the two lines go from 34 to 13; the leg `potter/graded-unanswered` stays in 34, whose `arm-unanswered` run it is built on |
| 29 | `docs/methods/candidate-elimination.md:13` says a posterior asks "after each one" (sample) | **stands in the end state too**: from 29 on the race looks at shared checkpoints (6, 12, 18 of 20 rows), as § The θ rule says | in 29: "every individual walks the same samples, and at each checkpoint they share a posterior asks" |

## New hunks against `check3`, read (30 and 32 are unchanged)
- 29: the page's method line, the checkpoints (6 shipped; 4 is laid by 15 datasets of `research/datasets/`, there since before 29), and the docstring of `origin_panel` are true at 29 and belong there.
- 31: "each question in its list of failing samples" is true (`TRANSCRIPT_QUERY_CAP` is 1200).
- 33: `coupling_refused` is last raised in 32 and gone in 33; the signature of `arm_refusals` is as the changelog gives it.
- 34: the two lines above; otherwise only text around the hunks moved.
- 35: only its message changed.

## Passing states
- `CHANGELOG.md` only, bullets that grow: 29 "After a rewind or a fork" is rewritten in 32; 30 "Potter sees the reply form" in 31; 33 "Refusal codes" and 34 "A failure that is not the prompt's" in later commits. Each is true at its commit.
- 3 writes "`overlay_refusals` takes the overlay's author as its fourth argument" and 33 replaces it by `arm_refusals`. Each is true at its commit.
- Nothing else new here is laid only to be taken out.

## Messages
None to mend. The two changed lines are true: 29 on CAPO and GEPA (`gepa` crowns nobody while one of the incumbent's Pareto samples is ungraded), 35 on renames (`scripts/offline_run.py::_NormalForm`; read, not tried).
