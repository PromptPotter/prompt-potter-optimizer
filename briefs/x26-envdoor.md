# x26-envdoor: the install's home is read once, at the process's entry; `tenant_stores` goes

**BASE:** `29905fe3a` = release/next with wave x25 landed. `common.md` binds you; where it differs, this brief wins.

**FOREGROUND:** never end your turn while a background sub-agent or command is still running. This session is not
woken again, and the chain stalls.

**THE BAR (operator, 12-03 and 12-04):** readability and navigability outrank lines, and the package size is
accepted. Never inline a helper whose name states a step, and never write a line a reader must decode.

**Read first:**
- the ledger row whose re-test is `git grep -n "home_from_env(" -- promptpotter ':!promptpotter/infrastructure/store'`
  (§ 07, "Waits on a fork");
- the `tenant_stores` row x25-envacct filed;
- `docs/specs/backbone-v2.md` § The spine: "the environment is read once, at the edge".

**The fork, decided (orchestrator, 12-04):** pricing, capabilities and the model catalogue read install-level files.
The install's home is one per process, not a keyed subject. So it is a process fact, read once at the process's entry,
which is the CLI's `main`, the API's lifespan, the admin bot's start, a worker's start and a test's fixture. Every
reader below takes it from that one place.
- This is no "bound account, else a parameter" chain, and no `root` parameter threaded through about ten pricing defs.
- Name that one place, and make reading it before the entry set it a loud error, never a silent re-read of the
  environment.
- If a caller genuinely holds a different home than its process's (a test that opens two homes in one process),
  that caller passes its `Root` explicitly, and it is the only door that does.

**Owns:**
- `config/paths.py::home_from_env` and its readers outside `infrastructure/store`;
- `tenant_stores` and its callers (`reaper.py`, `install_spend.py`);
- the process entries' one line each.

**Beside you:** x26-worker (the worker's entry) and x26-lease. If the worker's entry is being rewritten, add your one
line in its new entry and name it under Rows to file for the landing.

## Links

1. **The fact, red at base:** a process whose environment changes after its entry answers as before (pricing reads
   the home it entered with).
2. **One read:** `git grep -n "home_from_env(" -- promptpotter ':!promptpotter/infrastructure/store'` reads 2 or fewer,
   and `home_from_env`'s docstring names them.
3. **`tenant_stores` goes:** `git grep -c "def tenant_stores" -- promptpotter` is 0. Its callers take the door's `Root`.
4. **Symptoms from x25-envacct:**
   - `browser_sign_in.py` builds a `Root` off `IdentityBundle`'s projects path;
   - `cli/main.py`'s welcome branch opens a second `Root`.

   Fix each one if it is one edit, else file it.

## Proof

- Equals-main: `offline_run.py --against` BASE's home. Every leg's decisions and requests are UNMOVED.
- `gate.py --changed` per link; the full gate once at the tip.
- No wipe.

**Push:** `arc/x26-envdoor`. Your **report** (`out/x26-envdoor-report`, at most 200 words) covers:
- the links, as +/−;
- the facts;
- the one place, by name;
- the gate's result;
- Rows to file;
- Symptoms.
