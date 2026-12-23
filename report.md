# r16h: a cell's parts are read once

Base `2a7ecf5d0`. Tip `arc/r16h` = `d2937d973`. **Complete. Without the re-cut holdout
patch three legs fail:** `capped-unmeasured`, `web-priced` and `arms-unread` bill an undeclared search, which link 3 refuses.

**The lead rules on three things first:**
1. **Link 2 steps outside its file list** by one hunk: `spend.py::StepUsage.reported_no_count` and
   `fitness_fold.py::_step_cost`. As briefed, `capped-unmeasured` and `arms-unread` crashed (`paired.py::_owed`:
   `composite` misses a cell): a zero-token step with an impossible cost read as no count, so `tokens` went absent.
   Now its count is read and its cost stays unknown.
2. **A NaN or infinite search cost is not filed on the row**, against § Decided (b). `wire_record.py::real` refuses one
   on read, and a step without it crashes the run as above. Its bill is booked unread,
   as at BASE; its replay leaves the search out.
3. **The holdout patch is re-cut beyond a re-point** (`r16h-holdout-recut.patch`, +16/−2 more in `offline_run.py`). As
   briefed it declared no search: a served node the dataset's definition does not name leaves the chain. The searching
   legs now run on their own install tier, which names it.

| link | commit | package +/− | tests +/− | `package_lines` |
|---|---|---|---|---|
| 1 | `ceca081ee` | 19/22 | 0 | 114676 → 114673 |
| 2 | `34468c028` | 46/22 | 0 | → 114697 |
| 3 | `f0158ec1e` | 110/59 | 2/2 | → 114748 |
| 4 | `d2937d973` | 124/56 | 90/4 (86 the step home) | → 114816 |

`test_lines` 17540 and `test_facts` 239 never move.

**Proof**
- Tip as pushed, `--changed`: red on `doc-claims` alone (your cite, and one red at BASE). Web checks passed once
  `node_modules` was installed.
- Tip plus the re-cut patch, full gate `--against 2a7ecf5d0`: 33 checks, 3 red: `doc-claims`; `journeys` on the test
  red at BASE; `equals-main`:
  - **Decisions:** `potter/capped-unmeasured` and `potter/web-priced`, from the patch alone; links 3 and 4 move none.
  - **Derived only:** `arms-unread`, `gated`, `crossed`, `crossed-resumed`, `dropped-replayed`.

**Keys:** L `b4a64a69a794c846` → `e5a2f3e1d49e22cc` at link 4 alone. `types.generated.ts` moves one line at link 3
(`unread_sends`, `on_error: true`), unforeseen by the brief; the served contract stands. `--digests` equal BASE's.

**Data:** the step drops proposer replies with an unread send or no stated cost, and keeps every grader's. On its home:
2 kept, 2 dropped. No leg banks a grader's reply with an unknown: proven by hand.

**Kept against the brief:** `request_bound`, which B2's `scoring/replies.py::_held` calls.

---

