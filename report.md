# ln24: storage, graders and the clean-up wave on checkpoint 13

Base `17b139f02`, tip `arc/ln24` at `76013c8b8`, 51 commits, cherry-picked. Joined: rs2, rg1, ev4, ld1, hp1, cl1, lg1 (every chain the brief names, at the sha it names).

## Gate
`--py --web --against 17b139f02`: 32 checks, 31 green. **`equals-main` is red, by intended moves only:**
- `potter/every-judge`: 101 of 767 requests, `harness.llm_calls`, `ledger.passes_graded` (rg1: an empty reply is graded and billed). No other shared leg moves a decision or a request.
- `readout.log` on nearly every leg, that line alone: a level printed as the server words it, `0.200` to `20%` (ev4).
- Legs, 5 new and 6 gone (lg1): `potter/upgraded`, `worse-arm` (capo, gepa) and `capped-after-arms` (gepa, levi) for `every-adoption` (capo, capo-pobb, gepa, levi) and `capped` (gepa, levi).

`--digests`: only `treatment:potter` moved, with potter's behaviour key `e6cc577f` to `8847581d` (ld1 took it to `f8a888ad`; the rest came with the join). The landing key moves (rg1, ld1, hp1, cl1).

## The brief's points
- **Look across.** (1) rg1 leaves `sample_measurement.py` alone, so both facts stand. (2) `_target_rows` applied: seven malformed golds refused at Start by row, a good bank passes. (3) A round reads the same from a checkpoint and cold (23 checkpoints). (4) A script over uncalled defs finds nothing dead at the tip (28 names, all validators, visitors and handlers, and one property only a test reads). No CHANGELOG line is said twice.
- **One edit each**, base then tip:
  1. One blank of 100 at the origin: halted; goes on. 60 blanks still stop as `unscoreable`.
  2. Seat with the gate held 6.5 s: `admission_gate_stuck`; admitted after 6.6 s. A person's launch is still refused.
  3. Held-out pass that scored nothing: exit 0; raises with its cause. Paused: exit 130.
  4. Refusals through pickle: `TypeError`; 13 types load back.
  5. Cold money book on a paid call: all 81 lines read under the gate; none.
  6. A host's display name was already answered with its tag at base; the remaining "no rate prices" sentence now names the host.
  7. and 8. `family.yaml` says 0.05; the roadmap has a row for #128.
- **ev4's "0 samples" was a real fault**, in v0.9.2 too, fixed as its own commit: a carried prompt's cells were filtered by the round that bought them.
- **cl1's `abreast`** did read the command log once a walk; a step now reads it once and hands it on (by reading and the legs, not timed).

## Hunks to look at
- `scripts/gatehouse/faults.py`: the `_asker.asks` row is gone with its function (rg1).
- `scripts/offline_run.py`: the leg changes of lg1, the skip presses of cl1. `.github/workflows/ci.yml`: the Windows checkout takes full history (lg1).
- `scripts/complexity_ledger.py`: `package_lines` 111706 to 112112, a reason a chain in the three `chore(generated)` bodies.
- Nine subjects run past 72 characters: eight as their chains wrote them, one mine. Not rewritten, since that needs a force-push.

## Net lines (added / removed)
| | against `17b139f02` | against `origin/main` |
|---|---|---|
| `promptpotter` | 1295 / 888 | 19684 / 18334 |
| `tests` | 0 / 0 | 1711 / 11378 |
| `webapp` | 124 / 68 | 5148 / 4562 |
| `docs` | 406 / 163 | 4727 / 14676 |
| `scripts` | 249 / 37 | 2240 / 860 |

Generated files are 358 / 67 of the first column. `test_lines` 16841 and `test_facts` 230, unmoved.

## Rows
- **Closed:** R01 all four; R15 the halt after the last arm; R16 the roots' price, the coupon reserve, the seat's result (not true), the rounds cap; R10 the skipped plugin; R18 both; R29 the hand-seated facts; R32 two (ev4); R35 the seed.
- **Filed, each with its re-test:** R10 (2), R16 (2), R28 (2), R29 (1), R32 (4), R35 (1), R37 (2). One is mine: under a strict gate, an origin whose only miss is out of form still halts, a blank included (R28, by reading).

## Symptoms
- rg1 reported that the keys of capo, capo-pobb and gepa moved on its base; on this one the same commits leave them still. Not explained; read it before those keys are relied on.
- Not run on Windows. lg1 asks for one timing of the full offline run on the desk.
