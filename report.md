# ln5 report: e2b, l1c, lv1b and lv1's link 3 are on ln3's tip

**Base** `71ad67f8a` (`origin/arc/ln3`). **Tip** `arc/ln5` = `47ed3e8a4`, four commits (`wip/ln5` holds the same tree). `origin/main` last committed Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** full gate green at commit 1 and at the tip but for `equals-main`, the red allowed. The waiting-send fact is green. No fact added, no wipe, no paid call. Nothing ran on Windows.

| commit | chain | `promptpotter/` | tests | `package_lines` | `test_lines` |
|---|---|---|---|---|---|
| `336b2a47a` | e2b | +944/-376 | +69/-58 | 115290 → 115855 | 17512 → 17523 |
| `946cb1cc2` | l1c | +52/-64 | 0 | → 115842 | same |
| `5619ed3c2` | lv1b | +20/-20 | 0 | same | same |
| `47ed3e8a4` | lv1 link 3 | +4/-0 (yaml) | 0 | same | same |

`test_facts` 239 throughout; `config_leaf_fields` 112 → 115 and `p_reads` 282 → 283 are e2b's. LEAN: the growth is e2b's own.

## Keys and `--digests`
| | base | commit 1 | commit 2 | tip (= commit 3) | `--digests` base → tip |
|---|---|---|---|---|---|
| landing | `c7c4c49dd6093142` | `7d21e0e7df0bb01e` | same | same | |
| served contract | `8a6cfb0dafb0743e` | `27fccae61481d725` | `e1bd6778f07c651d` | same | |
| capo | `d1d7f3123b0170b6` | `b20cdd1d5f980317` | same | `e612a9e68981d0d4` | `715296c3` → `61a48941` |
| capo-pobb | `36385e88039149ea` | `735095967765c8ef` | same | `6e52e4810a0e7c6c` | `a86e102a` → `6ab9dc1a` |
| gepa | `a726c90f16e7c772` | `ef6b4a64c29edab7` | same | `d9ff3a0798755544` | `e56aaffc` → `2a9c8b15` |
| levi | `9ca4237da1e309ef` | `dddadea446b19020` | same | `8b5d620acecfea1b` | `21783fb7` → `50b2ca48` |
| potter | `8787437d78b4d73b` | `0b82ef0c7107f223` | `6e45545e92961003` | `9c876fb144b076f9` | `0bd1333c` → `f48cb309` |
| estimator | `8d183ccd8def20d9` | `887cdb1195ddb085` | `ddfe7e26a7c9e17f` | same | same as the key |

At commits 1 and 2 the five built-in keys equal ln4's exactly. The estimator differs from ln4's only by the 84 request hashes r16m moved; at commit 1 they sit on e2b's requests, at commit 2 the corpus is the three-way union with no exception. Neither lv1b nor link 3 moves the landing key. **Every L4 seat is bought again** (lv1b).

## Conflicts
- `steps.py`: every step kept, then the one `e2:` step, re-keyed from `c7c4c49d`. `complexity_ledger.py`: measured. Ledger: each table row from the side that changed it; both sides changed R29, 6 + 2 = 8 rows, counted.
- `landing_key.json`, `behaviour_keys.json`, `served_contract.py`, `types.generated.ts`, `served-values.generated.ts`: regenerated.
- `estimator_corpus.json` **is generated**: `offline_run.py::behaviour_keys` writes the L4 leg's inner half, and the estimator key is its hash. Regenerated.
- **Defs both lines edited:** `STEPS`, `SERVED_CONTRACT`, `BASELINE`, no other. No two intents contradict.
- **One clean merge was wrong, fixed in commit 1:** the `e2:` step named re-bought seats through `_b1b_seats`, which looked for `kind: seat`; l4w1b's pins hold no `kind`, so it would have named none. It now reads `instrument`, which both shapes hold. Run on `l4-pin`'s five banked rows: five named.
- `test_landing_steps.py`: the setup's step key only.

## ln4's question
**Accepted, now refused.** `proven_text` took a rubric's name from a bare knob, and from an open one too (levi's descriptors). One check ahead of the bare return refuses both; no new helper.

## Moved legs (107 legs, 102 with a trace)
| commit | author | what |
|---|---|---|
| 1 | e2b | 93 equal once its renamed fields are normalised; the other nine are ln4's nine: `controlled/foreign`, and eight L4 legs by the crown's text hash |
| 2 | l1c | potter's legs, and the controlled arms sharing its harness; every other capo, capo-pobb, gepa and levi leg equal |
| 3 | lv1b | none, derived files included, against commit 2 rebuilt from its committed tree |
| 4 | link 3 | seven L4 legs, the outer's own `L1Critique` and `L1Generate` requests, which offer the levers; no decision |

## Link 3's levers, as served
| lever | schema | default |
|---|---|---|
| `paired_election.next_parent` | string: crowned, not_lost, leading | not_lost |
| `pobb.epsilon` | number, over 0.0, under 0.5 | 0.05 |
| `pobb.stops_on` | string: p_best, e_process, off | p_best |

`crown` re-tested here: its menu is not served, and an off-menu text is accepted. Filed under R33 (now 8 rows).

## Gate, `--py --web --against origin/arc/ln3`
- commit 1: `gate[parity+py+web]: 33 checks, 1 failed, 1 unchanged since green, 400.4s`
- tip: `gate[parity+py+web]: 33 checks, 1 failed, 12 unchanged since green, 349.0s`
- `--changed` at 2: red on a stale `served-values.generated.ts`, folded in, its re-run green. At 3: green.

## Symptoms
- `steps.py::_b1b_seats` says "cost unknown" for all five of `l4-pin`'s seats; it reads `result.cost_usd`, where l4w1b's step reads `step_tokens`. Suspected, not traced.
- `potter/l4-renamed-rows` files one raw `config_key`, so a build made before the estimator is regenerated reads as moved. Rebuild from the committed tree before comparing.
