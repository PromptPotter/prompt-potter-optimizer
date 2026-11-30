# Design: Money is one book (Fable, read-only, at `adfdae41d`, 2026-11-30)

**The one root.** A `Hold` means three things on three logs: an account hold (`charges.jsonl`), a campaign's
ceiling (the root cycle ledger) and a job's claim of a cycle (its ledger; also who OWNS the cycle, `holder_of`).
Every join in `holds.py` re-assembles that tree; one tree on the account's book removes them. `[U]` = unverified.

**The brief's premises the tree contradicts.**
- Money is 17 files, 6,059 lines: `free_tier.py` sits in `application/`, and `free_tier_file.py`, `money_text.py` join.
- THREE files write the charge book, not two: `holds.py` (3 sites), `llm/spend_book.py` (6), `landing.py:610`.
- `charges.jsonl` and `grant.json` are `Fate.RUN` (`data_root.py:372,378`; decisions § 0011): account money is
  run data today, wiped and never migrated, so no migration is owed (fork 2).

## 1. Every money fact today

| Fact | Type and file | Written at | Read by | Writers |
|---|---|---|---|---|
| rate | `pricing.py::Rate`; `rates.json`, route answers (CACHE) | `refresh_rates`, `_fetch_route_ceiling` | `compute_usd`, `rate_ceiling` | 1 |
| a call's price; a priced key | `CallPrice`, inside `Bill` and `TokenUsageRecord`; `PricedKeyRecord`, cycle ledger | `spend_book.py::Admission._price`; `llm/telemetry.py:142` | `MoneyFold`, `spend_rollup`; `cycle_state.py:862` | 1 each |
| hold (job, cell, call, set-aside) | `Hold`, `charges.jsonl` | `holds.py::hold_job`, `change_budget:288`; `SpendBook.hold`, `set_aside` | `MoneyFold`, `_Bills` | 4 sites, 2 files |
| ceiling (campaign) | `Hold`, parent `None`, ROOT cycle ledger | `holds.py::hold_on` | `_HoldsFold` → `CycleHolds.ceiling` | 1 def |
| share (cycle claim) | `Hold`, CYCLE ledger | `hold_on`, from `holds.py:238,254,390`, `admission.py:186`, `opening.py:171,183` | `CycleHolds.claim`, `LiveCycle.share`, `holder_of` | 6 call sites |
| asked ceiling, cycle axes, pause, overshoot | `StandingBudgetRecord`, cycle ledger | `holds.py:240,296,298,489,499` | `CycleState.standing_budget` | 5 sites |
| charge | `Bill`, on `charges.jsonl` AND copied into `TokenUsageRecord.money` | `Admission.settle` | `MoneyFold` (both logs), `_Bills` | 1 |
| unreported, release; refund | `Lapse`, `Release`; `Refund` | `Admission`, `holds.py::release_run`, `spend_book.py:588,668`; `landing.py:337,610` | `MoneyFold`; `_Bills.refunded` alone (`charge_book_fold` skips it) | 2 files; 1 |
| coupon face | `CouponGrant`, `grant.json`; else `settings.HOST_COUPON` | `account.py:530` → `GrantStore.set` | `wallet.py::read_coupon`, `free_tier.py::on_free_tier`, `install_spend.py`, `landing.py:333` | 1 |
| balance | `wallet.py::Coupon`, `AccountWallet`, computed | — | `holds.py::read_account_wallet` (5 callers) | 0 |
| free tier | `FreeTier`, `free_tier.yaml` (SURVIVOR) | operator | `tier_ceiling` → `holds.py::_admitted` | 0 |
| quota | job files (SURVIVOR); `_rate_buckets` (process memory); `User.max_*` | `JobRegistry` | `quota.py::campaigns_today`, `check_launch_quotas`, `slot_rate` | — |
| rollup, banked spend | `SpendRollup`, `CYCLE_METERED`, `CAMPAIGN_METERED`; `TombstoneRecord`, workspace ledger | folds; `account_trail.py:157` | dashboard, `campaign_store.py::metered_spend`, `_Tombstones` | 1 |
| budget position | asked: payload + `StandingBudgetRecord.asked`; admitted, share: `HeldBudget`; spent: `SpendBook.count` | — | `SpendBook`, `holds.py::spend_counts` | 0 |

**Second folds.** Five read money lines: `MoneyFold`; `account_spend.py::_Bills` (the charge book again);
`_HoldsFold`; `_Tombstones`; `SpendBook._spent/_count/_left` (two logs, inside `infrastructure/llm`). Two joins
more: `read_account_wallet` and `_share` (book + job registry + cycle ledgers).

## 2. The one book
**The log** is the account's `charges.jsonl`. **Lines, the smallest set (5):**
- `Held {hold_id, parent, payer, bound, reserve, kind, node, subject, asked}`; a later line of the same id restates
  it. `bound` is what it and its children may meter, `reserve` what it holds of the coupon (today a job's two
  `Hold`s on two logs). A campaign's ceiling is the `Held` whose id is the campaign's, and `asked` rides it.
