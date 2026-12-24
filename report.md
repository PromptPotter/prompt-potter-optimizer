# ln21: STOPPED at the key rule. `arc/ln21` is not pushed

Six chains and own links 1 and 2 are on `wip/ln21` = `f8de4a29a` (base `64dd81841`). Four treatment digests moved, and not by a rename alone: **ev3 rewrote solver and race definitions the keys hash.** The brief says to stop there.

**Your call:** accept ev3's re-key, or send it back. For accepting: on 110 legs no decision or request moves, except the new filed field `paired_on` and mo1's allowed `potter/crossed` pair. Against: capo, capo-pobb, gepa and potter are re-keyed, so what is banked under those treatments is not reused.

## Digests (`offline_run.py --digests`)
| | base | tip | moved by |
|---|---|---|---|
| estimator | `62b2e7a861cce7bc` | same | |
| levi | `0eb0879d8d40f6e3` | same | (control: it holds the module rename) |
| capo | `d8730584438dc31c` | `e87caabfbf917754` | A, B, C, D |
| capo-pobb | `7bc3cf75596d1fa6` | `4750a00f48dd7052` | B (not `PoBBCheck`), C, D, and `paired_on` in its trace |
| gepa | `aa05b5ee74a4e281` | `139eef1ec3b0c409` | A, B, C |
| potter | `852d64061d3a5ea7` | `9f7272e8c138ccfa` | A, B, C, D, E, and `paired_on` in its trace |
| landing key | `a53c76ef9a037be4` | `b3023e5f5eb739c7` | below |

- **A, solver** (ev3 `f02c72245`): `rasch.py::p_best_shares` with `_field_read` (its one-entry cache is gone).
- **B, race** (ev3 `f02c72245`): `race.py::PoBBCheck`, `PoBBStop`, `EliminationCut` (one fit a look; `paired_on`).
- **C, what the race reads** (ev3 `13192412b`): `scoring.py::CellSheet` (`held`, `column`).
- **D** (`optimizer_contract.py::Calls`): `isinstance(member, LlmNode)` for `kind is NodeKind.LLM`. nt1 `c445a6db2` and wr1 `cce88d720` both touch the file; which one was not split.
- **E, potter only**: `paired.py::flipped_keys` group (ev3 `13192412b`), `escalation.py::rebase_request` and `fork.py::ForkSpec` (nt1 `6a5040e29`), `arm_reading.py::ArmSamples` (wr2 `c62d49226`), the changed definitions of `pipeline_schema.py` (wr2/wr1/own link 2, taken as one).
- Method: each changed definition taken out alone, key code re-hashed; the emulation reproduces every base and tip behaviour key exactly. With base behaviour keys the tip prints all base treatments, so nothing else moves them. `nt1`'s rename `descriptors.py` -> `round_values.py` moves none.
- Not isolated: potter's `round.py::Round` (cannot be taken out without `ScoreboardRankKey`).

**Landing key**, measured at each of the 32 commits (by commit, not by file): `6a5040e29` nt1 `fork.layer`; `4fd7a2940` nt1 address grammar (17 commands, `draft`); `e22c00fa4` ev2 `closed_labels`; `f02c72245` ev3 `paired_on`; `5bc56f377` wr2 `InitClosed.origin_fitness`; `4ebde28c3` and `cce88d720` wr1 the held draft and `resolve-origin`.

## Run data
A root the base wrote (scratch copy) is refused: reads exit 1 naming `land-data`; `land-data` exits 3, writes nothing, names the ledger (`closed_labels: Field required`) and `land-data --reset`. `--reset` drops 27 run files and lands; the money book, rates, cells and banks stay byte-equal. That root holds no account, key or grant file, so keeping those was not exercised.

## Own links
1. `6786c7454`: `_cell_bounds` prices written and unwritten prompts once; `start_cost` and `_seat_usd` both read it.
2. `f8de4a29a`: `user_added` reads the declared models, not the filtered ones; the lock says a fork cannot reopen an axis.
3. Ledger and CHANGELOG: **not done** (stopped first).

## Gate (`--py --web --against 64dd81841`, at `f8de4a29a`)
28 of 32 green. Red: `offline-run` (would rewrite `behaviour_keys.json`), `served-values` (stale), `surface-ledger` (`package_lines` 111188 against 110992), `equals-main` (intended moves). The generated files are on `wip/ln21` as `53d563b82`, on top of `f8de4a29a`, so nothing is lost: that is not an acceptance of the keys. The ceiling is not raised, and the gate was not run again.

**Moved legs** (117 compared, 116 moved in derived files): ev3 `criterion_reads`, `evaluator_id`; wr1 `resolved_params.steps[]` gone from `dashboard.json`; wr2 `reading.end` null -> `halted` (8), ray wording (109), the "already run" warning (9); nt1 `issued_by` -> `layer` (6); mo1 the crossed pair; `readout.log` ev3 + wr2.

## Left, if you accept
1. Own link 3. Ledger: mo1's `panels.py:1013` row under R16; R32 heading 9 -> 6 rows; restate R01's "Host's refusal" row; R24 names wr1 and wr2.
2. Check the generated files are current; raise `package_lines` with its reasons.
3. Fold `8c9e1af96` into `cce88d720`, run the full gate again, push `arc/ln21`.

## Net lines (added - deleted, `f8de4a29a`)
| against | package | webapp | web tests, generated | tests | scripts | docs | other |
|---|---|---|---|---|---|---|---|
| `64dd81841` | +196 | +4 | -15 | -10 | -2 | -158 | +77 |
| `origin/main` `60157bdea` | +167 | +89 | +284 | -9581 | +1137 | +374 | -8033 |

## Symptoms, unfixed
`OpenedCell.tsx:148` chip overflow (wr1); `views/render/answers.py:233` words "unpriced" by hand (wr2).
