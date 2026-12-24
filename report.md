# sp3: a seat's end never stops the other seats (R37)

Base `81e7d346c` (still `release/next`'s tip); `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1. an L4 seat pairs no origin and walks no sibling | `524fd1e38` | +21/-23 | 0 |
| 2. a round-file sync and a spend sum skip work that stood | `0623686de` | +3/-2 | 0 |

LEAN: `package_lines` 110908 → 110907; `test_lines` 16912 and `test_facts` 231 unmoved; no fact added.

**Cause, profiled:** `_pair_origins` did walk every sibling, and so did the init survey (`CampaignSurvey`). Both turn slow once the siblings' folded ledgers outgrow `KEPT_MAX_BYTES` (64 MiB): each walk then refolds them cold.
**Who read it:** only `evidence/head_to_head.py::_origins_read`. Seats on the same rows and instrument ran the same origin, so a seat now files none.

Offline, 62 seats on one draw, mean ms standing still per inner run, base → tip run side by side. Ledgers here are ~0.3 MB, so a 1 MiB cache stands in for a real home's overflow; the pilots' own 0.4 s per run was not reproduced on real ledgers.

| finished inner runs | 10-19 | 30-39 | 60-62 |
|---|---|---|---|
| origin pairing at run end, 1 MiB | 104 → 0 | 431 → 0 | 613 → 0 |
| stalls over 100 ms at init (survey), 1 MiB | 212 → none | 411 → none | 1053 → none |
| origin pairing at run end, 64 MiB | 25 → 0 | 80 → 0 | 70 → 0 |

All stalls over 100 ms: 109.2 → 44.2 s at 1 MiB (wall 124 → 60 s); 30.9 → 25.5 s at 64 MiB. Link 2 alone, 64 MiB: 31.6 → 29.6 s, one pair of runs, within noise.

**Still over 100 ms at 60, 64 MiB:** round enter and close, `close_cycle`: 105-185 ms typical, flat in finished runs, their own appends and file writes (offline answers return at once, which glues steps together). Full garbage collections: 110 → 360 ms as the heap grows. Outer run: `panel_rows` 1.4-2.0 s twice at init; `bench_origin` 0.3-0.5 s once.

**Gate** `--py --web --against 81e7d346c`: 31 of 32 green; `equals-main` RED, by link 1's intent. Every leg's decisions UNMOVED. Eight `potter/l4-*` legs and `nested/potter/l4` moved in `readout.log` only: an inner run no longer prints "identical origin already run in …", its advice line and a blank. **Accept this at the landing or drop the survey half of link 1.** `--digests`: all six unmoved. No wipe.

**Decided in-run:** `evidence` over two inner runs now shows their origins `unread` (CHANGELOG says so). A seat's preflight also no longer names unreadable siblings.

**Shared files:** `bench/line.py` (mc1, rs1), `initialization/open_cycle.py` (rs1). `git merge-tree` against `arc/rs1`, `arc/mc1`, `arc/cm1`: no conflict; the merged trees were not gated.

## Rows closed
None; R37 had no standing row.

## Rows to file
- **R37 · An outer round's spend refolds every inner run's ledger.** `bench/line.py::_bench_counted` → `CampaignStore.spend`: 0.3-0.5 s once at 60 inner runs.

## Symptoms
- `store/read_model.py` `KEPT_MAX_BYTES`: any remaining walk over all campaigns refolds each ledger once they outgrow it. An ordinary (non-L4) account still pairs and surveys on the loop.
- `close_cycle`, 1 MiB: one 2.4-3.0 s stretch near the outer's end in three of four runs, tip included; not traced.