## Checklist
- Link 1, 2, 3, 4: TAKEN. Probes, `--changed`, legs, journeys, step homes: TAKEN.
- NOT RUN: WSL, xdist and any paid call (barred); the null-cost guard and `land-data --dry-run` (the lander's).

## Probes, before → after
- **2.1** a step said `-1`: `unreported_attempts` 0 → 1, `step_closed_unread` False → True. **2.2** Harbor's three
  places: 0 → 1 each, a request never sent 0. **2.3** a halt after a failed attempt: the last attempt's spend → both.
- **3.1** a dropped POST, then: a charged 500, `unread_sends` None → 1; a truncated 422, None → 1 and its replay bound
  None → $0.0191; a 400, None → 1.
- **3.2** a declared search at $0.01: replay meters nothing → `0.01`; the cell's `cost` 0.001 → 0.011.
- **3.3** `-0.5`: no step → one with `unreported_attempts` 1, its replay unread at the web bound ($0.02). NaN: ruling 2.
- **3.4** undeclared, `0.01`: a scored row → `BACKEND_ANSWER_REFUSED`, the book holding `backend_cell reported 0.01`.
  `{}` and `0.0`: no stop. **3.5** absent cost: unmoved.
- **4.2** two sends: one line at `0.002` and one unread at $0.016; the first send's bill null and no rate: one unread
  line at $0.020; a null bound under a dollar cap: refused `NO_RATE`.

## Census
1. Holders: `git grep` hits by file, all under the link that reads them. Untouched as briefed, and B2's
   `scoring/replies.py` (2).
2. `BackendAnswerError` raisers: `harbor.py` (its declaration; one inside `trial.run()`, which Harbor records) and
   `backend.py::fetch_pipeline`. None reaches `measure_sample`.
3. Over BASE's legs: impossible said costs on `capped-unmeasured` (40) and `arms-unread` (42) alone; raised rows on
   `gated` 34, `crossed` and `crossed-resumed` 3 each, `bench-refused` 2, `replicated-unread` and `l4-forked-in-walk` 1
   each; `gated`'s 34 each closed 5 sends unread and now say so; one unread optimizer reply replayed, on `capo/dropped-replayed`; `healed` banks two,
   replayed by none. On the searching legs `composite` reads `tokens`; no role reads `cost`.
4. Reuse caches on step homes: `179664342033453f` (20 files), `c057f951200d6232` (2), `ceb9298d6c14fd05` (2).
5. BASE: L `b4a64a69a794c846`, `package_lines` 114676, `test_lines` 17540, `test_facts` 239.

## At base, not mine
- `land/b2` moved to `c3f35f463` (a descendant) while I ran; I stayed on the stub's base. It fixes the first two below.
- `behaviour_keys.json` is stale as committed, so `offline-run` reads red by rewriting it. Regenerated at BASE it equals
  link 2's. `--digests` reads that file: compare only over the same copy.
- `doc-claims` also reads `domain/archive_row.py::Grading` red.
- The brief's `df33c3038` is not an ancestor; its rebased twin `c06dc15fa` is.
- Links 1 and 2 were proven together, at link 2.

## Shared defs touched
`sample_measurement.py`: `_at_our_rate`, `cell_billing`, `_send_cell`, `_failed_row`, `_error_result`, `measure_sample`,
`emit_replayed_step_tokens`. `spend.py`: `replay_bound`, `StepUsage.reported_no_count`. `fitness_fold.py::_step_cost`.
`steps.py`: one step at the tail.

## Rows closed
- "A cell's replay bound is read beside its row def"
- "A send that closed unread has two more spellings"
- "A failed Harbor episode bills its last attempt alone"
- "A cell row a raise filed carries no count of its unread sends"
- "A web search bills and replays no part" (a NaN cost aside: first row to file)
- "An unread reply's replay drops a priced rung's price and bounds an unread rung below its own"

## Rows to file (R16)
- **A search whose cost is not finite leaves its row without its part.** `sample_measurement.py::cell_billing` books it
  unread as said and files no step, since `wire_record.py::real` refuses a NaN on read, so the row's `cost` and its
  replay leave the search out. The root is a step that can say its bill was unreadable apart from its count.
- **A cell with no `composite` crashes its run.** `scoring/paired.py::_owed` raises where a cell holds the headline and
  not another measurand. Any cell whose tokens are unknown does so under a formula reading `tokens`, at BASE too.
- **A said cost below zero is read as the cell's `cost`.** `spend.py::bill_or_rate_usd` returns `-0.5` where a step with
  tokens said it, though `call_price` reads that bill unread.

## Symptoms
- `harbor.py::_AgentModel.call`: a `FailedSendError` or `SendRefusedError` carries no count of its ladder's earlier
  unread sends, and a `CancelledError` counts none.
- Harbor: an installed agent's unknown usage files no unread count. dspy's own unread sends are not counted in its steps.
- `domain/spend.py::replay_bound` has one reader after link 4 (`PipelineData.replay_bound`) and could fold into it; kept
  apart because the ledger re-test counts both.

## CHANGELOG (`### Fixed`)
- A Harbor task that fails on a retry now reports what every attempt cost, not only the last.
- A provider reply that states a negative or impossible cost now counts as unreported, like any send whose bill
  never came back.
- A cell that fails after a dropped request now records how many of its sends went unbilled.
- Replaying a cell that searched the web now counts the search's cost against a dollar cap. A search that
  reports an impossible cost counts as unreported. A backend that bills a web search on a pipeline that declares
  none now stops the run, naming the breach; the cost is still booked.
- Replaying a cached answer now counts each attempt at its own price or its own limit, instead of treating the
  whole answer as unpriced when one attempt was. Cached optimizer answers that had an unpriced attempt, or
  that stated no cost, are cleared once and asked again when next needed; cached judge answers are all kept.

## Ledger lines for the lander
- Strike the six rows above. R16's header and the sequence table's R16 row: 16 → 10 rows, from BASE's count, plus any of
  the three above you file. Name `r16h, <date>: a cell's parts are read once` among its landings, and move "next: r16h" on.
- Re-point any R16 cite of `telemetry.py::replay_bound` to `domain/spend.py::replay_bound`.