- `Charged {hold_id, payer, price: CallPrice | None, tokens, at_most: Budget | None}`; `at_most` is today's `Lapse`.
- `Released {hold_id, why: ended | expired}` · `Granted {face, afresh}` (replaces `grant.json`) · `Refunded`.
- **Priced** is a field, not a line: the quote is `Held.bound`, the bill is `Charged.price` (fork 1).
### Folds: clauses of `domain/money_fold.py::MoneyFold`, and the one place the book is NOT enough
- balance = face (last `Granted`, else the install default) − host `Charged` at most since the grant + `Refunded`
  − Σ `reserve` kept by open root holds. Replaces `Coupon`, `account_bill`, `_Bills`' sums, `_live_holds`.
- ceiling left and a run's **spent** take TWO inputs: the book, plus Runs' metered read of the cycle ledgers
  (`CYCLE_METERED`, `CAMPAIGN_METERED`). A resumed cycle's earlier job and a `search` meter's replays are on no
  hold of the book. So "every spend decision reads one fold" holds for the coupon only, until fork 1.
- **asked** = `Held.asked`; **admitted** = the job hold's first `bound`; **standing** = its latest. Quota: fork 5.
### The one writer: `wallet_store.py::ChargeBook` (`hold`, `restate`, `settle`, `release`, `grant`, `refund`)
**The one admission:** `domain/money_admission.py::admit(money: Money, ask: MoneyAsk) -> HeldBudget`, pure.
`MoneyAsk` = job id, declared, asked, sends (payer, priced), campaign id, subject, tier ceiling, grace, the
spawner's room, the meter, `metered` (Runs' read, above) and `pending` (siblings asked, not yet held: Host's).
`HeldBudget` gains its `Held` lines; a refusal is a typed error in today's order. Its caller is
`jobs/launcher/admission.py`, under the gate: fold, `admit`, `ChargeBook.hold`, then `JobRegistry.move(ADMIT)`.
### What crosses, as data
- Money → Runs: `HeldBudget`; per send a `hold_id` and `CallPrice`. Runs → Money: a send's ask, its `SendOutcome`,
  `metered`. The run's spend book stays the cycle ledger (§ 0003), alone halts a run (§0.5), drops its `Bill` copy.
- Host → Money: `(account, hold_id)` per dead producer's job, from the sweep; the writer appends `Released
  {expired}`. The fold has no clock and reads no job. The claim's ownership half is Host's; its record is `[U]`.

## 3. The deletions (the net is an estimate, not a measure)
- `jobs/holds.py`, 981 lines, goes. Deleted: `cycle_share` 9, `hold_on` 14, `_live_on` 14, `_ended` 5, `_share`'s
  registry walk ~40 of 63, `move_campaign_money` 10, `LaunchAsk` 37, `admit_pass` 27, `admit_arms_money` 25,
  `hold_job` 9, `release_run` 6, `reap_dead_runs` 8, `spend_counts` 21, `read_account_wallet` 35, `_live_holds` 12.
  Moved pure into `money_admission.py` (~330 → ~220): `admit_money`, `admit_launch`, `launch_refusal`, `_admitted`,
  `_unenforceable`, `_reserve`, `clamped_change`, `_move_campaign_money`, `admit_call`. Not money, moved whole
  (~170): `sends_on` (Pipelines); the round-limit defs `:485-560` (Runs); `coupon_status` `:908-981` (Control).
- `account_spend.py`: `_Bills` 68 less its `window` (the activity read, `account_activity.py:110`, stays),
  `account_bill` 21, `billed_under` 6, `unreported_under` 12, `cycle_unreported` 8 → fold clauses (~50).
- `GrantStore` 20, `CouponGrant` 13, `Coupon` 23, `read_coupon` 9, `LiveCycle` 19, `Lapse` 8, `_HoldsFold`'s
  ceiling and share ~15; `SpendBook._filed/_spent/_out/_count/_left` ~75 → one position read (~25).
- **Net: about −450 to −600 package lines `[U]`.**

## 4. Data
- **Survivors near money:** `free_tier.yaml`, `api_keys.json`, the job files (Host's); none moves. Caches stay.
- **Run data a reshape wipes:** `charges.jsonl`, `grant.json`, every cycle ledger (count first:
  `ls .promptpotter/projects/*/campaigns`). Links 1–3 and 5 move no shape. Links 4 and 6 do, and wipe: every
  account's coupon returns to its full face and each hand-set grant is dropped (fork 2).
- If the book is promoted to SURVIVOR, the one-shot migration maps v0.8.21's shape, per account: `hold` → `held`,
  `bill` → `charged`, `lapse` → `charged` with `at_most`, one `Granted` from `grant.json` at its `granted_at`.

## 5. The falsifier
- **`tests/test_spend.py` (156 tests)**, by name stem: `forks_launched_side_by_side_hold_one_ceiling…`,
  `a_raised_ceiling_is_reshared…`, `no_burst_of_sends…`, `every_paid_door_admits_its_declared_ceiling…`,
  `a_coupon_the_host_sets…`, `the_free_tier_holds_an_ungranted…`, `deleting_a_spent_stub_fork_keeps_its_money…`,
  `a_hold_and_a_refund_are_fsynced…`, `a_call_on_no_run_holds_the_coupon…`; `a_book_v0_8_21_wrote…` is rewritten
  at link 4. **`tests/test_security.py`:** `a_landing_that_drops…gives_its_coupon_back…`, the `campaigns_today` three.
- **Offline run:** `gate.py --only equals-main --against <base>`: every leg `UNMOVED` (and `--derived` on links
  1–3); `--digests` equal; `resumed/`, `skipped-resumed/` on `warm/`'s bills and priced keys (`offline_run.py::bought`).
- **Must not move:** the refusal order `no_api_key` → `budget_unenforceable` → `host_allowance_exhausted` (422
  each; reasons `OVER_DECLARED`, `USED_UP`, `HELD`); 409 `campaign_ceiling_unshared`, `campaign_ceiling_held`,
  `quota_exceeded`; 429 on a contended launch; `RESERVE_PER_CEILING` = 2; `UNPRICED_GRACE_USD`; the tier ceiling
  no axis lifts; admitted whole or refused, set-limits alone clamps; a refund = the host-billed sends under the
  dropped unit since the grant; an unreported send counts at its bound, never as spent.

## 6. The chain (each one commit, gate-green; `application/optimizers/` untouched in all)
1. **One writer.** No disk change. Every line construction moves into `ChargeBook`'s verbs. Files: `holds.py`,
   `wallet_store.py`, `spend_book.py`, `landing.py`. **`jobs/`.** Done: `git grep -cE "(charges|book)\.append\("
   -- "promptpotter/*.py"` = 0 (14 today).
2. **One position.** No disk change. `SpendBook._filed/_spent/_out/_count/_left` and `holds.py::spend_counts`
   become one `domain` read of the book and `metered`. Files: `spend_book.py`, `money_fold.py`, `holds.py`,
   `served_dashboard.py`. **`jobs/`.** Done: `git grep -cE "def (_out|spend_counts)\b" -- "promptpotter/*.py"` = 0.
3. **One admission.** No disk change. `money_admission.py::admit`; the non-money defs go to their owners; Host's
   `admission.py` moves ADMIT; `holds.py` is deleted, its 17 importers re-point, and the rows naming it move:
   `docs/decisions.md` § 0003, `application/CLAUDE.md` § Run admission, `docs/operations/access-model.md`.
   **`jobs/`, the most; Host's chain starts after it.** Done: `git grep -c "jobs.holds" -- promptpotter docs` = 0.
4. **One tree. DISK: wipes run data** (or fork 2's migration). The ceiling and the share leave the cycle ledgers
   for the book; a job holds one `Held`; `Granted` replaces `grant.json`; the lines are renamed. It waits on
   Host's claim record: `admission.py:186` and `opening.py:171` file a claim with no money. Files:
   `records/money.py`, `money_fold.py`, `cycle_state.py`, `wallet_store.py`, `data_root.py`, `campaign_store.py`,
   `jobs/launcher/{admission,opening}.py`, `holders.py`, `account.py`. **`jobs/`.** Done: `git grep -cE
   "hold_on\(|cycle_share\(|GrantStore|class Lapse" -- promptpotter` = 0. The trace's `LEDGER` reads no `Hold`.
5. **One fold.** No disk change; it needs 4's `Granted` for the coupon's window. `_Bills`' sums, `account_bill`,
   `billed_under`, `Coupon`, `read_coupon` become `MoneyFold` clauses. Files: `money_fold.py`, `account_spend.py`,
   `wallet.py`, `landing.py`. Done: `git grep -cE "def (billed_since|refunded|account_bill|read_coupon)\b"` = 0.
6. **No Bill copy. DISK: wipes cycle ledgers** (4's landing). `TokenUsageRecord.money` becomes `hold_id` +
   `CallPrice`. Files: `records/money.py`, `llm/telemetry.py`, `spend_book.py`, `spend_rollup.py`,
   `scripts/offline_run.py::bought`. Done: `git grep -c "money: Bill | CallPrice" -- promptpotter` = 0.

## 7. Forks for the operator
1. **`Priced` as a line: is the book the ONE fold?** Only with each replay's metered price and each send's cycle on
   the book do ceilings read it alone; that rewrites § 0003. **Recommendation:** a field now, two inputs stay.
2. **Is the book a SURVIVOR?** Today a reset drops it, so a "lifetime" coupon (§ 0003) restarts at any wipe.
   **Recommendation:** run data until outside users exist (§ 0011), so link 4 wipes; else promote it there (§ 4).
3. **Shares stated or derived.** A share is derivable (ceiling − spent − siblings), yet each ceiling move restates
   every live cycle's. **Recommendation:** stated through this chain; derive in a later, behaviour-moving link.
4. **The lease:** Host's sweep appends the release, or a TTL. **Recommendation:** the sweep; a TTL puts a clock in the fold.
5. **The daily campaign quota off the book**, so no job file survives for it. **Recommendation:** yes, in Host's chain.
