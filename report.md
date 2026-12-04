# x26-land report

Base `29905fe3a`; origin/main dated Thu Dec 3 16:18:56 2026 +0100. Tip `d8251273b` on `arc/x26-land` (`wip/x26-land` has the same tree, before the potter subject fix and worker fold).

**Commits** (promptpotter +/−): potter `0800bff54` +220/−312 · limits2 `faa3efb22` +359/−342 · money3 `b4d0c2f2a` +110/−96 · lease `9c16f4b1a` +2/−3 · worker `d04abd608` +274/−352 · fork `24514683d` +152/−133 · append `a7ce5d621` +78/−29 · envdoor `7081ed507` +76/−66 · ledger/paper/baseline `d8251273b`. Net +1241/−1303.

**Conflicts:**
- Generated files were regenerated, never merged.
- `admission.py`: kept limits2's ask-time hold; LAND files `granted=held`.
- `test_spend` `Job(...)`: takes worker's `command`.
- `holders.py`: append's producer check, and a docstring stating both rules. The lease test now kills the producer before the torn line.
- `stages.py`: `sweep(stores.root)` beside `command=`.

**Final keys:** capo 418a24e7, capo-pobb 42530365, gepa d9b4c881, levi 87d3ad08, potter ee34fee7, estimator 90f78f00. Contract `0fdf7281` (potter, fork and append moved it). Landing key `a7051508` (potter, limits2, money3 and worker moved it).

**Wipe:**
- `charge_book.jsonl` becomes `money_book.jsonl`.
- `cycle_ledger.jsonl` becomes `cycle_events.jsonl`.
- `token_usage`/`replay_metered` shapes.
- `jobs/box.jsonl` line shapes.
- `fork_cut` decisions.
- All campaigns and drafts. Grants, users and keys stay.

**Baseline:** package_lines 100095, model_copy_updates 134, ladder_edges 9. No raise.

**Gate:** `--changed` green per chain (worker red once on mypy/pytest, then fixed). Full gate: 31/31 green. The launch.spec flake did not appear.

**Not done:**
- Fork's stop-stamp row was not filed anew: it stands as "A failed claim stamp is swallowed into a note".
- The x26-lease and ForkCut rows were never in the ledger, so there was nothing to close.
