[3a TAKEN: 6 cold builds (4-6 loaded), 0 of 90 legs moved in 5 of 5 pairs] [3b r15b TAKEN: `a9203c8a1`×2 unmoved; vs `8baa95678` `nested/potter/l4` readout.log moved, read by each tree's own reader] [3b r30f TAKEN: `20b1bdf9a`×2 unmoved; vs `ffcb2e14a` the same] [first moved entry TAKEN: none in 3a; 3b's `Initialized … cycle=cycle_<12 hex>`] [fix NOT TAKEN: 3d, nothing moved in one tree] [`:2398` comment TAKEN: corrected, link 3] [link 4 TAKEN: built under 3d (D1)] [tip `--against` TAKEN: twice, 84 of 84 `UNMOVED; derived UNMOVED`, identical] [`seed-1` `locked_at` TAKEN: straight 0, `seed-1` 12]

# r30g report

Base `838b8db73` (`origin/main` last commit Sat Dec 12 01:54 2026 +0100). Arc `arc/r30g` = `643a2293e`, four commits. Box: cloud Linux, 4 cores.

| link | commit | scripts/ | docs/ |
|---|---|---|---|
| 1 | `36edd88c0` | +34 −16 | +1 −1 |
| 2 | `894abaeef` | +86 −15 | 0 |
| 3 | `821b8dbc2` | +2 −2 | +14 −1 |
| 4 | `643a2293e` | +4 −12 | +1 −2 |

`promptpotter/`, `tests/`, `webapp/`, `examples/`, `offline_world.py`: no change; `test_lines` and `test_facts` stay where they were. No fact added, no test deleted, no `BASELINE` edit.

**Link 1.** Probes: `DERIVED_VALUES` in 0 → 2 files; `canonical_lines` 0 → 0; `SEEDED` 4 → 4. 90 `derived.json`, 90 `derived-values.json.gz`. Full generation: 452 224 → 457 040 KB (`du -s`); potter's values file 91 390 B. `--against 838b8db73`: 84 legs `UNMOVED; derived UNMOVED`.
**Link 2.** Probe 0 → 3. The trial printed the file, both counts and both entries; `values disagree with the digest (this tree)`; `(this tree kept no values)` / `(the base kept no values)`.
**Link 3.** 3d. Under 3a, `waiting —` read 0 and `calls outside every phase` read 1 (`potter/capped`) in every build. The sightings were each landing's own move: the L4 outer's root cycle id is content-addressed (`initialization/mint.py::root_cycle_id_of`), and the readout prints it cut to 12 characters (`views/render/ansi.py::_render_init_exit`), where no label covers it. This tree's reader refuses those homes (`basis.chain.declared`, an inner ledger), so each was read by its own tree's `derived`, with `stable_hash` set to the identity. The values re-hash to the filed digests.
**Link 4.** `--derived` lines → none; `selection.py` 2 → 0; `--help | grep -c derived` 3 → 0.

**Keys.** `--digests` are equal at base and tip, and `behaviour_keys.json` is unchanged. The store key moved at links 1 and 3, and every entry rebuilt cold. No decision, request or derived digest moved.
**Gate.** `--py --web --against 838b8db73`: 32 checks green. The tip's entries were removed and `--only offline-run,equals-main` run again: green, with the same 84 lines. No wipe.
**Decided in-run.** The link commits sit on `arc/r30g` as a clean chain. `wip/r30g` merges each one beside the wip saves, so no push was a force-push.

## CHANGELOG line
- `gate.py --against` now always checks the files a run derives and names the first entry that moved; `--derived` is gone.

