# x25-review report

Base `93006d946` (main last committed Thu Dec 3 16:18:56 2026 +0100). Arc `6bdb41495`, one link: promptpotter +166/−141.

- **Link 1, +:** `ClosingRound` (contract), `close_round` reads the line's audits and `cycle.framing` once, and potter's `members.py::review_facts` emits the checks, round 1's verdict and the six stats. **−:** `class Reviewer` 1 → 0, `OptimizerManifest.review`, the one-reviewer check, and the readout's `_reviewed`.
- **Link 3:** the round carries the six stats. Each folds the line through its close, so the last close is the cycle's reading at any stop or cut. Round 4's stats equal base's stop review exactly.
- **Link 4:** the webapp's `RoundFacts.tsx` already renders facts generically. Nothing changes.
- **Red at base:** `test_archive.py::test_each_searched_round_serves_its_behaviour_checks_and_round_one_its_verdict`.
- **readout.log:** moved, as named. Checks print as `behaviour check X: ✓ …` inside the round block, and the stats print per round. The stop keeps only schema repairs. Pass counts per check and capo's N/A line are gone. The verdict now reads `healthy`; base read round 0 (`unknown`).
- **Contract:** `types.generated.ts` is unmoved (`1ee4e3d6`). `served-values.generated.ts` is regenerated (`585b5f82`).
- **Gate:** full gate green, 31 checks. Equals-main: every leg's decisions and requests are UNMOVED. Derived files moved: readout, potter's round files and dashboard. Every fingerprint and treatment digest re-keyed because the `round_facts` signature changed. No wipe.

## Rows to file
- **`ReviewReading.check_ids` is read by no one** (x25-review): `l1.py::review_reading` writes it, and the readout that read it is gone. Root: drop it from `l1.py` (x25-potter's file). **Re-test:** `git grep -c "check_ids" -- promptpotter` → 0.

## Symptoms
- `domain/cycle_state.py::CycleState.audit` stays `None` until a round's close lands. The close itself needed the audit, so `closing_audit` was added outside Owns (with `read_model.py::closing_audit`).
