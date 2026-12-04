# x27-migrate: chain report

Base `a488437e0` (origin/main dated Thu Dec 3 16:18:56 2026 +0100). Arc `arc/x27-migrate` @ `0f4b018e3`.

**Links** (`promptpotter/` lines are cumulative from base):
1. +fact `89b0f1302`: test only, 0 package lines. Red at base: there is no `land`, and base's resume finds no campaign because it was wiped.
2. +mechanism and +steps `3dadb961f`: +551/−61. The growth is the migration itself. RETIRED rows are gone.
3. +policy `0f4b018e3`: docs only.

**Steps on the v0.9.1 home** (`potter_l4` leg):
- `f61d4c93`, `182ecf6a`, `ad06599d` and `547f0284` are empty: there is nothing to translate.
- `bed2839e` (limits): re-points 173 book lines, drops 22 holder lines, renames 22 ledgers.
- `c88d15d3` (boxlog): folds 22 job files into box lines.
- `fc303fdb` (limits2): re-points 301 book lines and meters 128 replays.
- `1f3028dd` (money3): pairs 128 replays with their book meters.
- `4c572343` (worker): carries 88 box lines.

**The fact:**
- All 62 legs of each old home, v0.9.1 and x25, land with 0 dropped. Each leg's money `repr` is identical before and after.
- `cycles`, `evidence` and `resume` of a paused potter, CAPO or GEPA campaign all work.
- `land-data --dry-run` lists each step with its counts.

**Refuses loudly, naming the file:**
- a key no step leaves;
- a live producer or a live job;
- non-JSON content;
- unnamed job fields;
- an orphan refusal or queued ask;
- a box log already beside the job files;
- an unmetered or mispriced replay;
- a deleted cycle's meter;
- a job still queued.

**Gate:**
- The full gate is green (31 checks).
- Equals-main: 81 legs UNMOVED, decisions and requests alike. Digests are unmoved.
- `--release`: the npm and pip audits pass. The advisories check gets HTTP 403 from the Dependabot API, so I could not confirm that #176 and #177 are still listed. GitHub's push banner shows 2 (1 critical, 1 moderate), and they stay until main moves.

**Decided in-run:**
- `offline_run --against` is unchanged: base's home is already at the tip key.
- `wip/x27-migrate` holds the draft and was not force-pushed.
- Nothing is wiped.

## Rows closed
None.

## Rows to file
None.

## Symptoms
- `scripts/gate.py --release` gets HTTP 403 on Dependabot alerts from this desk. The suspected root is that the integration token lacks the alerts read scope.
