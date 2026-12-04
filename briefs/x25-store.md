# x25-store: one door for a JSON document, one refusal rule for a bad line

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first** (in `docs/specs/code-debt-cleanup.md`), the rows **"Five JSON-document stores each write their own
load and save"** (§ 13) and **"`LineIndex` and `_Feeder` refuse a bad line two ways"** (§ 02).

**Running beside you; fenced at the def:**
- **x25-limits** owns `infrastructure/store/wallet_store.py`, except `GrantStore`, which is yours. It keeps
  `grant.json` as it is.
- **x25-boxlog** may add a new fold or tail that reads the box log. In `infrastructure/store/read_model.py` you own
  `LineIndex`, `_Feeder` and their refusal. If boxlog's landing adds a reader of either, the landing rebases it onto
  your rule.
- **x25-envacct** owns the account openers.

**Owns:**
- `wallet_store.py::GrantStore`;
- `infrastructure/identity/{grants,tokens,bulletin_board}.py`;
- `infrastructure/store/read_model.py::{LineIndex,_Feeder}`;
- a new shared door, if you need one, in the store layer.

## Links

1. **`Doc[M]`.**
   - **Fact, red at base:** each of the four document stores reads and writes its file through one shared door, a
     model's file read and written whole under its lock.
   - Their on-disk bytes stay identical: a stored grant, token or bulletin from base loads at the tip. Test that with
     a base-shaped file.
   - **No wipe:** these are SURVIVOR rows (who an account is), so their shape must not move.
2. **One refusal rule.**
   - `LineIndex` poisons the whole view on one bad line, while `_Feeder` refuses per fold.
   - Decide the rule by meaning (CLAUDE.md: "a state the system can enter but not report is the costliest bug"): a
     bad line is reported, and what it blocks is named.
   - Then merge the two tails if the rule allows it: `git grep -cE "^class (LineIndex|_Feeder)\b" --
     promptpotter/infrastructure/store/read_model.py` 2 → 1.
   - If a reader's behaviour moves, name it with a test.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe. The landing key must not move for the SURVIVOR rows; name it if it does.

**Push:** `arc/x25-store`. Your **report** (`out/x25-store-report`, at most 200 words) covers:
- the links, as +/−;
- the facts;
- the refusal rule you chose, and why;
- the gate's result;
- Rows to file;
- Symptoms.
