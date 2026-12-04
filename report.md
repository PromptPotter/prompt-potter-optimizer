# x26-append report

Base `29905fe3a` (origin/main last commit Thu Dec 3 16:18:56 2026 +0100). Arc `arc/x26-append` @ `31eca8aef`.

**Links** (facts and fix in one commit: both facts are red at base, so a facts-only commit fails the gate)
- 1+2. `31eca8aef`, promptpotter +77/−30. `BoxLog.append` refuses inside the write any row that `records/box.py::told_line` (the fold's one reading) refuses. A `BoxFault` carries the producer its line names, so `occupied()` and `hold_released` drop the fault once that lock is gone. The `package_lines` ceiling rises to 100204; the growth is the fix itself.

**Facts** (red at base, green at tip):
- A malformed or unasked `JobAdopted` raises at append and leaves `jobs/box.jsonl` unchanged.
- `occupied()` drops a faulted job once its producer's lock is gone.

**Gate**: full, 31 green. **Equals-main**: 59 legs UNMOVED (decisions, requests, derived) for capo, capo-pobb, gepa, levi and potter. **Digests**: unmoved. **Wipes**: none.

**Decided in-run**:
- The release is read-side, by the death rule. `reap_orphans` still files no end for a faulted job, because `get` raises on one.
- Removed `test_spend`'s "an unreadable run's reserve never frees" half, which pinned the reversed rule. This overlaps x26-lease link 3, which also edits `hold_released`.

## Rows to file
- **A faulted job is never filed ended** (x26-append, 12-04): `JobRegistry.reap_orphans` skips it and `get` raises on it, so `machine-status` names it until a wipe, though it holds nothing. **Re-test:** the sweep files an end for a faulted job whose producer is gone.

## Symptoms
- `promptpotter/application/jobs/registry.py:415`: the sweep skips faulted jobs (see the row).
