# x26-lease report

Base `29905fe3a` (origin/main last commit Thu Dec 3 16:18:56 2026 +0100). Arc `arc/x26-lease` @ `408b77554`.

**Links**
1. `524c0f6b4` test only (+20/−0): the fact holds at BASE. With the whole cycle dir hidden, `refuse_taken_cycle` names the holder off the box fold + book claim; its producer dead, the delete goes through. Closed at base, pinned.
2. No commit: closed at base. `holder_of` reads the fold, the book claim and two locks; no queued file, no job file. Dropping the cycle-lock fallback reddened 5 facts: it is the hold of a run still writing after its job ends (`test_security.py:3209`). Kept.
3. `408b77554` +2/−3 promptpotter: a faulted job's hold is a lease, not held for good (its pause stood for good after its producer died, red at base). Decided in-run: removes `test_spend`'s "an unreadable run's reserve never frees" half, which pinned the reversed rule.

LEAN: promptpotter +2/−3.

**Gate**: full, 31 checks green. **Equals-main**: 59 legs UNMOVED (decisions, requests, derived) for capo, capo-pobb, gepa, levi and potter. **Digests**: unmoved. **Wipes**: none.

## Rows to file
- **An unreadable box line can hide a live producer** (x26-lease, 12-04, a symptom): `holders.py::hold_released` reads a faulted job by its last readable producer's lock, so an unreadable `adopted` line leaves a live run read dead and its money freed. Root: a line the fold cannot take is refused at append. **Re-test:** a malformed `JobAdopted` cannot reach `jobs/box.jsonl`.
- **An unreadable asked line holds a slot for good** (x26-lease, 12-04, a symptom): `Box.held_faults` counts a named fault until its job reads ended, and `JobRegistry.reap_orphans` skips faulted jobs, so nothing ever ends it. Root: the same as above. **Re-test:** `occupied()` drops a faulted job once its producer's lock is gone.

## Symptoms
- `promptpotter/infrastructure/holders.py:53`: see row 1.
- `promptpotter/application/jobs/registry.py:413`: the sweep skips faulted jobs (row 2).
