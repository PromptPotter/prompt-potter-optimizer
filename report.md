# ln22: seven chains joined on checkpoint 11, ready to land

Tip `arc/ln22` = `b4a9d5fb0`, base `64dd81841`. Gate `--py --web --against 64dd81841`: **31 of 32 green; `equals-main` is red by the intended moves below, nothing else.**

| step | commit | what |
|---|---|---|
| 1 | `94a5c5f3a` | `8c9e1af96` folded into `cce88d720`; tree `209c8d4fb` before and after |
| 2 | `12a896a5f` .. `1b64f22cb` | gt2's five commits; conflicts in the ledger alone (each side's closed rows dropped). No call had to be re-pointed |
| 3, 4 | `a8f92faf6` | roadmap (line 53's fact, #100 and #102 off), ledger, CHANGELOG |
| 5 | `b4a9d5fb0` | generated files, keys, `BASELINE` |

`wip/ln22` holds step 5 without the last regenerated file (`served-values.generated.ts`): I folded it in after that push, and force-pushes are not allowed. **Take `arc/ln22`.**

## Moves
- **Decisions and requests:** 110 traces compared, 58 equal as filed. I took ev3's new field `paired_on` out of both sides and compared again: 108 equal. The two left are mo1's pair, `potter/crossed` and `crossed-resumed`: the reserve goes $0.019284 to $0.09642 (tokens 124552 to 601000), and with it "spend $X of $Y" in their 9 requests.
- **New legs:** `potter/limits-moved`, `potter/l4-mixed` (gt2). They ran in the green offline run and journeys.
- **Derived files, by field:** `bench.evaluator_id`, `criterion_reads`, table headings: ev3 · the ray's shared-order line, `reading.end`, the notices' wording: wr2 · `resolved_params.steps` gone: wr1 · `fork.issued_by` to `fork.layer`: nt1 · new `folds.*.levels` in `potter/crossed`: gt2. Attributed by field from ln21's table; legs were not rebuilt chain by chain.
- **Digests:** each equals ln21's tip, so gt2, the ledger commit and the generated files move none. estimator, levi: the base's. capo `e87caabfbf917754`, capo-pobb `4750a00f48dd7052`, gepa `139eef1ec3b0c409`, potter `9f7272e8c138ccfa`: the accepted re-key. The landing key is ln21's.
- **Run data is reset by this landing** (landing key moved). Nothing was wiped here. ln21 tested the refusal and `--reset`; I did not repeat it.

## Size
`package_lines` 110992 to 111188 (+196), `test_lines` 16935 to 16825, `test_facts` 230. Ceilings lowered: `test_lines`, `test_files` 86, `p_reads` 285, `piece_edges` 363.
Dead code: I counted each definition's readers at base and tip. The join left none without a reader, so nothing was cut.

| net lines against | package | webapp | web tests | generated | tests | scripts | docs | all |
|---|---|---|---|---|---|---|---|---|
| `64dd81841` | +201 | +4 | -2 | +118 | -112 | +29 | -227 | +59 |
| `origin/main` | +425 | +94 | -2 | -9735 | -9683 | +1168 | -181 | -15596 |

(Package includes yaml and md; "all" also counts files outside these columns.)

## Ledger
- Filed: R16 "Potter's prompt words the money set aside as spent" (`panels.py::_r_budget_state`). Re-stated: R01 "A refusal past START is worded twice". R30's Windows row stays: `hung_leg.py` (on `out/gt2-report`) is still to be run on Windows.
- R32 is at 3 rows, R16 at 3, R29 and R30 at 1.

## Decided in-run
- One rename in wr2's code: `candidate.py::_cell_terms` is `_cell_reads`. The old name matched R32's retired-name probe and raised it from 3 to 6.
- CHANGELOG leaves out three chain changes: their old behaviour was not in v0.9.2, or I could not show it was, or a user could not see it (unwritten prompts' price, the stopped-origin reserve, the ruler's double rows).

## Symptoms, unfixed
- No reader at base or tip: `archive_maintenance.py:32 workspace_trees`, `opt_search_point.py:248 render_target`.
- `OpenedCell.tsx:148` chip overflow (wr1); `views/render/answers.py:233` words "unpriced" by hand (wr2).
- R21's heading says `dict[str, Any]` 606/125 and 85 nested bags; the base reads 461/122 and 92, the tip 461/122 and 93.
