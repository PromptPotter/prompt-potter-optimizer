# x25-envacct: the environment is read once at the edge; one opener for an account's stores (backbone v2, waves 2 and 5)

**BASE:** `93006d946` = release/next, at Python 3.14. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- `docs/specs/backbone-v2.md` (§ The spine: "the environment is read once, at the edge"; the Accounts piece: "the
  opened account is handed inward");
- `git show origin/brief/wave-5:briefs/RECON-backbone.md`: § 1, wave 2's "one opener" and wave 5's "home and install
  read once"; § 3 "C".

## Links

1. **ENVDOOR.**
   - **Owns** the five `home_from_env(` readers below `config/`: `pricing.py` (3), `capabilities.py` and
     `model_catalogue.py`. Grep them at base.
   - **The fact, red at base:** a process whose environment changes after entry answers as before.
   - Each reader gets the home handed in from the edge.
   - The 47 `settings.X` reads in 28 files are NOT in this chain: name the count at base and tip.
2. **ACCT.**
   - **Owns** `account.py::local_stores`, `stores.py::tenant_stores` and `api/deps.py::build_stores_from_identity`,
     plus their callers' one line each.
   - **The fact, red at base:** one `def` opens an account's stores (`build_stores`); `git grep -c` on the other three
     defs goes 1 → 0.
   - Every door hands the opened account inward.

**Not in this chain:** money and jobs files. Those belong to x25-limits and x25-boxlog, running beside you. If a caller
line sits in their files, cut it (one line under "Rows to file").

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe.

**Push:** `arc/x25-envacct`. Your **report** (`out/x25-envacct-report`, at most 200 words) covers:
- the links, as +/−;
- the facts;
- the counts at base and tip;
- the gate's result;
- Rows to file;
- Symptoms.
