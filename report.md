# x25-envacct

Base `93006d946`; main's last commit Dec 3 16:18 +0100. Tip `67de711c9` (`arc/x25-envacct`).

**Links**
- ENVDOOR: stopped at census. The hand-in crosses `reaper.py` (boxlog), `spend_book.py` and `admission.py` (limits). That is three cuts. The ledger row says it waits on a fork.
- ACCT `67de711c9`: +62/−77 `promptpotter/`. The CLI door, the bot and the API `_caller` open the account once and hand it inward. `StoresDep` is gone.

**Facts, base→tip:** `local_stores` 1→0, `build_stores_from_identity` 1→0, `tenant_stores` 1→1 (cut). `home_from_env(` 5→5. `settings.X` 47/28→47/28.

**Gate:** full gate green, 31 checks. Equals-main: 59/59 legs unmoved. Digests unmoved. `deferred_imports` 6→8 (CLI door, `--help` stays lazy). No wipe.

**Rows to file**
- **`tenant_stores` survives in jobs files**: `reaper.py:46,94` and `install_spend.py:53`. Root: take the door's `Root`. Re-test: `git grep -c "def tenant_stores" -- promptpotter` == 0.
- **ENVDOOR re-cut** after limits and boxlog land, once the fork is decided.

**Symptoms**
- `browser_sign_in.py:32,98`: `Root(path)` is built off `IdentityBundle`'s projects path.
- `cli/main.py`: the welcome branch opens a second `Root`.
