# ln1 report: lv1's link 1 is on the landing tip

**Base** `c276e84c6` (`origin/land/r19d`). **Tip** `arc/ln1` = `0ac7a0245`, one commit. `origin/main` last committed Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** proof green but for the one red the brief allows. One finding: all five behaviour keys moved, not potter's alone.

## Steps
| step | result |
|---|---|
| 1 `Step` | base's tail key was still `b4a64a69a794c846`; `landing_key.json` regenerates to `2a71371244721ad2`, lv1's own value, so its to-key needed no re-point. `step-homes` green |
| 2 `behaviour_keys.json` | regenerated; all five moved (below). The second run, inside the full gate, is green, so the file is a fixpoint |
| 3 generated files, `BASELINE` | `build_specs.py` leaves every file unchanged; `package_lines` 114674 → 114854 (measured), no other row moved |
| 4 lander hunks | `roadmap.md`'s two `outer_levers` cites, and its measuring-loop line; one CHANGELOG line; seven ledger rows |

## Behaviour keys
| built-in | base | tip |
|---|---|---|
| capo | `850020fe213f9eb3` | `d1d7f3123b0170b6` |
| capo-pobb | `bb63616ddba9a6c3` | `36385e88039149ea` |
| gepa | `312d480032658046` | `a726c90f16e7c772` |
| levi | `731b835688512e6e` | `9ca4237da1e309ef` |
| potter | `0fc16ca55c057e81` | `8787437d78b4d73b` |

**Finding: `application/optimizer_contract.py` moved the other four.** lv1 moves `lever_schemas`, `resolved_levers` and
`lever_refusals` from `LlmNode` to `NodeMember` there. r19d keys that file whole for every built-in, because their
members read it as a module object (r19d report, Symptoms 5).
- **Measured** on the tip's own traces: with that one file read at base, all four equal the base's keys exactly; with every
  other moved file outside potter's package read at base, all four stay at the tip's values. No decision or request moved.
- **Cost:** any later edit to a statement of that file re-keys all five again. The CHANGELOG already says every built-in's
  key changes once with this release, so I added no line.

## Conflicts (two)
| file | resolution |
|---|---|
| `assets/behaviour_keys.json` | regenerated; neither side kept |
| `scripts/complexity_ledger.py`, `package_lines` | 114674 against 114856 → measured, 114854 |

The two sides disagreed on no meaning.

## Digests (`--digests`)
Estimator equal, `0eaf045f5b3b9f0f`. All five treatments moved, as lv1 named: capo `370e81dc` → `715296c3`, capo-pobb
`4a04859a` → `a86e102a`, gepa `6b3c5709` → `e56aaffc`, levi `6564dd6d` → `21783fb7`, potter `644dfbd5` → `0bd1333c`.

## Gate, `--py --web --against c276e84c6`
`equals-main`: 107 legs, none moved. The one red is `journeys` (1 failed, 56 passed):
```
FAILED tests/journeys/test_served_leg.py::test_a_waiting_send_names_holds_that_were_open
gate[parity+py+web]: 33 checks, 1 failed, 2 unchanged since green, 451.3s
```

## Decided in-run
- lv1's rows had no root heading, so the ledger gains **R33 · What an outer run varies is a lever its manifest row
  declares**, with a table line and the seven rows. Re-file them if you want them under R10 or R19.
- I wrote the rows' **Re-test** lines, which lv1's report did not carry, and ran only the `checkin` one (count 1).
- `promptpotter/`, `tests/`, `webapp/` against base: 270 insertions(+), 87 deletions(-). No test, holdout file or wipe.
