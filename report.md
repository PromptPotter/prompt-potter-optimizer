# r14c report

[base `aa01e669475b` TAKEN; main Dec 12 01:54] [census TAKEN: holders as briefed (7, 8, 3, 9); key `fe2f576b` = last enters; WAITS-ON, NOT LANDED true] [RUNS BESIDE TAKEN: r14b in BASE; r16c/r24h/r16g no branch; r21b vs `scn/h21b`: `steps.py` tail only] [step TAKEN: `88d7a519` 4 raw translations (cells 2,4,2,2), none dropped; raw beside fold 14=14; export half null→`{no_carried_cell,14}`; other homes untouched] [Proof A TAKEN: (a) unmeasured_delta/None→UnreadAbility 14; (b),(c) unchanged readings; (d) prior_dominated/None→UnreadAbility 14; (e) cold_ruler/None→None/None] [Proof B TAKEN, h16d reproduced] [probes TAKEN: `NO_CARRIED_CELL` 0→5, `def caveat` 1→0, `class UnreadAbility` 0→1] [L TAKEN `fe2f576b`→`35b7fead`: five KINDS rows, `tables.record`, `reports.promptpotter`] [SERVED_CONTRACT TAKEN `127a734f`→`c68b658a`] [behaviour TAKEN: potter `ec44fdcb`→`44903bfc`; estimator UNMOVED, so L4 instrument ids UNMOVED; others unmoved] [`--digests` TAKEN: `treatment:potter` `914f9529`→`9cfb640a`, others equal] [`--against` TAKEN: offline-run ok; equals-main FAIL on allowed moves only: 97 legs, 13 UNMOVED, (i) 8, (ii) 24, (iii) 58, none unexplained, no `holds.withheld` False] [`--web` TAKEN green; `--changed` 27 green]

| Proof B | base | tip |
|---|---|---|
| round-1 confounds | absent | "None of the parent's 14 scored samples carries a difficulty rating yet." |
| close-0 level | null | `{no_carried_cell, 14}` |
| `series_reason` | unread_round | no_carried_cell |
| `hold_withheld` | prior_dominated | same |
| evidence ability | None | `{no_carried_cell, 14}` |
| transcript | "θ: no scored cell" | "θ withheld: No θ: none of its samples is rated yet" |
| readout | `---` | `unrated`; `θ hold withheld: … [prior_dominated]` in block and stop's list |
| hard-samples frontier | — | UnreadAbility 14, no pick scores |

**(i) raw legs:** `controlled/foreign`, `potter/crossed`, `crossed-l2`, `crossed-resumed`, `rebased`: the confounds line in `l1_critique`/`l1_generate`. `l4-forked-in-walk`, `l4-forked-resumed`, `l4-renamed-rows`: the outer transcript's "θ withheld: No θ…", inner levels null→`{no_carried_cell,2|4|6}`, and `series_reason`. All 174 moved request files hand-diffed: each line carries it. (ii) `θ hold withheld … [cold_ruler]`; (iii) Hardness leaderboard.

**Commit** `96c9dcac6` (`arc/r14c-2`): `810d5a738`'s tree, message fixed (subject ≤72, probe 5). promptpotter +280/−94, webapp +22/−13, tests +4/−4. `test_lines` 17842 and `test_facts` 239 are unchanged. `package_lines` 109465→109651: the step and `UnreadAbility` are the fix itself. **`on_top`** lifted (`_on_top`); the lander keeps one. **Decided in-run:** `held_up_line` folded into `hold_line`. `LevelSeries.levels` typed `Mapping` (read-only `factories.py` passes mypy).

**For the operator:** L moves `fe2f576b`→`35b7fead` with one translating step (4 nulls on the shipped home; an unsettled cycle drops). Banked potter cells, and L4 outer cells whose seat runs potter, are asked again, paid. No instrument id re-keys.

## CHANGELOG lines
- When a candidate or round has no θ because none of its samples is rated yet, the evidence θ table, the export, the run's readout and the optimizer's own prompt now say so, instead of leaving θ blank.
- The run's readout now names the caveat that withholds a promotion's θ hold, as the dashboard does.
- The hard-samples view ranks by difficulty rather than information gain when the cycle's θ is not ability (a flat or prior-pinned scale, or no rated sample), instead of steering by a θ that does not hold.
- Banked potter results, and banked optimizer-tuning (L4) cells whose tuned optimizer is potter, are measured again, and paid for, on their next run.

## Rows closed
- **A parent whose cells a warm ruler does not carry has no θ, and nothing says so**

## R14's heading
`git grep -c "NO_CARRIED_CELL" -- promptpotter/domain/ruler.py`: nothing → 4. `git grep -c "def caveat" -- promptpotter/application/bench/difficulty.py`: 1 → nothing. Files: `domain/ruler.py`, `application/bench/difficulty.py`. With r14b landed, R14 reads DONE.

## Rows to file
None.

## Symptoms
- `scripts/gatehouse/offline_legs.py:300`: equals-main prints a moved entry cut at 300 chars. A request move whose change sits past the shared prompt head reads identical on both sides, so tracing it took a hand diff of `.gate_cache/legs/*/requests`. Suspected root: the printer shows a prefix, not the differing span.
- `webapp/components/searchpoint/EvidenceDetail.tsx`: not prettier-clean at BASE, so prettier was not applied (it would reflow unrelated lines). Suspected root: no format check covers it in `--web`.
