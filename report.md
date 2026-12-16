# r16 report

Checklist: (1) the designed red went green at link 1: run. (2) The line check at base and at links 1 and 2: run. (3) The census of readers of filed sums: run (the planner's reading holds, and no reader compares a filed figure with a re-derived one). (4) `build_specs.py` and `build_ts_types.py` byte-equal at each link: run (named moves below). (5) equals-main at the tip: run. (6) Link 3's two re-test clauses: clause 1 run; clause 2 NOT RUN, because it needs a scored remote cell through `scoring/turns.py`, which is outside the set. (7) Link 4's unread-replay count per leg at links 3 and 4, and its `booked_usd` census: run. (8) Stopped links: none. Links 1-4 all landed on `arc/r16` = `450222dc0`.

Base `3071e44e3` (whose parent is `838b8db73`). `origin/main` was last committed Sat Dec 12 01:54:04 2026 +0100. Each link sits on one `wip:` save commit (pushed before the link closed); the lander folds them.

| link | commit | promptpotter/ | tests | test_lines / test_facts |
|---|---|---|---|---|
| 1 | `ff9ec600d` | +53 −25 | 0 | 17565→17565 / 230→230 |
| 2 | `9728c17ec` | +41 −41 | 0 | unchanged |
| 3 | `fd15abb9e` | +10 −9 | 0 | unchanged |
| 4 | `450222dc0` | +25 −32 | 0 | unchanged |

`package_lines` went 106849 → 106870. That is +21, carried by `usd_sum` (two `@overload`s), `USD_RESOLUTION` and `usd_room`, which are the fix itself. The baseline was raised to 106876 at link 1 and to 106877 at link 3 (the explicit `stores=None`). Each raise is named in its commit body.

**Probes:**
- Link 1: `round(` in spend.py+spend_rollup.py 12→0; `round(total, 6)` 1→0; `def usd_sum` 0→**3**, because the brief's two `@overload` stubs also match "def usd_sum"; `usd_room(` 0→5.
- Link 2: `booked_sum` 6→0; "Unrounded" 1→0; `used_usd + rate_priced_usd` 2→0.
- Link 3: `account_stores` in backend.py 2→0. Clause 1 raised `RuntimeError` (no account is bound) at base and at link 2, and returns `"host"` at link 3.
- Link 4: `all_reported` 3→0; `any(cost is None` 1→0; `booked: float | None = None` 1→0.

**Moves:**
- Link 1 (equals-main against base): `gepa/capped` went from 47 backend cells to 46, and its C2.1 hole count from 16 to 17. This corrects base, which admitted a 47th cell on +1.39e-17 of room. `potter/capped-unmeasured` `reserve_usd` moved 0.008656 → 0.008655, and its derived files moved with it. Every other leg was unmoved.
- Links 2, 3 and 4 (each against the previous link, `--derived`): every leg unmoved, derived files included.
- Tip against `3071e44e3`: only those two legs moved. Per optimizer: capo, capo-pobb, levi, potter (all but capped-unmeasured), controlled and nested are unmoved; gepa moved on `capped` only.
- `--digests`: unmoved on both sides (estimator e0fa…, capo 0a6e…, capo-pobb 44d7…, gepa d374…, levi 17e3…, potter 10e1…).
- Full gate at the tip: 31 checks green.
- Keys: L `88d7a519e9b05eae` and `SERVED_CONTRACT` are unmoved.
- Link 1 regenerated `served-values.generated.ts` (masked ids shift by 2). An unrounded float's digits now match `_MINTED` as an id; no value moved.
- Link 4 regenerated `docs/specs/data-root.generated.json` (the `LLMResponse.cost_usd` description).
- One stored figure moved at link 4: in `potter/healed`, the banked reply `3e15feae…json` had `cost_usd` 0.00017999999999999998 at link 3 (0.00018 at base; `fsum` against `sum`) and is `null` at link 4. Banked replies with a null cost went 10 → 11 on potter and stayed 0 on every other entry.

Facts added: none. Facts deleted or rewired: none; no test pins a 6-place sum. Wipes: none. Decided in-run: see Symptoms. Row 4's cProfile re-test: NOT RUN. The `line` world's profile harness is not named in the set, and the tip gate held the CPU.

## Rows closed
- **Two derivations of a line's search spend differ in USD on equal tokens** (link 2)
- **`BackendClient.cells_paid_by` asks for the bound account on a remote backend** (link 3)

## Standing under R16
Rows 1, 2 and 5 go to r16b, after h16b and D1–D3. Row 4 keeps its Waits, and its re-test was not run here. Link 3's clause 2 was NOT RUN (it needs `scoring/turns.py`). The lander's check 3: § R16's "5 rows stand" and its table row now stand at 4.

## Link 4 throwaways (link 3 → link 4)
- (1) A 429, then a reply billing 0.01: `cost_usd` 0.01 → 0.01. Its replay reads `reported` 0.01 at both links.
- (2) A `RemoteProtocolError`, then a reply billing 0.01: `cost_usd` 0.01 → None. The replay reads `reported` 0.01 at link 3 and `unread` at link 4. The throwaway home holds no rate table, so no rate prices the model; with one it reads `rate_priced`. This is D6's case, not a stop.
- (3) `_sum_spend` gives the same at both links: all reported 0.004/None; beside rate None/0.003; neither None/None; one 0.002/None.
- These ran at the Admission close and the accumulator rule. Driving the full chat door through the offline world was NOT RUN (`offline_world.py`'s scope wiring).
- Unread `replay_metered` lines were 0 at both links on every entry (capo 5, gepa 1, potter 1674, controlled 153, nested 192), so the stop-if did not fire. Census: every `booked_usd` / `.cost_usd` hit is in Owns or reads a single bill's `CallPrice` / `StepUsage`.

## Line check (34 campaigns: every potter full leg plus nested)
|diff| ≤ 1.2e-16 at base, link 1 and link 2. The largest gaps are on arrived and unpriced (−1.1e-16) and web-priced (−6.9e-18); every other campaign reads 0.0 at base.

## USD-sum census
Every hit now goes through `usd_sum` or is in the not-a-book-sum list: `spend_book._past`, `sample_measurement:283,291`, `head_to_head_price:121,301`, and `capabilities.py:69`, which is a per-million rate shown, not a sum. `spend_rollup:238,246` are token sums or ratios.

## Symptoms
- The brief's two-path probe does not parse in `doc-claims`, which takes one path. Link 1 spells it as two probes: `spend*.py` and `money_fold.py`.
- `build_ts_types.py:622`: `_MINTED` reads a float's ≥12 fractional digits as a minted id. The root is the masker scanning numbers inside the JSON dump.
- The planner's list stands, all unfixed: `money_fold._replayed`/`spend_rollup.metered` 0.0 (D5), `harbor.py:1113`, `cycle_state.py:1045`, `spend_book.reserved` (D1), `turns.py:589`, `inner/spawn.py:385` (D3), `_cost_of`'s raw compare, and `_spend_to_round`'s inputs.
- Link 2: `maintenance/landing.py:199,341` read a `BankedSpend`, not a `UserSpend`, so they read `.spend.sent_usd`.
- Link 1 left `spend_book.py`'s import order unsorted, and `gate --changed` passed it. Ruff fixed it at link 2.

## Lander's checks owed
1: row 6 on the desk copy. 2: the holdout diff is empty (verified here). 3: the § R16 heading and table counts. 4: re-shape § R16.
