# fx-day-b: the gate selects what an edit reaches, one door builds each leg, walls come from green builds; `/health`'s kept answer covers its whole tree

**BASE:** `8eb59bdf0` (release/next with `s3-read-modelsb` landed). `common.md` binds you.
**FOREGROUND:** never end your turn while a background sub-agent or command is still running.

## Why

An independent standpoint critique read the gate, CI and test changes of `10fc4b5ca..6599730cc` (G4–G6) and the
`/health` memo (perf-S4). Its findings, traced from source; each is one link with its probe. Reproduce each before
fixing it; if one does not reproduce, say so and skip it.

1. **`--changed` skips the tests that reach a moved helper through a conftest** (the one wrong skip).
   `scripts/gatehouse/python_tools.py:53-72` (`moved_tests`) and `kit.py:252` (`code`) pick only test files whose
   own import graph holds the helper, and no test imports a conftest. So an edit to `tests/factories.py::workspace`
   runs its 89 direct importers and skips the rest, though `tests/conftest.py:63,77,220` builds `own_home`,
   `built_stores` and `world` from it. The same holds for `tests/world.py`, `edges/spend_world.py`,
   `edges/security_world.py` and `rules/spend_values.py` through `tests/edges/conftest.py`. Fix: a helper's readers
   are its direct importers plus every test under each conftest whose `code()` holds it. **Probe:** a fact that an
   edit to `tests/factories.py` selects every test under `tests/conftest.py`'s reach.
2. **One door builds each leg entry, and a hit refreshes its recency** (findings 2 and 5 are one mechanism).
   - `scripts/offline_run.py:2360-2366` (`Stored.file`, `STORE_KEPT = 3`) evicts by build time, and a hit touches
     nothing (`build`, :2734). `gate.py --against REV` can evict this tree's entry just before `moved_against` or
     `journeys` reads it.
   - `served_values` (`offline_legs.py:63-79`) asks the straight entry with `--where`, which never builds. Three
     hand runs evict `straight/potter/K` while `walk/potter/K` stands, and the check stays red on rerun.
   - `offline-run` and `walk-world` both build `straight/potter/K` and coordinate by lock wait (:2736-2741). Five
     callers build: `tests/journeys/conftest.py:53-61`, `served_values`, `equals_main`, and the two checks.
   - Fix: `offline-run`'s pool builds every entry the gate asks for, the walk's included. Every reader asserts
     `built()` and never builds. A hit refreshes recency. **Probe:** after three unrelated builds, a hit entry
     survives, and `served-values` reads a straight entry that the gate's pool built.
3. **Walls come only from a green run that built, in one walls file.** `scripts/gate.py:155-159` records the last
   run's wall, including a store hit of a few seconds and a 0.4 s red run (`offline_run.py:2821` does the same for a
   failed leg). So the cold critical path is ranked by warm walls. CI caches only `.gate_cache/legs`
   (`ci.yml:67-72`), so in CI every check ties at `inf`. Fix: record a wall only for a green build. CI restores the
   walls file with the legs, from one path that `gate.py` and CI both read off `clone_cache()`. **Probe:** a red run
   and a hit leave the walls file unchanged.
4. **A cap reading carries its platform.** `graph.py:366` (`journeys` mb=860, "687 Linux") and `:386`
   (`served-values` 280, "224 Linux") enforce a Linux resident-set reading as a Windows commit-charge cap
   (`_execute:549` goes red only where a job meters). Fix: `mb` names the platform it was read on. A platform with
   no reading reserves but never goes red, and the report names the reading still owed.
5. **CI's matrix is the gate's `PLATFORM_JOBS`.** `ci.yml:107` (`matrix.job: [suite, legs]`) and `:70,:123`
   restate `graph.py::PLATFORM_JOBS` and the leg store's path. Fix: the `extras` check, which already reads
   `.github/workflows/`, asserts both equal. **Probe:** a job added to `PLATFORM_JOBS` alone turns `extras` red.
6. **`/health`'s kept answer covers every path the tree depends on.** `promptpotter/application/health.py:193` stats
   only directories that hold a listed file. So `mkdir webapp/x`, a page load, then a first file in `webapp/x` leaves
   "held" standing on a moved tree. The ignore files git reads (root `.gitignore`, `.git/info/exclude`,
   `.gitattributes`) are not statted either. Fix: the key covers every non-ignored directory under `webapp/` and
   those files. **Probe:** a test for that scenario reads "broken" after the first file lands.

Row only, not built: `graph.py:703` — under `--changed`, an edit to `scripts/processes.py` or
`scripts/last_green.py` selects no landing check. File it in `code-debt-cleanup.md` § 14 with Root and Re-test, and
close every § 14 row this chain fixes.

## Owns

`scripts/gate.py`, `scripts/gatehouse/*`, `scripts/offline_run.py` (the leg store: `Stored`, `build`, `STORE_KEPT`,
the walls and the `--where` door only), `.github/workflows/ci.yml`, `tests/journeys/conftest.py` (its build call),
`promptpotter/application/health.py` (`webapp_bundle` only), and their facts under `tests/`.

## Beside it

- `s3c-store-rows` runs at the same time on `promptpotter/infrastructure/store/`, `application/maintenance/steps.py`
  and `tests/edges/` + `tests/rules/` store facts. Never edit those.
- `launch-lines` may follow on `scripts/offline_run.py`'s inner-tree and launch code: stay inside the functions
  named above.

## Proof

- `gate.py --changed` per link.
- The full gate at the tip, twice back to back. The second run must be green with no rebuild of a hit entry.
- `gate.py --against <BASE>`: offline-run and equals-main green, digests unmoved.
- On the 4-core box: the cold full gate's wall and the tests-only `--changed` wall, base against tip.

**Push:** `arc/fx-day-b`. **Report:** `out/fx-day-b-report`, at most 400 words:
- links as +added/−deleted;
- each probe;
- what did not reproduce;
- the walls;
- gate; rows;
- Symptoms.
