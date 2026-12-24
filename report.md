# gt1: the gate costs what it guards

Base `81e7d346c` · tip `ce4640d` on `arc/gt1` · origin/main dated Fri Dec 18 12:00:05 2026 +0100.
R30: 5 rows → 2. R16: 4 rows → 2. `promptpotter/` is untouched (+0/-0, `package_lines` 110,908).

| Link | Commit | `scripts/` | `tests/` | `test_lines` | `test_facts` |
|---|---|---|---|---|---|
| 1 `part`, never `ok` | `e95e9a2` | +86/-58 | 0 | 16,912 | 231 |
| 2 logs parsed once | `7894e68` | +1/-1 | +108/-84 | → 16,936 | 231 |
| 3a clamped cap | `a9abdcc` | +42/-8 | +35/-23 | → 16,948 | → 230 |
| 3b a wait's close | `ff845d5` | +1/-1 | +12/-4 | → 16,956 | 230 |
| 3c graded walks end | `ce4640d` | +39/-19 | +4/-1 | → 16,959 | 230 |

LEAN: the package did not shrink; no row's root was in it. Test lines grew by 47: the parse-once map and three clauses. No fact added, one edge fact deleted.

**Re-tests**
- 1: a stale behaviour key with `--only offline-run,served-values`: base `ok`, tip `FAIL`; pulled in by `served-values` alone, `part`, naming the key file. The other case, an engine edit with unbuilt entries, was not run.
- 2: parses 3,150 → 2,271, and no fixture parses a file twice. CPU about -6% on a one-fifth sample.
- 3a: red with the clamp dropped, and red with one cycle's count served; green as it stands.
- 3b: red where the door mints its own hold id; green on `potter/capped-graded`.
- 3c: with sr1's `ask_ready` removed the leg ends `crashed`; with it, it stops on the backend hole and the resume finishes. The leg checks that a third arm was asked, not that its rows were back ungraded: only this falsification shows that.

**Gate:** `--py --web --against 81e7d346c`, 32 checks green. equals-main: 115 legs unmoved, 2 new (`potter/coupon-clamped`, `potter/graded-unanswered`). Digests equal, no key moved, no wipe.

**Wall, cold, base → tip:** 491.9 → 435.8 s. Read it as "no slower": one run each, and an untouched test varied by 28% between runs.

| Check | Base s | Tip s | | Check | Base s | Tip s |
|---|---|---|---|---|---|---|
| offline-run | 289.5 | 261.1 | | surface-ledger | 9.4 | 13.6 |
| journeys | 195.8 | 170.6 | | served-values | 8.6 | 6.7 |
| pytest | 53.0 | 45.4 | | eslint | 37.7 | 1.2 (cache warm) |
| mypy | 46.5 | 45.0 | | tsc | 10.3 | 2.3 (cache warm) |
| optimizer-plugin | 22.9 | 20.7 | | engine-host | 15.6 | 12.5 |

The other 21 checks take 4 s or less each on both sides. offline-run carries two more legs at the tip.

**Holdout hunks** (briefed): links 2, 3a, 3b, 3c, each named in its commit body. No other chain's file was touched.

**Decided in-run**
- Link 4 is left. Both rows need a leg's state to die with its process, and a process per leg makes the check slower; the Windows row cannot be read on Linux.
- The three fork-door legs share one table (`STEERED_LEGS`), which keeps `run_child_leg` under its complexity limit.

## Rows closed
- **`offline-run` says `ok` for entries it did not build** (R30)
- **A journey fixture re-reads its leg's logs per fact** (R30)
- **The judge holds no clamped cap** (R30)
- **No leg proves a wait's close** (R16)
- **No leg ends a graded walk with rows back behind it** (R16)

## Rows to file
- **The journeys judge every root in one process** (gt1, 12-24), under R30: `journeys` runs after `offline-run` on the gate's longest path, single-threaded at 1.00 cpu/wall for about 160 s on four cores. What is left is served reads (`ServedLeg.read`, `nested_reads_as_top`), not parsing. Root: a root's verdict needs no other root's, so they can be judged apart. **Re-test:** `journeys` reads above 1.5 cpu/wall, every fact kept.

## Symptoms
- None beyond the row above.
