# x25-review: the review rides the round's served facts, and `Reviewer` goes

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Why now:** L4's weekend reads these checks, so they must be on a served channel, not only in `readout.log`.

**Read first:**
- the ledger row **"The review rides no served channel"** in `docs/specs/code-debt-cleanup.md`;
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`, § 3 "A3 REVIEW".

**Owns:**
- `application/optimizer_contract.py::Reviewer` and its implementers;
- `application/views/readout.py` and `application/runner/round.py::close_round`;
- the `round_facts` defs.

**Shared, named:** `application/optimizers/potter/` belongs to x25-potter, which runs beside you. In that folder you
edit only `members.py::round_facts` and any def you must add to `members.py`. You may call `l1.py::review_reading`,
but do not edit `l1.py`.

## Links

1. **The fact, red at base,** in `tests/test_scoring.py` or the test that owns `close_round`: after round 1, the
   round-1 verdict and the behaviour checks are among `Round.optimizer_facts`, served on the round's read.
2. **The move:**
   - `close_round` reads the round's audits and the campaign framing once.
   - Potter's `round_facts` emits the checks as `OptimizerFact` rows (key, label, text, value, kind).
   - `readout.log` prints them from the round's facts, like every other fact row. Its bytes stay the same or you
     name the move.
   - `class Reviewer` 1 → 0.
3. **The six cycle stats:** if they are cycle-level, not round-level, serve them where the cycle's other readings are
   served, or say in one line why the round carries them.
4. **The webapp:** if the round's facts are already rendered generically, nothing changes; say so. Otherwise add
   nothing; file one row instead.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED; the served
  round reads gain the facts (name the derived move).
- The served contract moves, so regenerate the TS types and name the contract hash.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe: `OptimizerFact` already carries rows like these.

**Push:** `arc/x25-review`. Your **report** (`out/x25-review-report`, at most 200 words) covers:
- the links, as +/−;
- the red-at-base fact;
- the `readout.log` byte verdict;
- the contract hash;
- the gate's result;
- Rows to file;
- Symptoms.