## Rows closed or reworded
Under 3d the R30 row stays, reworded:
- **`equals-main`'s derived verdict waits on the desk's clean read** (r30g, 12-16): `--derived` is gone, each leg files its derived values (`last_green.py::DERIVED_VALUES`), and a moved file prints its first moved entry (`gatehouse/offline_legs.py::moved_entries`). Six cold builds on cloud Linux (three loaded) moved nothing. r15b's and r30f's sightings, replayed, were each landing's own move: `nested/potter/l4` `readout.log`'s `Initialized … cycle=cycle_<12 hex>`, a content-addressed id (`initialization/mint.py::root_cycle_id_of`) ([`gate-readings.md`](../operations/gate-readings.md)). **Re-test:** the desk's `gate.py --against <base>` twice, the tip's entries removed between, reads every leg `derived UNMOVED`.

## Rows to file
Under R30:
- **The readout prints a root cycle id that `Canon` leaves unlabelled** (r30g, 12-16): `views/render/ansi.py::_render_init_exit` prints `cycle_id[:12]`. A landing that moves the L4 outer's origin or measured knobs therefore reads `derived MOVED readout.log` on `nested/potter/l4` and `potter/l4-pin`. Root: undecided. Either the canon labels an id by its cut, or the landing's brief names the move. **Re-test:** a landing that moves only a behaviour key reads `derived UNMOVED`, or its brief names this entry.

## Symptoms
- `scripts/offline_run.py:1061` (`BehaviourTrace` docstring): it says campaign and cycle ids "are minted at random". A root cycle's id is content-addressed (`mint.py:95-97`).
- `promptpotter/application/views/render/ansi.py:68`: `cycle={v.cycle_id[:12]}` escapes `Canon`. Suspected root: the canon, or the line itself.

## equals-main block (both runs, byte-identical once sorted, 84 lines)
Every line reads `<leg>: against 838b8db73: UNMOVED; derived UNMOVED`, for example `capo/diverged`, `capo/every-adoption`, `capo/pressed`, `potter/authored-arm`, `potter/l4-authored`.

