# rw1: all ten findings and the chip fixed, four more found by the sweep

Base `f8de4a29a`, tip `arc/rw1` `1e3137a`. origin/main dated Fri Dec 18 12:00:05 2026 +0100.
Each fix has a scratch probe, red at the base and green at the tip. No test added.

1. Refused mask `e03173b`: the failure is said; "Apply" is offered only on this criterion's own answer.
2. Cleared check-in field `4a60c41`: sends `null`.
3. Steer and fork `04397d1`: a run started beside the viewed one no longer replaces it; the panel opens its fork.
4. Refused Start `5392306`: the form is kept per draft.
5. Comparison answer `12219f5`: says which act started.
6. Pin's document `43e4089`: reads its own run's pipeline and dataset.
7. Compared root `f7483f9`: moved knobs held off the setup's optimizer are listed, with Reset.
8. Pair order `63036fc`: the `graded_by` subject is `subject_a`. **Answers that change order:** `metric.pairwise` of an evidence read with `graded_by`, only pairs where that subject was the newer; lift sign, gained/lost flip with it. Reads without `graded_by` are unmoved.
9. Sample list `84165c4`: spaces read; an unreadable list is marked and not applied.
10. Empty mask text `085b373`: names "Score it as…".
- Chip `56227c0`: a long model name wraps.

**Sweep:** refused fork limit was dropped while Confirm stayed live `13df100`; cleared run cap read "no cap" while it stood `85f8594`; blank custom metric ignored `7f884e7`; kept cells labelled with the newly picked scope `b92536f`.

**Proof.** Full gate `--py --web --against f8de4a29a`: 32 checks, 1 red. `surface-ledger`: `package_lines` 111200 against 111021; red at the base too (111188). equals-main: every leg UNMOVED. `--digests` identical at base and tip.
**Lines.** `promptpotter/` code +19/-7, all finding 8; `webapp/` +293/-182 without generated files. `test_lines` 16926 → 16926, `test_facts` 230 → 230.
**Shared files touched:** `evidence/comparison.py`, `evidence/read.py`, `domain/read_inputs.py` (`graded_by`'s description), CHANGELOG (3 lines), generated files. The four behaviour keys, landing key and specs were already stale at the base; the base run writes the same four behaviour keys.

**Not as the brief asks.** `gate.py --changed` ran for finding 1 only (5 reds, not each traced); later commits had tsc and eslint, then the full gate at the tip. Finding 2's edits were first made by a script, then read by eye. `wip/rw1` holds finding 2 as `4581df4` with no subject; `arc/rw1` has it reworded, plus a remade `served-values` file.

## Rows closed
None.

## Rows to file
None.

## Symptoms
- `webapp/components/searchpoint/SubjectFlips.tsx:80`: a flip's cells still loading or failed draw as "∅", an empty answer's mark. Root: unread and empty share one fallback.
- `webapp/components/searchpoint/VerifyAction.tsx:142`: a refused cell count is lost when its menu closes; Verify then sends the last accepted one. Root: the draft lives in the menu.
- `webapp/components/searchpoint/LimitReconcile.tsx:141`: says "Optimizer card"; the page's title is "Optimizer".
