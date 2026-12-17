# r30k report

**Base** `64eecc4cd`; `git log -1 --format=%cd origin/main` = Sat Dec 12 01:54:04 2026 +0100. **Arc** `arc/r30k` = `f42a354` (six links, fast-forward from base); `wip/r30k` = `f8075f0` (tree equal to the arc). `git diff --stat 64eecc4cd arc/r30k -- promptpotter` prints nothing.

| Link | Commit | promptpotter/ | tests | test_lines / test_facts |
|---|---|---|---|---|
| 1 equals-main reads every campaign a data root holds | `87d5f01` | none | none | 17987/245 → 17987/245 |
| 2 a derived hash is named by its record, or read as itself | `188067b` | none | none | 17987/245 → 17987/245 |
| 3 a replay's verdicts are rules judged against its world | `b0d4a7d` | none | +33/−3 | 17987/245 → 18017/245 |
| 4 a manual launch runs on healed-cut, its bench a rule | `50093f2` | none | +26/−0 | 18017/245 → 18043/246 |
| 5 the judge reads a live set-aside on capped and unpriced | `d1593d3` | none | +34/−63 | 18043/246 → 18014/246 |
| 6 the step-homes walk costs what it reads, its key R18's | `f42a354` | none | none | 18014/246 → 18014/246 |

**Facts added:** `test_a_manual_launch_sends_no_bench_cell_before_its_operator_asks` (link 4, a new INVARIANTS row on `potter/healed-cut`). **Lost:** link 5 cut the set-aside half of the edge fact (renamed `test_a_clamped_cap_reads_the_campaigns_spend_never_one_cycles`); the served leg's live clause now judges it. No test outside the charter was met.

**Re-tests.** Link 2 row 3: an early dashboard value moved 1 entry at L2, 4 files / 147 entries at L1. Row 4: an export manifest edit read MOVED at L2 and UNMOVED at L1. Link 3 vs L2: 100 legs UNMOVED, plus 5 derived-only legs UNMOVED. Link 4 vs L3: only `potter/healed-cut` MOVED. Link 5 vs L4: all 105 UNMOVED. Journeys green at every link (57 passed at L4). Every falsifier is red (appendix D).

**Digests** are unchanged at every link: estimator 98d8284da9375dce, capo 564d41fcad20b03c, capo-pobb 3c9102a4a649c325, gepa d875000c26ff05d7, levi a0b1bc65aeacaadd, potter 3c043ed1dff47c71.

**Tip proof** `python scripts/gate.py --py --web --against 64eecc4cd`: 33 checks, 2 red.
- `equals-main` is red by design. The residual, per class (0 unclassed):
  - 47,499 base-side `<hash N>` entries pair with names stripped (link 2), across 99 legs;
  - 144 derived labels the base lacks (link 1), across 10 legs;
  - 5 `no base` derived-only legs (link 1);
  - 10 healed-cut files MOVED by its manual launch (link 4).
- `served-values` is red, and it is **not a chain move**. The file regenerates unchanged whenever the nested entry was built after the straight one (3 of 9 store pairs tried). It moves +2 s whenever the cached nested entry predates the rebuilt straight one (appendix F). I restored the generated file and did not commit it.

**Decided in-run.**
- L3 and L4 were recommitted after their equals-main proofs, for mypy-only edits: an annotation dropped, and `released` renamed `closed`. Each recommit also carries a BASELINE raise, with its reason in the body. The tip proof covers both trees.
- Each surface-ledger raise is in its link's body.

## A. Rows closed
In `code-debt-cleanup.md`, R30 rows 6, 3, 4, 2 and 5 are deleted. Row 1 is cut to "The judge holds no clamped cap". R30's step-homes row moved to R18 as "A step reads today's path constants and a live process" (link 6). The header counts are left to the lander.

## B. Rows to file (each with its root)
1. **"A cycle's export names its campaign's mint treatment, not the one its launches ran"** (`application/bench/export.py:62`, `cycle_reads.py:162`). Root: the export reads the campaign's mint and not the cycle's. Nine cycles mismatch: capo/diverged (4), potter/rebased fork_602b5697, potter/l4-forked-resumed (2), potter/l4-forked-in-walk (root plus fork_06cd1446).
2. **"served-values ranks stamps across two entries by wall time"** (`scripts/build_ts_types.py:727`, `_Held`). Root: stamps from the straight root and the nested root are sorted together. A cached nested entry built before a rebuilt straight one shifts the straight run's served stamps, so the check goes red with no code change.
3. **"A terminal leg's derived files race its SIGINT"**: capo/interrupted and interrupted/new derived `cached` 3↔4 between two builds of one tree. Root: where the interrupt lands is not fixed by the world.
4. **"A crossed leg's decisions move on a T move of a knob it never reads"**. Root: the mating draw is seeded by the treatment digest.

## C. Symptoms
- `scripts/build_ts_types.py:727`: served stamps are ranked across entries (B2).
- `offline_run.py` `banked` still raises 3 times (down from 5); `run_dropped_replayed` raises once (down from 5). Each remaining raise refuses a world that never ran its scenario.

## D. Falsifier reds (verbatim, paths shortened)
- L3, 2-round replay with double releases and an aux step: `a_replay_of_a_dropped_send_reads_unread`: "sent 4 optimizer calls the world answered", "held 4 optimizer sends", "released 2 optimizer holds, the world dropped 1"; `a_replay_of_a_dropped_cell_reads_unread`: "released 2 backend holds, the world dropped 1", "a banked cell billed [2] steps, so a replay line is no send", "read 2 backend replays unread of 1 dropped".
- L3, paused replay: "ended [PAUSED], the replay of a finished campaign"; "held vacuously: 1 optimizer sends dropped, 0 replayed".
- L4, manual guard removed plus held-out ask skipped: "20 bench cells sent before the operator asked"; "served the bench read (can run: False) before the ask"; "no held-out pass scored the bench past line 2079".
- L5, set_aside halved: capped "served a $0.011 set-aside live, its book held $0.022 at line 61"; unpriced "… at line 57".

## E. Link lists and readings
- **Link 1:**
  - 5 no-base legs: capo/gated, interrupted, interrupted-twice, interrupted-twice/new, interrupted/new.
  - 10 new-label legs: capo/dropped-replayed, nested/potter/l4, potter/l4-authored, l4-forked-in-walk, l4-forked-resumed, l4-pin, l4-renamed-rows, l4-replayed, l4-seat-refused, potter/rebased.
- **Link 2:** the census is in `census.txt` beside this report, with its ties (e.g. `levi_seed` ↔ `levi_paradigm_shift`). The export mismatch list is B1.
- **Link 3:** the raise census of `run_dropped_replayed` went from 5 to 1, and `banked` from 5 to 3.
- **Link 5:** the served live `set_aside` is $0.022 on capped (line 61) and on unpriced (line 57); billed $0.04836, used $0.07036.
- **Link 6:** the changed gate was 76.9 s (step-homes 9.8 s, pytest 57.1 s). The import closures are `steps.py` 176 of 439 modules and `migration.py` 23. The desk's step-homes reading is still owed.

## F. served-values pairs (straight key × nested key → lines moved)
The tip pair is straight 2e13 (16:02) × nested e306 (15:42). Moved: 2e13×e306, 2e13×dc7f, 147b×e306, 7f70×e306, 7f70×dc7f. Unchanged: 2e13×735e, 147b×dc7f, 147b×735e, 7f70×735e. That is, the file moves exactly when the nested entry was built before the straight one.
