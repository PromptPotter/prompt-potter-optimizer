# x27-land report

Base `a488437e0`; origin/main dated Thu Dec 3 16:18:56 2026 +0100. `arc/x27-land` = `a7679a7c2`, 27 commits over `f5d69a248` (+17367/−34065). `a3a0c9c7c` keeps its hash; three folds: `6b73997f3` (x22+PY_START), `d78537494` (limits2+money3+lease), `c6d1adda0` (envdoor+x26 rows). `f2f9e8533`/`ea10fa2d9` bodies cut to 752/678 chars (now `60120ab43`, `85f7ac1d2`). x27: `d5b1f9ed4` migrate +637/−99, `b8646cdbc` notice +331/−24, `b50387353` seat +45/−16, `a7679a7c2` docs(land) +17/−8.

**Conflicts:** only `scripts/complexity_ledger.py` `package_lines` (notice, seat): set to the measured value. CHANGELOG merged clean, every line kept.

**Notice's loose ends, in its commit:** `/me` reads `held_release()`, refreshed by periodic step `release` (`jobs/reaper.py`) at start and daily, unknown until it answers; the CLI/embedded one-shot unchanged. `config/settings.py::release_order` (PEP 440) is read by the check and `landing.py::_newer`; an installed prerelease above the latest reads current (fact in test_security).

**Keys:** landing key `a70515085973ae8a` (unmoved); contract `0fdf7281 → 381be11f` (notice, `MeResponse.release`); behaviour keys unmoved.

**Baseline:** package_lines 100095 → 100762 (migrate +490, notice +157, seat +20); settings_env 31, deferred_imports 9; every other row equal at the tip.

**Diff** `git diff a7679a7c2 0b2a7b517`: empty.

**Gate:** full gate green, 31 checks; playwright passed first run (flake not seen). Migrate's v0.9.1 fact passes at the tip.

**Not done:** `arc/x27-land-flat` not pushed (ref outside this run's authorization); the flat tip `0b2a7b517` is on `wip/x27-land`.
