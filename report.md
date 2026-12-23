# h1d: STOPPED at link 1, refused by the gate's surface-ledger check

**Decision needed.** Link 1 is built and proven but raises `package_lines`. House rule 6 makes that refusal a stop, and `scripts/complexity_ledger.py` is outside the file set, so I raised no ceiling. Link 2 was not started. No `arc/h1d` is pushed: the green prefix is empty. Link 1 is `wip/h1d` (00ab2fa87, one `wip:` commit).

- **Both numbers:** `package_lines` 114903 here, 114854 at the merge-base with release/next (`0ac7a0245`). At BASE (`8196c48ed`) count and ceiling are both 114876, so link 1's own growth is **+27** (+65/-38, `io.py` alone).
- **Why it grows:** `Listening` has two entries (`listen`, `rung(until)`) and stands beside `rung_until`, whose loop it replaces; `stamp_files` is a new def. My estimate, not built: about +18 at the tightest. Link 2 adds a deploy watch, so expect more.
- **To go on:** allow the raise, with its reason in the commit body (as h1f3 did), or name a deletion. A new run then takes link 1 from `wip/h1d` and builds link 2.

**Base:** `8196c48ed`, the brief's; it is not on release/next, its parent `0ac7a0245` is. `origin/main`: Fri Dec 18 12:00:05 2026 +0100. Guards 2-4, 5a, 6-8 print as the brief says; guard 1 prints nothing, so links 3 and 4 were never this run's.

**Throwaways (Linux), base → tip**

| | Base | Tip |
|---|---|---|
| (a) waited file deleted | not rung in 1.5 s | rung, 2.5 ms, 2 takes |
| (a) moved out | not rung in 1.5 s | rung, 1.2 ms, 2 takes |
| (b) compaction by a second process | last read = settled (on `.stamp` alone) | last read = settled (on `stamp_files`) |
| (c) `rung(until)` | no such def | 0.8 ms past its instant; at a write made 0.1 s in, 0.101 s |
| (d) write during the threaded read | no such def | next `rung` 0.1 ms, kept over a `listen` that moved; the one after sleeps to its instant |
| (e) `len(io._WAITS)` | 0 | 0 |

(b) did not reproduce symptom 3's miss at base: one trial, a race.

**Gate at the tip** (`gate.py --against 8196c48ed`): 33 checks, 19 of them "unchanged since green", 2 failed: `surface-ledger` (above) and `journeys` (56 passed, 1 failed: `test_a_waiting_send_names_holds_that_were_open`, the red the brief allows). `equals-main` ok: 102 legs `UNMOVED; derived UNMOVED`; capo's five gated/interrupted legs print `derived UNMOVED` alone.

**Keys:** `--digests` equal at both. No key file is in the diff: landing key `2a71371244721ad2`, `SERVED_CONTRACT` `6a3f2e02a4acefb4`. L4 seat keys were not printed; the lander still owes that check, as `io.py` is on an outside manifest's closure.

**Tests:** `test_lines` 17557 → 17557, `test_facts` 240 → 240; none added or deleted. No wipe, no step, no paid call.
**Not run:** Windows, link 2's throwaways, the `_settled` / `_task_result` cost for the proposed h1g row.
**Process:** link 1's edit of `io.py` was written by a script through the shell, before the repo's hook told me edits go through Edit; I then read the result back. I read `interlock.py` and `registry.py` for link 2's names and edited neither.

## Rows closed
None. **`sweep_deaths` never restarts after a fault** and **A change is found by a stat walk on a clock, never announced** both stay.

## Rows to file
None.

## Symptoms
None beyond the brief's.
