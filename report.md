# x26-limits2 — every limit is a hold on the book; admission reads only the book

Arc `arc/x26-limits2` at `3ccb52043`, base `29905fe3a`.

**Links** (`git diff --shortstat` over `promptpotter`):
1. `00b7533ea` fix(money): a mint's reserve is held on the book from its ask. 1 file, +14/−15.
2. `91a17933b` (after two wip commits, `0b2b41d38` and `6646c8ba2`) feat(money): the coupon face (`Granted`) and replay meters (`ReplayMetered`) are book lines, and `admit` is pure. 23 files, +346/−328. Then `3ccb52043`, which fixes the e2e fake issuer.
3. Quota: a ruling, nothing built.
4. Wipe: shipped inside link 2.

Arc net: +359/−342 (+17). The `package_lines` ceiling went 100157 → 100174; the commit body gives the reason.

**Facts (red at base, green now):**
- `git grep -c "def held_wallet"` 1 → 0.
- `test_a_launch_is_admitted_on_its_books_lines_and_its_ask_alone` builds `Money` from book lines alone, with no home.
- `test_a_fresh_mint_holds_its_reserve_from_its_ask_and_its_land_files_its_claim` closes the torn mint.

**Rulings:**
- **Tier:** config (`free_tier.py::tier_ceiling`), an ask input (`Launching.tier`).
- **Default face:** `settings.HOST_COUPON`, carried in `CouponTerms`. A granted face is the book's own line.
- **Contention:** the box fold's running jobs, an ask input (`Launching.running`).
- **Quota:** the box log's fold (`JobRegistry.list_launched_today`). It is not money, and `admit` never reads it.

**Wipe:**
- `charge_book.jsonl` becomes `money_book.jsonl`, and `.runtime/cycle_ledger.jsonl` becomes `cycle_events.jsonl`. Every campaign and draft goes; this home held 0 campaigns.
- `grant.json`, users and keys stay, and the landing files each grant on the new book.
- The landing key moved `547f0284` → `75975620`. The CHANGELOG states this in a user's words.

**Gate:**
- `gate.py --changed` was green per link.
- The full gate is green at the tip (31 checks). Playwright was first red on the used-up-coupon e2e case and is fixed by `3ccb52043`.
- `test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it` passes.

**Equals-main:** 59 of 59 legs are UNMOVED, derived files included. The comparison ran against BASE's home with its two files renamed to the new names. Digests are equal.

## Rows closed
- "Limits as holds on one book" (code-debt-cleanup.md §05).

## Rows to file
- **The quota reads one thing off the box log.** `quota.py::campaigns_today` reads `load_campaign` for the mint's date. Root: the box log's LAND line says whether it minted. That change is in `records/box.py`, which this chain does not own.
- **Two doors move a coupon.** `GrantStore.set` writes `grant.json` without the book; `account.py::set_coupon` and the tests call both. Root: one door that files `Granted` and keeps the survivor.
- **A replay's price is kept twice:** on the ledger's `TokenUsageRecord` and on the book's `ReplayMetered`.

## Symptoms
- `opening.ask` is now only a flag (`opening.py`, not owned by this chain).
- The base home needed hand renames before `--against` could compare it.
