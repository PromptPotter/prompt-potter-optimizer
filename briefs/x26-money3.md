# x26-money3: a replay's price is filed once; one door moves a coupon

**BASE:** `3ccb52043` = `arc/x26-limits2`'s tip (every limit is a book hold; built on release/next 29905fe3a).
`common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:** `git show origin/out/x26-limits2-report:report.md`, its "Rows to file" 2 and 3.

**Why now:** a fix that moves a run record's shape after L4 would wipe the weekend's campaigns. This is the last
pre-L4 window, so this chain lands with the freeze.

**Owns:**
- the replay's price on `TokenUsageRecord` (its record and its writer) and on the book's `ReplayMetered`;
- `wallet_store.py::GrantStore.set` and `account.py::set_coupon`;
- the tests that call them.

**Beside you:**
- **x26-append** owns the box log's append;
- **x26-fork** owns forks and `opening.py`;
- **x26-envdoor** has landed `paths.py::enter_home`, on its own arc.

## Links

1. **A replay's price is filed once.**
   - Today it sits on the ledger's `TokenUsageRecord` and on the book's `ReplayMetered`. Decide by meaning, with
     architecture §0 (honest traces): the book holds money; the run's record holds what was measured.
   - If the replay's price is money (what the coupon was charged), it lives on the book alone, and the ledger's
     usage line names the replay without a price.
   - If the ledger's copy is the measurement the run reads, keep the ledger's and have `ReplayMetered` name it.
   - State the ruling in one line.
   - **Fact:** `git grep` shows one writer of a replay's price.
   - **Wipe:** if a record's shape moves, name the rows (ledger or book). That is allowed now.
2. **One door moves a coupon.**
   - `GrantStore.set` writes `grant.json` without the book, while `account.py::set_coupon` and the tests call both.
   - Make one door: it files `Granted` on the book and keeps `grant.json` (a SURVIVOR) as the grant's record.
   - **Fact, red at base:** no caller can write `grant.json`'s coupon without the book's `Granted` line;
     `GrantStore.set` has one caller, the door.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED, and money lines
  equal base (name any that move).
- `gate.py --changed` per link; the full gate once at the tip. The landing key moves only if a shape moves: name it.

**Push:** `arc/x26-money3`. Your **report** (`out/x26-money3-report`, at most 200 words) covers:
- the links, as +/−;
- the ruling;
- the facts;
- the wipe;
- the gate's result;
- Rows to file;
- Symptoms.
