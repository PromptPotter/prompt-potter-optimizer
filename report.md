# rp1: three commits; 8 of 9 findings closed, one stopped at a frozen leg

Base `e6aa9a9d`, tip `arc/rp1` `67b66aca`. origin/main: Fri Dec 18 12:00:05 2026 +0100. All nine findings reproduced at the base. No late brief stood.
**Gate** `--py --web --against e6aa9a9d`: 32 checks green (514.7 s); equals-main UNMOVED on every leg. `--digests`: identical at base and tip.
**Wipe:** commit 2 moves the landing key (`c8bea83d` -> `a1a541cc`): the filed panel-gate pass holds `elects_on` and, per cell, the part it lacks.

## Commit 1 `3ded2adc`: a setting typed for the whole start
- Closed. Two gepa roots, size 4 typed. Base `minibatch {}` on both; tip `{'size': 4}` on both. Same for one root and for two `from` a gepa run.
- `l1_generate` / `l1_generatr` beside gepa roots. Base dropped; tip refused `optimizer_overlay`: "names ['l1_generatr'], which no root's optimizer declares (gepa)".
- A knob of each on potter + gepa: base refused, tip starts, each on its own. A root's own patch still wins (6 over 4).
- Decided in-run: a typed node lies over what a `from` source ran, and stands on any root whose optimizer declares that node name.

## Commit 2 `51dbf756`: what a cell that brought nothing back counts as
1. Closed. Base "names a term its cell does not carry: 'trace'"; tip asks the grader. An answered cell without a trace stays unscored.
2. Closed. Judge on the answer, no labels, all empty: base `healthy`, tip `critical unscoreable`; a reward alone stays `healthy`.
3. Closed. Base "Round 1 elects without the cells nobody can grade"; tip "Round 1 elects on fitness, which every cell holds; objective is missing on some".

## Commit 3 `67b66aca`: names stay names
1. **Stopped, not in `arc/rp1`.** The fix works (moved in: base `justlogic.d234__8d599b`, tip `justlogic/d234 ·a20c71`), but the frozen potter leg `joined-verdict` asserts the raw ids: `scripts/offline_run.py:3268`, `note = f"Note: {alike} is the same draw as {first}; ..."`. It is the only leg that went red.
   To land it: take the hunks of `campaign_acts.py` and `mint.py::file_root` from `wip/rp1` `19d23e24` (ceiling +1) and have line 3268 name both roots by `roots.py::root_name`. The leg has not been run with that line changed.
2. Closed. `测试`: base `campaign`, tip `justlogic-d234-<suffix>`; `Prüfung Zürich`: base `Pr-fung-Z-rich`, tip `Prufung-Zurich`.
3. Closed. Object labels: base `[rr]`, tip `[share per key, rr]`.
4. Closed. Pinned entry's label: base null, tip `R1 · C3`.
5. Closed. Base "fitness * (1 - 0.1 * spread)", tip "fitness · spread 10%". The masthead passes the viewed run's names.

## Lines (added/removed, against the base)
`promptpotter/` +95 -46, `webapp/` +23 -18, `docs/` (generated) +4 -4, tests 0. Ceiling `package_lines` 113164 -> 113216, reasons in the bodies. `test_facts` 232 -> 232, `test_lines` 16922 -> 16922. No fact added; no holdout file touched; CHANGELOG unchanged.
Shared files: `mint.py` (`laid_over`, `_typed_nodes`, `root_lay`, `root_plans`), `Criterion.tsx` (`CriterionLine`, its one call).

## Rows to file
- `draft_build.py::drafted_part` and `matchers.py::fitting_texts` each hold the rule for when object golds take the share per key; one should read the other (`draft_build.py` is `sl2`'s).
## Symptoms
- `head_to_head.py:1113`: a carried copy of an unnamed root is labelled `justlogic-d234--98cea7-2` (doubled hyphen); a second spelling of `roots.py::_spelled` (`hh1`'s file).
- `test_lines` stands at 16922 over its ceiling of 16915 at the base already.
