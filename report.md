# rs1: one Resolution reads a run (R23, last three rows)

Base `81e7d346c` (`arc/ln17`); `origin/main` stood at 2026-12-18. Tip `arc/rs1` = `bb0e7ea02`. All three links are done; gate and equals-main are green on the tip. `wip/rs1` holds link 3 as two wip commits; `arc/rs1` has it folded into one.

| link | commit | promptpotter | tests |
|---|---|---|---|
| 1 resume binds the drawn two-valued reading | `cd18a4e` | +8/-6 | 0 |
| 2 saturation verify on the run's session | `76e6112` | +109/-110 | 0 |
| 3 framing filed at the mint | `bb0e7ea` | +151/-170 | +2/-2 |

**LEAN.** Package 110908 → 110890 lines; `test_lines` 16912, `test_facts` 231, both unmoved; `ladder_edges` 8 → 7, `piece_edges` 366 → 364 (ceilings left as they stand). No fact added.

**Re-tests, base → tip** (scratch probes on `tests/world.py`, not committed)
1. The connector's reading changed between draw and resume: resumed on the new one → on the drawn one. The row's literal grep still prints one line: `wiring.py` now passes the session's field, not the connector's.
2. The `controlled` leg ran 5 lines in `open_diagnostic`'s body → none.
3. Two launches, two task texts (decomposition stubbed), resume of the first: `config_drift` → runs. On the tip a fork, a copy and a patched root of the first keep its framing, and the dataset's file stays empty.

**Gate.** `gate.py --py --web --against 81e7d346c`: 32 checks green (13 reused as unchanged since green). An earlier full run on the same code was red only because `behaviour_keys.json` needed regenerating. equals-main: every leg UNMOVED.

**Digests.** Only `treatment:potter` moved, `f1cc8406013a5e22` → `4ef3ac54730324e9`. Its source is `domain/search_point.py` (`TaskDecomposition` became a `FrozenModel`), confirmed by swapping that file alone; no decision moved. The landing key moved with the ledger record.

**Wipe.** `MintLaid.framing` is required, so run data filed before this needs `land-data --reset`.

**Decided in-run**
- A root started from a campaign takes that campaign's framing, not the dataset's; without this it would have lost a door's text.
- A task text is decomposed per launch and never filed to the dataset. Several roots on one text should replay one reply from the optimizer cache: read in the code, not measured.
- The verify verb opens its session before it refuses an unknown candidate.
- `scripts/complexity_ledger.py::_READ_UNSEEN` gained `TaskDecomposition.data_characteristics`, beside its check-in twin. Please look at it: it is an exemption in a check.

**Shared files.** None of er1's or wm1's trees, `head_to_head.py` or `domain/bench.py`. Holdout untouched; `tests/edges/factories.py` only re-points two calls.

## Rows closed
- **A resume binds today's two-valued reading beside the draw's**
- **The loop's saturation verify opens its own cycle a second time**
- **A door's task text re-frames the whole dataset**

R23 keeps one row, waiting on the backend's repo.

## Rows to file
None.

## Symptoms
- `promptpotter/domain/search_point.py:99`: an over-budget framing raises a bare `ValueError`, not an operator refusal with a code. Suspected root: the budget check predates `OperatorInputError`. It was so at base.
