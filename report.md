# r16c report (run 3): three links landed on `arc/r16c` (`4c9c79bc3`)

(1) run: red at base were the three designed reds. Link 1 turned `an_unread_replay_meters_at_its_bound`, link 2 `a_replay_of_a_dropped_send_reads_unread`, link 3 `a_replay_of_a_dropped_cell_reads_unread`. All journeys are green at the tip. · (2) run: census below and under Appendices · (3) run: the `no_rate` throwaway was refused `NO_RATE`, its key unclaimed, with 0 ledger lines. Step home 2a9d18bc `did`: 13 unread lines dropped, campaign `justlogic.d234__ea628f` wiped whole, 1 pointer removed. · (4) run: 1 `optimizer_reuse` and 1 `judge_reuse` entry cleared · (5) run: dropped row `unread_sends: 1`, 138 siblings `0`. Throwaway: refused `NO_RATE` under a USD Compare cap, and `unread` with `bound` None under no cap. Home 6576113c: 2 outer rows `0`, 1 floor dropped, 1 row left unknown. · (6) run: L `2a9d18bc → ceb9298d → 6576113c → 0bcb5c1e`. `build_ts_types` reported "unchanged" at every link, so P is unmoved. · (7) run: equals-main is **red**; see Gate below. · (8) none stopped.

BASE `eae7abe46`; `origin/main` dated Sat Dec 12 01:54:04 2026 +0100.

| link | arc commit | `promptpotter/` | tests (homes incl.) | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 1 | `1b7f9754e` | +491/−197 | +647/−5 | 17874→17882 | 241→241 |
| 2 | `88937101d` | +121/−43 | +104/−1 | 17882→17882 | 241 |
| 3 | `4c9c79bc3` | +128/−28 | +9/−4 | 17882→17884 | 241 |

**LEAN:** the chain grows the package. The growth is the fix's substance: the step's wipe, per-node figures, `Booked`, `UnreadSends` and three steps. It is named in each BASELINE raise: package_lines 109319→109790, test_lines 17874→17884. No fact was added.

**Gate:** `gate.py --changed` was green at each link and `--only offline-run` was green. `gate.py --against eae7abe46` returned **equals-main FAIL**:
- Every leg's decisions and requests are **UNMOVED** except `potter/arms-unread/arm-capo` and `arm-potter`. Those are link 1's designed D5 move: the second arm stops at its first unread replay.
- What fails is derived: each round file's `sheets.cells…pipeline_data.unread_sends` key is new (404 entries `0`, 2 entries `1`).
- `--digests` is unmoved on both sides: estimator `e0fa6046…`, capo `7ea7909a…`, capo-pobb `ce74c16b…`, gepa `045470ed…`, levi `b24bd7c8…`, potter `df8ccae6…`.

**Decided in-run:**
- Run 3's first edit closed R18's row.
- A ledger's `sample_scored` row files no `unread_sends`, since it is not in `LEDGER_PIPELINE_KEYS`. So link 3's step writes `0` only on archive rows and drops floors on both homes; a ledger `0` would be a shape no fresh write makes.
- "Rows left unknown" is counted only beside a walk that wrote, so a second walk counts nothing.
- No home has a rebuilt outer row holding `rate_priced_usd`: the legs file none.
- Link 3's home: its floored archive row was composed from an l4-pin outer row plus the walked 88d7a519 ledger's floor step.

## Appendices

**Rows closed:**
- **A folded kind's key moves with no byte moved** (R18)
- **An unknown older row's floor sits in a field named for a rate price**
- R16β clause: "D5 and D6 landed by r16c".

**Rows to file (R16, owner r16f), verbatim from the brief § Rows it closes, 1–4:**
1. **An unknown amount has no home in `Budget`.** `Budget.plus` raises on `usd=None`. An unpriced bill whose hold holds no USD counts none, and the bench reserve folds unknown as `0.0`. A replay's bound is served inside `billed`. Unread lines with no USD bound meter none while their ledger's count is unknown. Root: a meter amount can be unknown. Re-test: a dollar cap armed after such a line reads its ledger's count unknown.
2. **A cell row a raise filed carries no count of its unread sends.** Root: a raised send carries what its cell's sends closed. Re-test: a charged error after a dropped request files `unread_sends: 1`.
3. **An unread reply's replay drops a priced rung's price and bounds an unread rung below its own.** Root: a banked reply keeps each send's read price beside its unread count, and a rung is bounded by its own request. Re-test as briefed.
4. **A campaign's delete leaves its hold on the book, at both doors.** Root: a delete releases its hold in the same write. Re-test: after a delete, the book holds no hold line naming the campaign.

**Lander's line 7, verbatim:** "Fold r14c's `_dropped` router into r16c's, so one def routes a ledger to what it drops, with the drop policy. The two route a ledger by the same shapes and take opposite policies on an inner tree with no standing owner (r14c refuses, r16c drops); a step drops what it cannot translate and never holds a landing (the operator, 2026-12-17), so r16c's policy stands."

**Roadmap DONE:** R16β D5 and D6 done by r16c. An unread replay meters at `(unread_sends+1)×` its node's or request's bound, or is refused `no_rate`. A banked reply and a cell row count their unread sends. Older rows are unknown, except L4 outer rows, which are `0`.

**CHANGELOG:** the brief's five lines, verbatim.

**Standing `release`, on `capo/dropped-replayed`:** the sending campaign closes the dropped send as a `release` at no cost. The replaying campaign meters the same cell `unread` with bound $0.038568 (2× the node figure).

**Census:**
- At base, only `potter/arms-unread` held unread lines: 13, all on one workspace campaign with 1 cycle. No inner-tree or draft line, so the inner-tree and draft rows went unwalked.
- At the tip, rows with `None`:
  - 34 on capo/gated
  - 1 on capo/replicated-unread
  - 2 on bench-refused
  - 2 on capped-graded
  - 3 on crossed
  - 3 on crossed-resumed
  - 1 on l4-forked-in-walk

  Every one has no step, so it files no replay part.
- No row was filed by a raise with a charged category and a step.
- No answered row is empty.
- No cell was warned more than once.
- NOT RUN:
  - per-leg pairing of `may_have_billed` False with an unread part;
  - `provider_hold` per strike;
  - TermNorm source: unverifiable, not reachable.

**Symptoms:**
- S1: `sample_measurement.py:236-242`. A web search bills as `Billed` but replays no part. Suspected root: R16 (r16f).
- S2: `steps.py::_MintedCycle.spent()` reads the dropped `spend.spent`. Suspected root: R14 (r14c's lander).
- `telemetry.py:82-94` with `offline_world.py:998`: a said cost below zero or not finite prices `unread`, while `left_unreported` is False and `unread_sends` is 0. That is a second path to unread beside `PipelineData.step_closed_unread`. Suspected root: `_reply_spend` keeps a cost no provider bills on `StepUsage.cost_usd` instead of reading it as unreported.
- `harbor.py:873` `_step_tokens`: an agent whose send closed unread is rate-priced, never `unreported_attempts`.
- `steps.py::_bank_tombstones`' `did` says "for a wiped cycle" on a campaign wipe.
- `sample_measurement.py:208` reads `pipeline.unread_sends` beside the row def for the bound, since a domain def cannot reach `telemetry.replay_bound`.
- `paper/bbeh-comparison/bbeh_potter_runner.py:181` calls `run_query` without `pairs` and was already stale before this chain.