```
capo-pobb/a-a: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/every-adoption: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/pressed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/pressed: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/skipped-resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/skipped: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb/warm: against 838b8db73: UNMOVED; derived UNMOVED
capo-pobb: against 838b8db73: UNMOVED; derived UNMOVED
capo/diverged: against 838b8db73: UNMOVED; derived UNMOVED
capo/every-adoption: against 838b8db73: UNMOVED; derived UNMOVED
capo/pressed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo/pressed: against 838b8db73: UNMOVED; derived UNMOVED
capo/replicated-unread: against 838b8db73: UNMOVED; derived UNMOVED
capo/replicated: against 838b8db73: UNMOVED; derived UNMOVED
capo/resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo/seed-1: against 838b8db73: UNMOVED; derived UNMOVED
capo/skipped-resumed: against 838b8db73: UNMOVED; derived UNMOVED
capo/skipped: against 838b8db73: UNMOVED; derived UNMOVED
capo/unhealed: against 838b8db73: UNMOVED; derived UNMOVED
capo/warm: against 838b8db73: UNMOVED; derived UNMOVED
capo: against 838b8db73: UNMOVED; derived UNMOVED
controlled-bare/arm-capo: against 838b8db73: UNMOVED; derived UNMOVED
controlled-bare/arm-gepa: against 838b8db73: UNMOVED; derived UNMOVED
controlled-bare/arm-potter: against 838b8db73: UNMOVED; derived UNMOVED
controlled-refused/arm-gepa: against 838b8db73: UNMOVED; derived UNMOVED
controlled-refused/arm-potter: against 838b8db73: UNMOVED; derived UNMOVED
controlled/arm-capo: against 838b8db73: UNMOVED; derived UNMOVED
controlled/arm-gepa: against 838b8db73: UNMOVED; derived UNMOVED
controlled/arm-potter: against 838b8db73: UNMOVED; derived UNMOVED
controlled/foreign: against 838b8db73: UNMOVED; derived UNMOVED
controlled/lone: against 838b8db73: UNMOVED; derived UNMOVED
gepa/capped: against 838b8db73: UNMOVED; derived UNMOVED
gepa/every-adoption: against 838b8db73: UNMOVED; derived UNMOVED
gepa/pressed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
gepa/pressed: against 838b8db73: UNMOVED; derived UNMOVED
gepa/resumed: against 838b8db73: UNMOVED; derived UNMOVED
gepa/skipped-resumed: against 838b8db73: UNMOVED; derived UNMOVED
gepa/skipped: against 838b8db73: UNMOVED; derived UNMOVED
gepa/unhealed: against 838b8db73: UNMOVED; derived UNMOVED
gepa/warm: against 838b8db73: UNMOVED; derived UNMOVED
gepa: against 838b8db73: UNMOVED; derived UNMOVED
levi/capped: against 838b8db73: UNMOVED; derived UNMOVED
levi/every-adoption: against 838b8db73: UNMOVED; derived UNMOVED
levi/pressed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
levi/pressed: against 838b8db73: UNMOVED; derived UNMOVED
levi/resumed: against 838b8db73: UNMOVED; derived UNMOVED
levi/skipped-resumed: against 838b8db73: UNMOVED; derived UNMOVED
levi/skipped: against 838b8db73: UNMOVED; derived UNMOVED
levi/unhealed: against 838b8db73: UNMOVED; derived UNMOVED
levi/warm: against 838b8db73: UNMOVED; derived UNMOVED
levi: against 838b8db73: UNMOVED; derived UNMOVED
nested/potter/l4: against 838b8db73: UNMOVED; derived UNMOVED
nested/potter: against 838b8db73: UNMOVED; derived UNMOVED
potter/arrived: against 838b8db73: UNMOVED; derived UNMOVED
potter/authored-arm: against 838b8db73: UNMOVED; derived UNMOVED
potter/banked-arms: against 838b8db73: UNMOVED; derived UNMOVED
potter/bench-paused: against 838b8db73: UNMOVED; derived UNMOVED
potter/bench-refused: against 838b8db73: UNMOVED; derived UNMOVED
potter/capped: against 838b8db73: UNMOVED; derived UNMOVED
potter/criteria: against 838b8db73: UNMOVED; derived UNMOVED
potter/crossed-l2: against 838b8db73: UNMOVED; derived UNMOVED
potter/crossed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
potter/crossed: against 838b8db73: UNMOVED; derived UNMOVED
potter/every-adoption: against 838b8db73: UNMOVED; derived UNMOVED
potter/forked-origins: against 838b8db73: UNMOVED; derived UNMOVED
potter/gate-lost: against 838b8db73: UNMOVED; derived UNMOVED
potter/healed-cut: against 838b8db73: UNMOVED; derived UNMOVED
potter/healed: against 838b8db73: UNMOVED; derived UNMOVED
potter/l4-authored: against 838b8db73: UNMOVED; derived UNMOVED
potter/l4-pin: against 838b8db73: UNMOVED; derived UNMOVED
potter/pressed-resumed: against 838b8db73: UNMOVED; derived UNMOVED
potter/pressed: against 838b8db73: UNMOVED; derived UNMOVED
potter/rebased: against 838b8db73: UNMOVED; derived UNMOVED
potter/resumed-edited: against 838b8db73: UNMOVED; derived UNMOVED
potter/resumed: against 838b8db73: UNMOVED; derived UNMOVED
potter/skipped-resumed: against 838b8db73: UNMOVED; derived UNMOVED
potter/skipped: against 838b8db73: UNMOVED; derived UNMOVED
potter/stepped: against 838b8db73: UNMOVED; derived UNMOVED
potter/unhealed: against 838b8db73: UNMOVED; derived UNMOVED
potter/unpriced: against 838b8db73: UNMOVED; derived UNMOVED
potter/warm: against 838b8db73: UNMOVED; derived UNMOVED
potter/web-priced: against 838b8db73: UNMOVED; derived UNMOVED
potter: against 838b8db73: UNMOVED; derived UNMOVED
```
