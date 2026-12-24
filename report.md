# gw1: a taken cell says what its grade lacked

Base `572ef9c71` (`origin/main`: Fri Dec 18 12:00:05 2026 +0100). Tip `ff43a60e` on `arc/gw1`: three commits, rows 1, 2 and 4. **Row 3 is not built.**

| Row | Result | Commit | `promptpotter/` |
|---|---|---|---|
| 1. A pass outside a round is graded on today's replies | closed | `74b6b37a` | +64 / -74 |
| 2. A late reply can move a live race's decision | closed by row 1's fact; ledger only | `5f2269fe` | 0 |
| 3. A grader's second ask near a cap depends on timing | **stands** | none | 0 |
| 4. The terminal's pass lines name a role | closed | `ff43a60e` | +6 / -5 |

- **Rows 1 and 2, red then green.** On a copy of `graded-fitness-resumed`, one failed ask's reply is filed late. As taken, the row is ungraded; at base both the pass and the arm's filed lines re-read it as 0.0; at the tip both read as taken. A live race decides on rows as taken; a resume asks again and decides on its new line; `reread_cells` files what it read (these two by reading).
- **Row 3: why not.** Holding a row's asks at entry needs the request of an ask behind an unresolved condition. Only `scoring/formula/compiler.py` (`fc1`'s) can state it. No new hold line is needed: the compiler states each request with its condition ignored and awaited numbers at their widest text, then `replies.py::ask` takes one hold for the row. Nothing was built, so there is no figure for how much more is held.
- **Lines.** `promptpotter/` +70 / -79 (net -9, target about -20). Tests +12 / -12; `test_lines` 16,911 and `test_facts` 231, both unmoved. No fact added.
- **Gate.** `--changed` green for rows 1 and 4; not run for row 2, a ledger edit. Full gate `--py --web --against 572ef9c71`: 32 checks, 28 of them unchanged since green, one red: `equals-main`. No leg's decisions or requests moved. Its only moves are `readout.log` lines where "composite" is now the part's name, `objective` (row 4).
- **Digests.** `treatment:potter` 78f6539aba225928 to 291893a5772824ef, with its behaviour key: 59 of 59 potter traces are byte-identical, so it is source, hashed whole. The other optimizers and the estimator are unmoved. The landing key and served contract move with the line's shape: **run data filed before this needs a reset**.
- **Holdout hunks.** `tests/journeys/served_leg.py`: five unpackings take four items.
- **Outside my files.** Named by the brief: `bench/line.py` and `views/measurement_log.py` (its call also loses an argument). Not named: `domain/dashboard_fold.py` and `store/campaign_store.py`, one line each, reading the cell by name.
- **Departure.** Some of row 1's edits were made by a small script, not the Edit tool.

## Symptoms (not filed)
- `scripts/build_ts_types.py` has no named-tuple case: a pass's `cells` is now `unknown[]` in `types.generated.ts` (was `[string, string, boolean][]`). No webapp code reads it.
- `domain/verification.py::VerifyReading.said`: the level still says "fitness"; its lifts now name their parts. The CLI's `verify` prints the same text and holds no parts.
- By reading only: `bench/node_context.py` and `pipeline_resolve.py` re-grade origin rows through `evaluator.sheet` on today's replies.
