# sc5: commits 38 to 41 of the planned series

Range `ef1e1e4e5` to `bc7c76341`, laid again on `arc/sc5` (tip `e236c030e`) with the generated files written anew. The checker
found two causes, both older than the range. Import, page types, commit hook and subjects are clean in all four commits.

## Faults

| Commit | What | Cause | Change of the plan |
|---|---|---|---|
| 38, 39, 40, 41 | mypy, `lineage_queries.py:44`: `campaign_cycles()` lacks `campaign_id` | Follows from 15 (`d258e6a82`): it made the argument required and left the one caller that passes none. 42 (`6cf557025`) mends the caller. | Move the `campaign_store.py::campaign_cycles` hunk (signature, docstring, `hops =`) from 15 to 42. |
| 38 | the formatter moves `launching.py`, `answers.py` | Follows from 23 (`2a7be153a`), where both files are first unformatted. | Lay both as `ruff` writes them in 23 and carry that through 38. |
| 39, 40 | the formatter moves `answers.py` | The same text. 39 rewrites `launching.py`'s, 41 `answers.py`'s. | None of their own. |

**The mypy fault is a crash too, from 15 to 41:** a probe calling `_Reads().cycles` at 41 raises `TypeError`. Every caller of
`iter_family_cycles` meets it (`cycle_reads.py::open_family_ray`, one read in `read_params.py`). No test sees it. The end state is right.

## Things that stand in the wrong commit

| In | What | Belongs to |
|---|---|---|
| 41 | **A change of grading under a terminal subject:** `matchers.py::backend_rank` counts a miss where a candidate source ran and left none, and its id becomes `backend_rank/2` (`compiler.py`), with `PipelineData.ran` in `domain/scoring.py`. No message and no `CHANGELOG.md` line names it, at the end either. | A scoring commit: 9 (`c554ed5a4`) or 27 (`e05710629`), with a `CHANGELOG.md` line. Not tried there. |
| 41 | `rates.json`: `gpt-4o-mini` gets `max_output_tokens` | 38, which sizes a call by its longest reply |
| 41 | `potter-release/SKILL.md` names `scripts/offline_run.py::RELEASED`, which 47 brings | 47 |
| 41 | `roadmap.md` cites `test_served_leg.py::test_a_limit_moved_mid_run_binds_the_running_book_and_the_loop`, which 47 brings; the test it cited before still stands at 41 | 47 |
| 41 | the ledger says `p_unread_fields` 1 (`CouponGrant.granted_at`); the script measures 0 at 41, and the baseline is 1 from 43 on | 43 |
| 41 | `useIngestFlow.ts`: a comment moves from `commands.ts::acked` to `read-cache.ts::reached` | 21 (`31f508707`), which took `acked` out |
| 38 | the ledger row "A relaunch reserves too little" points at `admission.py::_reserves`, which 44 brings | 44, or drop that clause until then |
| 38 | `optimizers/descriptors.py` renamed `round_values.py`, with seven importers: no word on it, nothing to do with spend | a refactor commit of the optimizers |
| 38 | `CHANGELOG.md`, "More is refused": "a run with no task stated" | 36 (`refuse_untasked`) |
| 40 | `CHANGELOG.md`, "Self-optimization": an optimizer's settings; up to 400 held-out rows; eight more research datasets | 13; 39; 25. 40 keeps the three sizes and the 39 tasks. |
| 39 | `CHANGELOG.md`: "`new … --preview` prices a start without starting it" (the flag stands before 39) | 20 (`343a8d5e5`), which brings the flag; 39 keeps the half on self-optimization |
| 40 | `roadmap.md`: "One ruler per seat"; `evidence --subject <campaign>` | 26 by its subject; 15 |

Of the other refusals in 38's "More is refused" line, the prompt too long and the misspelled host are 38's own. I did not trace
the formula, the empty section and the `origin.yaml` prompt.

## Passing states

Added lines over 25 characters that stand nowhere at 47: 38 has 29 in 13 hunks, 39 none, 40 none, 41 18 in 13 hunks.
**No hunk has ten or more.** The smaller ones:
- **38, grown later (fine):** `replies.py`, `walk.py`, `campaign_store.py`, `wallet_store.py`, a line of `persistence-and-state.md`; 44 builds on them.
- **38, reworked by 44:** `money_admit.py::reshare` and `_divided`, 15 lines in three hunks. 44 rewrites the sharing for forks and
  counts in `Fraction`. If the exact arithmetic is only a correction, lay it in 38; the fork part stays in 44.
- **41, replaced by 42:** `mask/divergence.py::_key`, `mask/load.py` and the lens sentence in `mask-projection.md`. 41 ranks by composite,
  then fitness; 42 ranks by the part the election read. Laying 42's lens in 41 avoids it; else fine as growth.
- **41, corrected by 46:** the round table in `docs/manual/04-reading-the-output.md` (three lines: objective `0.74`, then `74%`, and other
  numbers). Lay 46's table in 41.
- `preflight.py` (38, then 39), `sample_measurement.py` (38, then 41), `fitness_fold.py`, `measurement_log.py`, `measuring.py`, `bench.py` (41, then 42): one or two lines each, or a signature that grew. Fine.
- No test line of the range is changed or removed later.

## Messages

All four subjects say what the diff mainly does, and I found no false line in the bodies. One to mend, 41, whose body leaves out two
refusals its diff adds. Third line: "`held-out` fails where its pass scored nothing, and `--rewind` refuses a `--steer` it would never run."
If `backend_rank/2` stays in 41, add: "A backend that searched and ranked nothing counts as a miss."

## Tests at commit 41

`gate.py --only pytest`: green. `gate.py --only vitest`: green (13 tests in 6 files). Nothing red, so no test stands too early.

Checked by reading: messages and changelog in full, doc and ledger hunks with very long lines cut short; the code of 38 and 41 in parts, not line by line.
Nothing to tell apart about v0.9.2. `faults.json` holds the checker's words whole. No paid call, no pull request.
