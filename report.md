# x25-envacct report

Base `93006d946` (release/next, Py 3.14); `origin/main` last commit Thu Dec 3 16:18:56 2026 +0100.
Tip `67de711c9` on `arc/x25-envacct` (= `wip/x25-envacct`).

## Links
- **ENVDOOR: STOPPED at census, not built.** Handing the home in from the edge reaches 3 files the sibling
  chains own: `jobs/reaper.py` (`refresh_rates`, `refresh_route_answers`; x25-boxlog), `llm/spend_book.py::_price`
  → `telemetry.call_price` and `jobs/launcher/admission.py::sends_on` → `priced_as` → `priced_pair` (x25-limits).
  That is three cuts, so common.md's stop rule applies. The ledger row "The install's per-home files are read
  off the environment" already says it **waits on a fork** (bound account vs. a `root` parameter on ~10
  pricing defs).
- **ACCT `67de711c9`: +62/−77 in `promptpotter/`, net −15** (+91/−99 across 20 files).
  `local_stores` and `build_stores_from_identity` are deleted. The CLI door (`cli/main.py`) and the bot
  (`admin_bot._relayed`) open the account once and hand `args.stores` to each verb. The API's `_caller` opens it
  from `IdentityDep`, and the command routes take `CallerDep` (`StoresDep` is gone). `embedded_run`, `account.py`,
  `landing.py`, `browser_sign_in.py` and `walk_world.py` call `build_stores`.

## Facts and counts (base → tip)
- `def local_stores` 1→0, `def build_stores_from_identity` 1→0, **`def tenant_stores` 1→1** (it is left only for the
  cut callers, `jobs/reaper.py` ×2 and `jobs/install_spend.py` ×1).
- `home_from_env(` below `config/` 5→5 (ENVDOOR was not built). `settings.X` 47/28 → 47/28.
- ENVDOOR's red fact was not built.

## Proof
- `gate.py --changed` was green on the link. The full `python scripts/gate.py` was green at the tip: 31 checks, 213 s.
- Equals-main (`offline_run.py --against` BASE's home): all 59 legs read `UNMOVED; derived UNMOVED`, so
  decisions and requests are unmoved for every optimizer.
- `--digests`: identical at base and tip (estimator `20c9fc7c06823c54`; capo, capo-pobb, gepa, levi, potter unmoved).
- No wipe. surface-ledger `deferred_imports` went 6→8, because the CLI door opens the account by module name and
  `--help` loads no use case.

## Decided in-run
- The CLI's door is `main()`, not each handler: one opening is handed inward, instead of 10 handler copies of
  identity+open.

## Rows closed
None closed whole. The `local_stores` and `build_stores_from_identity` halves of RECON's wave-2 "one opener" row
are closed.

## Rows to file
- **`tenant_stores` survives in the jobs files** (x25-envacct, 12-04): `jobs/reaper.py:46,94` and
  `jobs/install_spend.py:53` open a tenant's stores off a projects path, through `stores.py::tenant_stores`
  (`Root(projects_root.parent)`). Root: the sweep and the install-spend read take the door's `Root` and call
  `build_stores`. **Re-test:** `git grep -c "def tenant_stores" -- promptpotter` reads 0.
- **ENVDOOR, re-cut** (x25-envacct, 12-04): the five `home_from_env()` readers' hand-in crosses x25-boxlog's
  `reaper.py` and x25-limits' `spend_book.py` and `admission.py`. Run it after both chains land, as its own
  chain, once the existing ledger row's fork is decided.

## Symptoms
- `browser_sign_in.py:32,98`: sign-in builds `Root(path)` off `IdentityBundle.paths.projects_root`, because the
  sign-in door holds no opened `Root`. Suspected root: `IdentityBundle` carries a projects path, not the landed
  `Root` (filed in the existing "Root is built by hand past its door" row).
- `cli/main.py`: the bare invocation's `holds_active_pointer(landing.entry_root(), …)` opens a second `Root`
  beside the verb path's. Suspected root: the welcome branch runs before the door's opening.
