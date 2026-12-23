# ln13: ln12, pl1 and lb1 joined on ln11, four links of its own

**Done.** Base `399ab565a`, tip `arc/ln13` = `b11d346ed`, 17 commits. `origin/main` last moved Fri Dec 18 12:00:05 2026 +0100.
The gate is red on `equals-main` alone, and every moved leg is attributed below.

**Owed to you**
1. The landing key moves (sr1's `SendWaiting`, `SendAdmitted`; lines of op1 and link c beside it): run data written before needs `land-data --reset`.
2. Banked origins of all five optimizers re-key, and inner cells on `label_match` and `em_match` are bought again (lb1).
3. Link b is filed, not built: neither leg is one arm of an existing leg.

| commit | what | `promptpotter/**.py` | tests |
|---|---|---|---|
| `5258cfb65` `fe0e2c5eb` `f798d97f0` `c4b53475a` `7a095da72` | sr1, lv2, of1, op1, ds2 | +486 -255 | +86 -7 |
| `a2d93b0a9` `c4856de92` `7577fee48` `b4b59f3c5` `7d086ecde` | ln12's links a to e | +9 -3 | +4 -2 |
| `9ae90e4d3` | pl1, one commit | +101 -76 | +6 -12 |
| `4f8ff2640` | lb1, one commit | +225 -88 | +17 -4 |
| `203e1c6f9` | a, a revised matcher replays a crown | +24 -12 | 0 |
| `708e180b1` | c, fork declined over cut arms: `ONLY_CUT` | +6 -4 | 0 |
| `7cd757b48` | d, `--config` with no `campaign` refused | +5 -3 | 0 |
| `d3d44a735` | b and e, ledger and CHANGELOG | 0 | 0 |
| `b11d346ed` | regenerated once, `BASELINE` | generated | 0 |

`fe72d4881` is left out as briefed. Facts added by ln13's own links: none.

## Re-tests
| link | before | after |
|---|---|---|
| a: `label_match` revision 2 to 3 alone, `ab` on the straight potter home | round 1 `crowned` read as `held` | IDENTICALLY, 5 rounds |
| a: the same on 49 potter leg homes | 11 identical | 45; the other 4 read the same without the fix and are no matcher's: two forks whose L1 prompt was edited, one home with no scored round 0, one missing block pack |
| d: seven config files | a missing section read as empty | refused by name; `campaign: {}` and a stated one load |
| c | every decline read `NO_LEVEL` | not shown by a leg; mypy and the refusal words only |

`resume` and `ab` ask the one `replay_verdict`. I ran `ab`, not a `resume`, on the revised matcher.

## Gate
`--py --web --against 399ab565a` at the tip: 32 checks, 31 green, `equals-main` red. of1's world 5 to 6 moves every leg, so I also compared builds:
- **Tip against the joined tree before my links (`4f8ff2640`): every leg UNMOVED.** Links a, c and d move nothing.
- **Joined tree against ln11 with of1 alone**, leaf by leaf, part ids set aside:

| moved | legs | chain |
|---|---|---|
| part ids in decisions and derived files | all optimizers | lb1 |
| requests: the "scorer reads" sentence | potter's | lb1 |
| requests: "empty: leave the anchor empty", `optimizer_facts` on overrides | potter's, controlled (potter's requests in the shared home) | pl1 link 2 |
| `seen_rows` 0 to 4 at the fork's round 0 | `l4-forked-in-walk`, `l4-forked-resumed` | pl1 link 3 |
| outer requests (task text, transcript lines), offered override axes | L4 legs | op1, lv2, ln12 link b |
| reasoning count in `step_tokens` | L4 legs | ln12 link a |
| `backend_cells`, verify level, tokens and spend read off them | `l4-authored`, `l4-pin`, `l4-levers-reversed` | sr1 link 2 |
| `ruler.own.campaign` | L4 legs | sr1 link 1 |
| served feed rows | `capped-graded` | sr1 link 4 |
| `passes_graded` reserve, one bench row, spend, `backend_cells` | `capped-unmeasured`, `arms-unread/arm-potter` (reserve alone) | sr1 link 5 |

No winner, arm or election moved. The rows are matched to the reports' named moves; no chain was rebuilt alone but of1. pl1's `config_key` in `l4-renamed-rows` I did not single out.

## Digests
| | `399ab565a` | tip |
|---|---|---|
| treatment capo | `d81a038ff6f2f406` | `aabe4ea79a238f38` |
| treatment capo-pobb | `9865efced1bcd04e` | `04b6004c2f724917` |
| treatment gepa | `85efc2bdc747dc8c` | `663d09409082478e` |
| treatment levi | `e2fce6bc6ac7aa8d` | `af8b90daf6f13e6c` |
| treatment potter | `e6e1fea6b28eb56d` | `52bca19019eb7309` |
| estimator | `00484e8f5b619349` | `543b0d8f040ee5fe` |
| landing key | `01e9881910a6aef2` | `54dac3c84a48c3c9` |
| `SERVED_CONTRACT` | `6ea9b29e97b749a7` | `caf2be3592984306` |

## Net lines
| | against `399ab565a` | against `origin/main` |
|---|---|---|
| `promptpotter/` | +875 -454 | +14410 -14679 |
| `tests/` | +111 -23 | +1091 -10821 |
| `webapp/` | +705 -705 | +4348 -3913 |
| `scripts/` | +140 -89 | +1456 -606 |
| `research/` | +715 -75 | +2354 -289 |
| `docs/` | +91 -153 | +3969 -14026 |

`package_lines` 110100 to 110515, `test_lines` 16691 to 16779, `test_facts` 227 to 228 (of1's), each raised in `BASELINE` with its reason. LEAN missed: my links add 16 package lines, the joins the rest.

## Decided in-run
- a: `RoundWinner.pairings` reads the roles the round filed under the evaluator its rows now carry. In the shared `over_reference` it broke two rules tables, so it sits one def up. No reader of two shapes.
- `is_electable` is pl1's `leaves_reading` with lv2's one rule. R35 (ln11) stands beside R36 (op1).
- Holdout: my links touch none of it; every hunk is a joined chain's own.
- Commits end with the co-author line `common.md` gives. `wip/ln13` is a trail of snapshots, not the arc's history.

## Rows
- **Closed:** what the joined reports list; ln11's unfiled `--config` symptom; pl1's `NO_LEVEL` symptom; lb1's re-grade row. **Filed:** pl1's two legs, inside R29 with their re-tests. No root renumbered.
- **Roadmap:** no line of mine; pl1's own strike came with its join. **CHANGELOG:** five lines under Fixed.
- **Not run:** Windows.
