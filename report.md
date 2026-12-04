# x25-limits: report

Base `93006d946` (origin/main `Thu Dec 3 16:18:56 2026 +0100`). Arc `arc/x25-limits` @ `f1bd17c`, 3 commits. **Partial: link 2 not landed.**

**Links, promptpotter +/−**
- **4** `1b8ef66` holder = last claim on the book (+79/−104). `Hold.holder`, `CYCLE_HOLDS`, `file_holder` and `CampaignStore.holds` are removed. `Money.claimers` and `ChargeBook.claimer` are added.
- **3** `389fad0` an ask with no cycle on disk is decided at the ask and filed at LAND, `land_admitted` (+70/−57). `move_campaign_money` and `Opening.land` are removed.
- **5** `f1bd17c` wipe rows (+29/−17).
- **2** *not done*. Its brief asks that `admit(money, ask)` read only the book, but the coupon face (`grant.json`, which stays), the tier, replay meters on ledgers, the per-user quota and job contention all live off the book. Landing it means first redesigning how those are stored, which is too wide for one link here. `def held_wallet` is still 1.
- Total: +175/−175. The code did not shrink.

**Red at base, green now**
- A fresh mint writes the book once from its ask to its LAND (`test_spend.py`).
- `file_holder(` 5/3 → 0.
- A slotless run holds its cycle by its claim (`test_a_slotless_run_holds_its_cycle_by_its_claim_on_the_book`). It is filed on `slotless_opening`'s write path.

**Symptom 6 closes.** No book line lands before the claim, so no crash leaves a hold that claims no cycle.

**Wipe**
- What goes: `charges.jsonl`, and every `.runtime/ledger.jsonl`, each taking its campaign or draft whole (3 retired rows, with their locks).
- New names: `charge_book.jsonl` and `.runtime/cycle_ledger.jsonl`.
- What stays: the archive, the caches, `grant.json`, users and keys.
- This clone's home held 0 campaigns.
- CHANGELOG says it in a user's words.

**Gate and proof**
- `gate.py --changed` was green after every link.
- The full gate at the tip was green (31 checks).
- Equals-main: all 82 legs UNMOVED, money lines identical, digests equal to base. The comparison read a copy of the base home with its files renamed.
- `test_a_taken_cycle_refuses_…` still refuses.
- Landing key: `bed2839e795911e9` → `c88d15d3f80c0a58`.

## Rows to file
- Limits as holds (link 2): the coupon face as a book line, campaign meters off the book, the quota as a fold. Re-test: `def held_wallet` 1 → 0. The existing row's "waits for the wipe" is now stale.

## Symptoms
- A live job now holds its cycle until it is released (it used to be until its run declared). A superseded parent stays held while the same job runs its fork.
- Between START and `enter_cycle` a holder's stage reads None.
- A mint's reserve is not on the book between ask and LAND, so the admission at LAND can refuse after planning. That leaves a torn mint, which the landing drops.
- The first `--changed` playwright run failed while specs were regenerating the landing key; it passed when rerun.
