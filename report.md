# rc1: a cut compares arms on the same rows, and the prompt they must beat is one of them

Base `7aa05bc98`, tip `36c3e13eb` (`arc/rc1`). All four links are closed. No paid call, no holdout hunk.

| Link | Commit | `promptpotter/` | tests | `test_lines` / `test_facts` |
|---|---|---|---|---|
| 1 adopted in the field | `3959151eb` | +70 / -79 | 0 | 16,635 / 225, unchanged |
| 2 the block | `b07aa7b1b` | +12 / -7 | 0 | unchanged |
| 3 shipped values, roadmap, ledger | `36c3e13eb` | +10 / -6 | +1 / -1 | unchanged |
| 4 a cut arm never leads | none | - | - | nothing left in potter |

**LEAN:** `promptpotter tests webapp` +121 / -121. Facts added: 0. Link 4: potter's election, its re-election and the fork's pick each ask `is_leader_eligible`.

**No row more (link 1).** On potter's straight offline run the adopted reads 20 cells a round before and after. The run's cells go 340 (base), 275 (link 1), 310 (tip).
With the bar in the field, all three arms of rounds 2 and 3 are now cut: those rounds hold with no leader, where the base had one.

**Speed.** Scratch probe, not committed: fixed latency per cell, full press, ceiling 16, 3 variants. Raced rounds, base -> tip, one run each:

| draw (block) | wall clock, s | mean calls abreast |
|---|---|---|
| 120 (12) | 10.7, 13.5, 10.3 -> 7.7, 3.5, 5.6 | 8.0 -> 12.1 |
| 40 (6) | 4.5, 5.0, 3.8, 4.8 -> 3.4, 1.8, 2.1, 3.6 | 8.1 -> 11.7 |
| 20 (6) | 4.4, 4.2, 4.2, 5.7 -> 3.8, 2.7, 3.2, 4.6 | 8.7 -> 11.7 |

All 11 are shorter. Part of that is fewer cells in some rounds; time per cell also fell in all 11.

**Gate** `--py --web --against 7aa05bc98`: green but `equals-main`, whose moves are the change.
- Link 1 and link 3 move potter's own, `nested` and `controlled` legs. Link 3 alone moves `nested/potter/l4`, `arms-unread/arm-capo`, `l4-forked-*` and `l4-renamed-rows`.
- Link 2 moves none (the block is read under `batch` alone).
- Every leg of capo, capo-pobb, gepa and levi is UNMOVED. `controlled/arm-capo` and `arm-gepa` move beside potter's arm.

**Keys**
- Estimator `bc78d280f982301b` and levi: unmoved.
- potter: behaviour `700d4059bf582230` -> `04dd45135535a270`, treatment `864a79c60ffa7445` -> `1c2ef1b74adba395`.
- **capo, gepa and capo-pobb move too, by link 1**, though their legs do not: the key hashes `race.py`'s class text (`Test.races_adopted`, `cuts_on`'s words). The brief accepts capo-pobb's; **capo's and gepa's it does not name**, and any edit of `cuts_on`'s text causes them.
  Behaviour now: capo `8c5b210f10656fb6`, gepa `47c2e825e8e20be1`, capo-pobb `48029b1bf2742c68`. Origins banked under the old keys are void.

**Decided in-run**
- `epsilon_floor` is 0.02 too: a floor above ε is refused as inverted.
- capo-pobb pins ε and floor 0.05; the L4 family pins floor 0.05. Both inherited potter's values.
- The adopted races only where its selector reads it on the whole draw. capo-pobb's round-1 origin (one block) stays out, so it buys no more.
- `AdaptiveQueue.drawn` states a tenth only: `elimination_n_min` does not reach it, and nothing reads potter's block there.
- One rule fact read ε off the manifest and failed at 0.02; its setup now states 0.05. The assertion is unchanged.

## Rows closed
R35, filed as DONE beside R32: **a cut compares arms on the same rows, and the prompt they must beat is one of them**.

## Rows to file
Filed under R32: **The race reads a graded score on no scale of its own** (`fit_rasch`).
Not filed, for R29 (a scenario, so not mine to add):
- **No leg runs a rolling race** (rc1, 12-23): `offline_run.py::ARRIVAL` lays `read_order: arrival` over the shipped `dispatch`, which is now `batch`, so `rolling` and `per_round` are kept knobs no leg walks. `test_arrival_order_resumes_reading_first_every_row_the_run_filed` passes, on a batch race.
  Root: a leg states the knobs its subject needs. **Re-test:** `ARRIVAL` lays `dispatch: rolling`, `shape: per_round`.

## Symptoms
- `optimizers/capo/members.py:292`: `PopulationSelector.rank` ranks every electable arm, and capo-pobb's race does not disqualify a cut one, so a cut arm may be crowned on its few rows. Read in the code, not seen on a leg. Suspected root: R34 (one rule says which arm is eligible).
