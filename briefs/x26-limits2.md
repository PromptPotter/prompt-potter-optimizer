# x26-limits2: every limit is a hold on the book; admission reads only the book (backbone v2, wave 5's rest)

**BASE:** `29905fe3a` = release/next with wave x25 landed. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `git show origin/out/x25-limits-report:report.md`, whole. Its link 2 is yours. It stopped because the coupon face
  (`grant.json`), the tier, the replay meters on ledgers, the per-user quota and job contention all live off the book.
- The ledger row **"Limits as holds on one book"**, as x25-land re-worded it.
- `docs/specs/backbone-v2.md`, the Money piece.

**The decision (orchestrator, 12-04; it overrides x25's "too wide"):** this is THE remaining pre-L4 reshape, so it
lands now, wide or not.
- What `admit` reads becomes the book. Each limit is a line on it, or a fold of its lines: the coupon's face when it
  is granted, a campaign's meter, the per-user quota, a reserve.
- `grant.json` stays as the grant's record of who holds what, a SURVIVOR. The book files the face as a line when the
  grant moves money, so `admit` never reads `grant.json`.
- The tier is the account's: if it is a config value, not money, `admit` takes it as the ask's input. Say which.
- Job contention (slots) is not money. It stays the box fold's, and `admit` takes the fold's answer as the ask's
  input, so it reads no file.

**Owns:**
- `domain/{money_admit,money_fold}.py` and `domain/records/money.py`;
- `infrastructure/llm/{spend_book,wallet}.py`;
- `infrastructure/store/{wallet_store (not GrantStore),account_spend,campaign_store}.py`;
- `application/jobs/quota.py` and `application/jobs/launcher/admission.py::admit_money`;
- the data root's money rows.

**Beside you:**
- **x26-worker** edits `admission.py`, but only for the command id on the launch line.
- **x26-lease** owns `ChargeBook.money`'s liveness read and `holders.py`.
- **x26-envdoor** owns `home_from_env` readers. If one sits in your files, leave its line to envdoor.

## Links

1. **The facts, red at base:**
   - `def held_wallet` 1 → 0;
   - `admit` is pure over `(book fold, ask)`: a test feeds it a book and an ask and no home;
   - a mint's reserve is a hold on the book from its ask until LAND converts or releases it. That closes the torn
     mint (x25-limits symptom 3): LAND cannot refuse what the ask already holds.
2. **The coupon face and the campaign meters become book lines.** The replay meters leave the cycle ledgers.
3. **The quota is a fold.** The per-user daily launch quota folds from the book or the box log, whichever records the
   launches; say which.
4. **The wipe, named:**
   - the book's shape moves, so the book and every campaign and draft go again (this is the last pre-L4 wipe);
   - name the rows in the commit body and in CHANGELOG, in a user's words;
   - `grant.json`, users and keys stay.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED, and the money
  lines in the derived files equal base (name any that move, and why).
- `test_a_taken_cycle_refuses_every_door_that_would_take_or_destroy_it` passes.
- `gate.py --changed` per link; the full gate once at the tip. The landing key moves: name it.

**Push:** `arc/x26-limits2`. Your **report** (`out/x26-limits2-report`, at most 250 words) covers:
- the links, as +/−;
- the facts;
- the tier and quota rulings;
- the wipe;
- the gate's result;
- Rows to file;
- Symptoms.
