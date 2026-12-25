# sc32: commits 31 to 35 of the sixth laying (`cd6c697f3`)

**No fault.** All five commits stand on their own, the tests at 35 are green, and no message needs mending. No change of the plan is asked for.

## Faults

| commit | what | cause | change of the plan |
|---|---|---|---|
| none | | | |

`faults.json` is `{}`. The checker ran as it is on `regroup/2026-12-25-check-tool`; nothing in it was mended.

## Passing states

| place | in the series | laid again | result |
|---|---|---|---|
| 31 | `ad3211474` | `59f5ff768` | ok, 106 s |
| 32 | `f10288db5` | `db08156b6` | ok, 68 s |
| 33 | `878dbb59f` | `23b9db84c` | ok, 77 s |
| 34 | `05b1420c7` | `c14318ed3` | ok, 485 s, offline legs and journeys too |
| 35 | `d90197b29` | `1bef1c76d` | ok, 561 s, offline legs and journeys too |

Pushed as `arc/sc32`. At 35 it differs from the series in eight files only: seven generated ones and the ceilings in `scripts/complexity_ledger.py`. `data-root.generated.json` goes from 10,060 lines to 88, which is its length at the end of the series too: the pushed copy was stale, no fault.

## Tests at 35

| check | result |
|---|---|
| `pytest` | green, 36 s |
| `vitest` | green, 2 s (7 files, 14 tests) |
| `offline-run`, `journeys` | green, run by the checker at 34 and at 35, not again |

## What is new in the range, read against check5

- 31, 32, 33 and 35: the same patch as in check5.
- 34: one hunk is gone from it, `self.ask_ready()` after an ended walk in `scoring/turns.py`. It is laid in 13 now, and `turns.py` at 34 is the same file, byte for byte, as in check5. Neither the message of 34 nor its CHANGELOG lines speak of it, so nothing there is left false.
- 15 files at 34 differ from check5 through repairs folded in before 31. The range touches four of them (`CHANGELOG.md`, `code-debt-cleanup.md`, `sample_measurement.py`, `complexity_ledger.py`); I read the first three together with the range's own hunks and found no clash. `has_limit_node`, which those repairs take out, is named nowhere at 32, 34 or 35.
- No new hunk is laid in the range, so none is laid only to be replaced later.
- What check5 passed was not read again line by line.

## Messages to mend

None. The five messages are unchanged from check5.
