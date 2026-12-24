# rm1: a cap holds what it says, and stops nothing it can count

Base `f8de4a29a` · tip `9faa4e128` (`arc/rm1`) · origin/main at Fri Dec 18 12:00:05 2026 +0100

**Findings**
1. Fixed, `2ea82f604` (+65/-31). A seat's step now carries what the book counts its unread sends at, and the set-aside reads it; the row still says its cost is unread. Errored seats state their bill too.
   - base: `graded -> set aside None`, `errored -> set aside None`; `$10 cap, next send refused NO_RATE` · tip: both `set aside 1.75`; `next send admitted`
2. Fixed, `0ae6eadaa` (+21/-13). `reshare` divides what the ceiling leaves once, in proportion to what each live claim still holds.
   - base, $20 over two cycles: `$30 -> 20/20 (sum 40)`, back to $20 `0/0` · tip: `$30 -> 15/15`, `$20 -> 10/10`, `$12 -> 6/6`, `$20 -> 10/10`; uneven 15/5 with $1 and $2 spent returns to 15/5
   - Corner: a ceiling set below what is already spent loses the proportions ($2, then $20, gives 9.5/10.5); the sum still holds.
3. Fixed, `98a1f8e49` (+46/-22). `start_cost` adds origin replicates, verifies and each adoption's grade. With a model grader, or with no bound on rounds, it says why there is no number.
   - Scratch plan: $5 comparison, 4 rounds, 1 cent a cell. The script stubs the cell bound and the plan.
   - base: plain, 2 replicates, every adoption, model grader and unbounded rounds all `at most $7.00`; origin-only with a grader `$1.20`
   - tip: `$7.80`, `$8.20`, `$10.80`; the three others `Unpriced: ...` with the reason
   - A comparison with a dollar cap and no `rounds` now reads unpriced: a verify may follow any round.

**Sweep**
- Fixed, `a78f02394` (+17/-9): a past dashboard frame (`SpendRollup.count`) read a bounded bill as unknown. base `None ... no bound on file` · tip `$0.250 ... counted at its hold`.
- Read and clean: fork and mint shares, `paid_pass`, the coupon reserve. `search_incurred_usd` stays unknown on purpose: it divides.

**Other commits**: `2655892ea`, `7ccc3ebed` remake generated files already stale at the base; `9faa4e128` CHANGELOG (v0.9.2 had finding 2).

**Defs touched in files I do not own**: `scoring/sample_measurement.py` (rg1): `recorded_steps`, `recorded_amount`, `_error_result`, `_failed_row`, `measure_sample`. `inner/spawn.py`: the errored seat's bill. Also `domain/spend.py::StepUsage`, `money_fold.py::BookedPrice`, `spend_rollup.py`, the `shared/errors.py` docstring.

**Proof**: full gate at the tip, 32 checks, 2 red:
- `surface-ledger`: package_lines 111262; base 111188, BASELINE 111049. This chain adds 74 and found no paying deletion, so the chain is NOT lean.
- `equals-main`: every decision UNMOVED. One derived move, `potter/l4-forked-in-walk`: an errored seat's row now shows its token counts (finding 1). Intended.

`--changed` ran at `2ea82f604` and `98a1f8e49`: red on `surface-ledger` and on `served-values`, stale since the base and remade in `7ccc3ebed`. `0ae6eadaa`, `a78f02394` and the last two had no gate of their own; later runs cover them.
test_lines 16926 -> 16926, test_facts 230 -> 230, no fact added. `test_arms.py`: one call gained an argument. No holdout file touched.
Digests: treatment capo, capo-pobb, gepa and potter differ from the raw base, whose `behaviour_keys.json` was stale; equal once it is remade there. `landing_key.json` moved (archive cells carry the new bound).

**Rows to file**
- One row for the lander, told apart.
- `head_to_head_price.py::_root_price`, the roots' expected price, leaves out grader calls, origin replicates and verifies.
- `admission.py::change_budget` moves only its own job's coupon reserve while siblings' shares move, so a raised sibling can stop at its old reserve. Read, not run.
- `runner/entry.py:122` reads `CycleResult.spend` off the ended cycle alone, so a rebased seat's row may leave out what its line spent before. Unverified.

**Scenarios wanted**: a ceiling moved with two live cycles; an L4 seat with an unread send under a dollar cap; a comparison billed against its "at most".
