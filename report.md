# r16g report

**Base** `655ae9cb944f54637212e6d2eab75e415f283484` (origin/release/next at claim; `origin/main` last commit Sat Dec 12 01:54 2026 +0100). **Arc:** `arc/r16g-2` (the arc to land; `arc/r16g` holds the same two links but has a missing space in `install_spend`'s per-account line, fixed in -2). wip history: `wip/r16g`.

## Checklist
WAITS-ON: r16c 1/3/4 counts, r24f-2 ancestor, r24h none, r16f none: TAKEN, all true. r18e link 2 not in BASE (`pending_steps` 0); r18e's diff over steps.py touches no def r16g edits or calls: TAKEN. BASE green (offline-run, journeys): TAKEN. NOT LANDED marks: TAKEN. Keys printed: L `3249cfc19458a92d` = STEPS tail; P unmoved at link 1. Census 1-5: TAKEN. Link 1: TAKEN, **with differs-1's judge hunk** (see census 4). Link 2: TAKEN; step home committed at link 1's key, unstamped (r18e not in BASE: the lander stamps it). No paid call.

## Census
1. Mark's holders: the wording reads (`money_text.py:114,123`, `answers.py:215-216`, `account_activity.py:115`) now read `bill_floor` / `unpriced_parts_text`; the lending reads (`money_admit.py:211,277`) read `Coupon.drew_unpriced_tokens`; `SpendBucket`'s, `l4/proxies.py:251`, `steps.py`, `campaign_config.py` untouched.
2. `SpendBook.spent`'s one reader is `node_context.py:395` (`.sent_usd`); nothing reads its `bill_floor`. `landing.py::_refunds`' `!= ZERO_SPEND` not edited.
3. `LiftCost` homes: `bench_scored` (only writer `bench/line.py:849`), `export.json`, and the kept `held-out` answer (the one `keeps_answer` kind whose answer holds one). 0 workspace `bench_scored` lines. `dashboard.json`/`index.json`/round files hold no absence (equals-main moved only `export.json`).
4. Base legs: 0 refund lines everywhere. Unread bills on zero-token lines: `potter/capped-unmeasured` 35, `potter/arms-unread` 56 (+39 with tokens), `capo/interrupted-twice` 1 (+`/new` 1). Absence `unpriced_tokens`: `potter/arms-unread`, `capo/dropped-replayed`, `capo/interrupted-twice`. **The brief's premise was wrong: `row_spend_is_its_own_filed_bill` runs over every leg** (`journeys/conftest.py::otherwise_than_filed` reads each root; the `Invariant` row only lists legs that must exist), so it judges `capped-unmeasured` and `capo/interrupted-twice`. The tip went red there without the hunk, so differs-1's hunk rode link 1 (floor line, docstring sentence, message words). With it, journeys are green on every leg.
5. Digests identical at base and tip (estimator `e0fa6046…`, potter `9cfb640a…`).

## Links
| link | commit (-2) | promptpotter +/- | tests +/- | package_lines | test_lines / test_facts |
|---|---|---|---|---|---|
| 1 | `2da6f4559` | +64 / -43 | +4 / -4 (judge) | 110203 → 110224 | 18010/243 → same |
| 2 | `d88622624` | +60 / -22 | +1654 / -1 (step home, 1 rule re-point) | → 110262 | same |

Neither link deletes code overall. The growth is what the fix needs: a counted field, its sum, its wording, the grace's property, and two steps. Both BASELINE raises give that reason in their commit bodies. No test added; no fact deleted.

Keys: L `3249cfc1 → b0e83590` (kinds.charges) → `3d8d1a8a` (commands held-out; kinds cycle/draft/workspace ledger, cycle/draft export; tables record). P: unmoved at link 1; at link 2 the `CostAbsence` literal and the `COST_ABSENCE_WORDS` key moved. T, B unmoved.

Probes: every one in the brief came out before → after as written (in the commit bodies). Probe 5 (throwaway, production doors): BASE `$0.0123`, link 1 `≥$0.0123` + "1 part at no known price: the dollar figure is a floor."; headroom 4.4877 both. Refunded through `ChargeBook.refund`: `$0.0123`, headroom 4.4877. A BASE-shaped refund line read back: `≥$0.0123`, "parts at no known price, how many not kept…", headroom 4.4877.

Step home `b0e83590be3fab42`: 3 files, 517,549 bytes, from `potter/arms-unread` run at link 1. The first walk carried 1 bench_scored line and 1 export. A second walk counted nothing. Read back as `ReadBench(absent=search_parts_unpriced)`.

**Tip gate** (`gate.py`): green except `doc-claims` on R16's `CostAbsence.UNPRICED_TOKENS` cite, which the brief expected. **equals-main `--against 655ae9cb9`**: every leg's decisions and requests UNMOVED. The one derived move is `potter/arms-unread/arm-potter` `export.json` `bench.cost.absent`. A link-1 run showed `potter/l4-forked-in-walk` moving 2 of 118 inner requests; the tip run read UNMOVED, so I treat it as a flake (Symptoms). Wipes: none. Decided in-run: differs-1's hunk; I took the step home from the leg store's link-1 build.

## CHANGELOG (### Changed)
- An account's spend, a campaign's spend in the tree, the Activity pane and the admin's install spend read `≥` wherever a bill came back with no price, even one that reported no tokens, and the note under it counts those bills. What the host's allowance lends is unchanged. A refund made before this release never recorded how many such bills it gave back, so an account refunded before reads `≥` from now on.
- Exports and the API name a bench lift with no per-dollar figure, because a search part had no price, `search_parts_unpriced` (was `unpriced_tokens`).

## Ledger lines for the lander
- Strike both rows below. Before striking, fix the first row's cite: "`preflight.py::check_cap_funds_round` refuses a mint on `held.usd`, a floor wherever a round it read is one" → "`preflight.py::check_cap_funds_round` (read at `preflight.py:140,181` and `head_to_head_price.py:329`) weighs a run's cap against a cell's billed price and reads no account floor".
- R16 header (`:292`) "next: r16g, r16f · probe: none yet; 19 rows stand" → "next: r16f · probe: none yet; 19 rows stand" (19 = 19 − 2 closed + 2 filed below), with "r16g, 2026-12-17: an unpriced count is of parts" among its landings. Sequence row (`:40`) "none yet · 19 rows | B unv. | R15; next r16g, r16f" → "none yet · 19 rows | B unv. | R15; next r16f".
- R24 "The terminal words a served value by hand" (`:784-786`): re-point `answers.py::install_spend` to `answers.py:202,222` (its two "billed + … priced at our rate" lines at the tip).
- The judge's re-statement rode link 1, so nothing is left to land apart.

## Rows closed
- **An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing**
- **A cost per lift's absence names tokens where it means parts**

## Rows to file (R16, owner r16f)
- **`SpendBook._spent` states 0 parts for a count it never took** (r16g, 2026-12-17): `spend_book.py:343` builds `UserSpend(metered.usd_amount, metered.token_amount, 0)`, and `unpriced_parts` defaults to 0, so the run's spend says no part went unpriced even though nobody counted. Its one reader, `node_context.py:395`, reads `.sent_usd` alone, and nothing reads its `bill_floor`. Root R16; chain r16f. Re-test: the count reads `None` there or is taken from the book.
- **`l4/proxies.py:237` reads `bucket.unpriced_parts or 0`** (r16g, 2026-12-17): a count that was not kept reads as 0. Root R16; chain r16f, which owns `SpendBucket`'s `None` counts.

## Symptoms
- `scripts/offline_run.py:2017` (`run_l4_forked`, `pause_in_walk`): the pause lands on a timer, so `l4-forked-in-walk`'s inner requests can differ between runs and equals-main can flag a move with no code cause. Root: the gate's legs (holdout owner).
- equals-main reported no move on `capo/dropped-replayed` or `capo/interrupted-twice`, but both legs' `export.json` changed `unpriced_tokens` → `search_parts_unpriced` (checked against the leg store). So the parity trace leaves those capo legs' exports out. Root: the gate (holdout owner).
- `money_text.py::LifetimeSpend.of`'s "Up to $X unreported: calls billed in tokens alone" caveat prints even when the unpriced bill counted no token, so it says "tokens alone" about zero tokens. Root R16/R24 wording, owner r24i.
- `answers.py::install_spend` still words "billed + … priced at our rate" by hand (R24, r24i).
