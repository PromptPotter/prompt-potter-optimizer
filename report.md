# x26-envdoor report

Base `29905fe3a` (origin/main last commit: Thu Dec 3 16:18:56 2026 +0100). Arc tip `7382251dc` on `arc/x26-envdoor`.

**Links** (`promptpotter/` lines)
- 1+2 `679a4d41a`: the install's home is entered once. +31/−12. The fact is red at base and green at the tip.
- 3 `ebdc30a46`: `tenant_stores` is deleted. +35/−43.
- 4 `7382251dc`: the sign-in uses the served `Root`. +10/−11. The baseline goes from 100157 to 100167.
- Net +76/−66 (+10 lines). The growth is the named process fact and its loud error.

**The one place:** `landing.py::entry_root` sets `paths.py::enter_home`. Rates, capabilities and the catalogue read `entered_home`, which raises if read before the entry. Script entries (`offline_run`, the `offline_world` child and server, `build_ts_types`, `smoke_wheel`) and `factories.py::fact_root` enter too.

**Re-tests**
- `home_from_env(` outside store: 7 → 2. Its docstring names both readers.
- `line` cProfile: 213 → 7 calls, against 7 `Root`s opened.
- `def tenant_stores`: 1 → 0.

**Gate:** full gate green (31 checks). In mid-chain, links 1+2 and 3 ran with `surface-ledger` red; link 4 raised the baseline.

**Equals-main:** all 59 legs (capo, capo-pobb, gepa, levi, potter) had decisions, requests and derived output UNMOVED. Digests are identical (potter `2704f850df9b759d`). No wipe.

## Rows closed
- **The install's per-home files are read off the environment, under the send path**
- **`tenant_stores` survives in the jobs files**
- **A process's `Root` is built by hand past its door** was cut to `health.py::_box`.

## Rows to file
- **The CLI's welcome branch enters twice** (x26-envdoor, 12-04): `cli/main.py:832` calls `entry_root()` to read the pointer, then a bare `promptpotter` falls through to `resume`, whose `land_at_entry` calls `entry_root()` again: two `Root`s, two env reads. Root: `land_at_entry` takes the `Root` its caller entered. **Re-test:** `git grep -c "entry_root()" -- promptpotter/presentation/cli/main.py` == 1.

## Symptoms
- `browser_sign_in.py:32,98`: fixed in link 4.
- `cli/main.py:832`: two `Root`s, filed above.
- `optimizer_manifest.py:727` (`_stamps`) holds a `Root` but reads `host_catalogue()` and `snapshot_path()` off the process home. That is correct now, but it is a second door if a caller's `Root` differs.
