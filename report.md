# ln19: six chains joined on `f58f37ca1`

**Tip `arc/ln19` e94a0afd9**, 24 commits, linear. `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100. `arc/pd1` is not joined.
`wip/ln19` holds the same tree with two fixups unfolded; take `arc/ln19`.

**Gate** `--py --web --against f58f37ca1`: 31 of 32 green. `equals-main` is RED: 23 legs moved in `readout.log` alone. No decision, request or served value moved.

## Digests

| | base `f58f37ca1` | tip |
|---|---|---|
| estimator | `62b2e7a861cce7bc` | same |
| capo | `d8730584438dc31c` | same |
| capo-pobb | `7bc3cf75596d1fa6` | same |
| gepa | `aa05b5ee74a4e281` | same |
| levi | `0eb0879d8d40f6e3` | same |
| **potter** | `67bad9599bdd13c1` | **`ce7d01a33ef89198`** |
| potter's behaviour key | `b8313af81ec5d121` | `3934b78a6790bc0e` |
| `SERVED_CONTRACT` | `d179674de33bee83` | `0b9064b637e17f23` |
| landing key | `884bc0d7a2e351ac` | same (file unmoved) |

- **potter: st1 alone.** An offline run at st1's last commit on this base gives the tip's key. It voids potter's banked origins, as accepted.
- `SERVED_CONTRACT`: hb1's words for an L4 start's estimate.

## Moved legs (`readout.log` only; 87 more unmoved in full, 5 compared by derived files alone, unmoved, 2 new from gt1)

- **sp3 and ln19 link 3**, 9 L4 legs: `nested/potter/l4`, `potter/l4-{authored,forked-in-walk,forked-resumed,levers-reversed,pin,renamed-rows,replayed,seat-unreached}`. sp3's report lists the same count.
- **ln19 link 3**, 14 legs: `capo/dropped-replayed`, `controlled/{arm-capo,arm-gepa,lone}`, `controlled-bare/{arm-capo,arm-gepa}`, `controlled-refused/arm-gepa`, `potter/{arms-unread/arm-capo,arms-unread/arm-gepa,arrived,joined-needs-rows,joined-verdict,rebased,root-refused-alike/arm-capo}`. A replayed call's spend is now printed under its pass (`origin`, `bench`, `adopted`), where it read "outside every pass".
- **To accept at the landing:** link 3's 14 legs were not in the brief. They follow from the `walk.py` fix it asked for.

## Own links

1. `155f899` **yes, a seat subtracted its own calls twice.** Cap for 10 cells: a nested seat sent 5 abreast, now 10. A lone run sends 10 both ways; a bench phase beside a $0.40 set-aside sends 6 both ways. Fixed in `spend_book.py::fits`; three edge files re-pointed to `kind=`.
2. `867e281` hb1's lines stay, each a mechanism; the body says which. Every ceiling falls to the joined count.
3. `2ee7d41` the ledger script reads Python by syntax and drops comments in scripts. Three fields had stood read by prose only; each has a real reader, now named in `_READ_UNSEEN`. A replay names its role and arm. `STORE_KEPT` 3 → 6: about 0.9 GB per kept set on disk, and CI caches the store.
4. `aecc2ac` the ledger and the CHANGELOG. `e94a0af` generated files.

## LEAN

`package_lines` 110,868 → 110,995 (ceiling 111,070 → 110,995) · `ladder_edges` 7 · `piece_edges` 364 · `type_cycles` 0 · `test_lines` 16,941 · `test_facts` 230. The package grew by 127: hb1's 162, less st1, sp3, bc1 and link 1.

| net lines | package | tests | scripts | datasets | docs | webapp | generated | other |
|---|---|---|---|---|---|---|---|---|
| vs `f58f37ca1` | +127 | +33 | +103 | -371 | -4 | 0 | 0 | 0 |
| vs `origin/main` | -26 | -9,568 | +1,133 | +1,384 | +520 | +88 | -9,855 | +653 |

## Decided in the run

- Joined by cherry-pick, as ln18 did. dp1's `debug` is committed after `confirm`.
- sp3 on mc1 left an undefined name in `bench/line.py`; fixed inside sp3's commit.
- **Wipes:** none by this join; a home `f58f37ca1` wrote has the same landing key. Judged by the key, not by opening one.
- **Holdout:** `tests/journeys`, `scripts/gatehouse` and `gate.py` move by gt1 alone; `offline_run.py` by gt1 and st1's three `resolve_dataset` re-points.
- No paid call.

## Ledger

- **Closed:** `offline-run` says `ok` unbuilt, a journey re-reads logs, no clamped cap (R30); no leg proves a wait's close, no leg ends a graded walk with rows behind it (R16).
- **Filed:** a host's one spelling, a start's bound unsized (R16); the box log blocks a reset (R18); an outer round's spend refolds (R37, now PARTLY); datasets no member seats (R33); journeys in one process (R30).

## Symptoms

- `initialization/open_cycle.py:57`: the unpriced check asks an unsized `cell_bound`; it reads the price only, so harmless. Root R16.
- `datasets/justlogic/d234-held/README.md:10` calls 150 rows the ceiling "for any pass"; a seat's is 400 (bc1).
- sp3's report names `line.py::_bench_counted`, which does not exist; the row names `line_outlay`.
