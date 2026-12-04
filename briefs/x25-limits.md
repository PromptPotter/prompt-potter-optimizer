# x25-limits: every limit is a hold on the one book; a cycle's holder is its book claim (backbone v2, waves 5 and 6)

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `docs/specs/backbone-v2.md` (§ The spine; the Money piece; § How it lands, waves 5 and 6);
- the ledger row **"Limits as holds on one book"** in `docs/specs/code-debt-cleanup.md`;
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`: § 1, the wave 5 and 6 rows; § 3 "A2 LIMITS + HOLDER";
  § 5, symptoms 1 and 6.

Re-check every count at your base.

**This is THE pre-L4 wipe.** It drops `charges.jsonl` and every cycle ledger, so every campaign and draft goes. The
operator approved it on 12-03 as part of backbone v2. The measurement archive and the reuse caches are CACHE rows and
stay. `grant.json` stays.

**Owns:**
- `domain/{money_admit,money_fold}.py` and `domain/records/money.py`;
- `infrastructure/llm/{spend_book,wallet}.py`;
- `infrastructure/store/{wallet_store,account_spend,campaign_store}.py`;
- `application/jobs/quota.py` and `application/jobs/launcher/admission.py`;
- in `holders.py`: `holder_of` and `hold_released` (x25-boxlog owns its other defs);
- `cycle_state.py::CYCLE_HOLDS` and `opening.py::land_job`;
- the data root's rows for charges and ledgers.

## Links

1. **The facts, red at base** (`tests/test_spend.py`):
   - a fresh mint appends to `charges.jsonl` exactly once, from ask to LAND;
   - `def held_wallet` 1 → 0;
   - `file_holder(` 5/3 → 0.
2. **Limits as holds:**
   - Ceiling, share, reserve and quota are holds on the book.
   - `admit(money, ask)` reads nothing else: no `campaign_share`, `_landed` or `read_account_wallet` read beside it.
   - Balance, ceiling and quota are folds of the book.
3. **One write per admission:**
   - A mint's ceiling and its cycle claim join the admission's one write.
   - `move_campaign_money` and `land_job`'s claim stop writing the book separately.
   - Symptom 6 (a mint admitted before it claims its cycle) closes with this link; say how.
4. **The holder is the book's claim:**
   - A cycle's holder is read from its claim on the book (`campaign_store.py::cycle_claim` already names the job and
     the ledger).
   - `Hold.holder` leaves the cycle ledger.
   - A slotless job files a holder today without `land_job`: give it a claim on the same write path, and test it.
5. **The wipe, named:**
   - Change the data root's rows so a landing drops `charges.jsonl` and every cycle ledger, counted.
   - Name the wipe in the commit body and in CHANGELOG, in a user's words: "Campaigns and drafts from before this
     version are cleared; measurements and caches are kept."

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED. Money numbers in
  the derived files must equal base; name any that move, and why.
- A delete under a held cycle still refuses at every door (`test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it`).
- `gate.py --changed` per link; the full gate once at the tip. The landing key moves: name it.

**Push:** `arc/x25-limits`. Your **report** (`out/x25-limits-report`, at most 250 words) covers:
- the links, as +/− by area;
- the red-at-base facts;
- the slotless claim;
- the wipe, as rows, what goes and what stays;
- the gate's result;
- Rows to file;
- Symptoms.
