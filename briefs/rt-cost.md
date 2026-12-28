# rt-cost: what a scored cell costs is its own work (R37)

Base: `746e5507e3` on `origin/base/roots14`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/architecture.md` § 0, `docs/specs/backbone-v2.md`. Your root is R37 in `docs/specs/code-debt-cleanup.md`, both rows; when they close, the root goes with them.

**1. A row's grade is kept under the row.** `application/scoring/closed_rounds.py::walked_rows` keys its kept answer on the whole tuple of cells, so each cell that lands on an arm of 20 has the arm's sheet graded whole again: 210 grades for 20 cells, the dearest thing an open dashboard asks. A `WalkedCell` now holds everything its grade is made of beside the evaluator (key, answer, replayed, the requests nobody answered), so the address of one row is the key of one grade. A sheet is then the rows' grades put together. What a sheet works out over all its rows (`CellSheet`) stays a fold of them.
- A formula that reads other rows of its sheet, if any may, is the one thing that could forbid this: say in the report which can, by name, and how it is served.
- One bounded store, the one the process already keeps for such reads; no second cache beside it, and what is kept is freed as today. The bytes held must not grow: a kept sheet of n rows and n kept rows are not both held.

**2. A filed launch is resolved once in a process.** `pipeline_resolve.py::resolved` is asked by some fifteen readers, and each works out the config, the pipeline and the compiled evaluator anew: 82 compiles in 23 s with one dashboard open (5 ms each), 12 in an L4 inner run. The files a resolution is made of are written at a start and never change under a running cycle, except where a limits change or a rebase files its line: find what its answer depends on, and key the kept resolution on that alone. If the readers already hold the resolution and ask again for want of an argument, pass it instead of keeping it: fewer calls beats a cache.
- `domain/pipeline_params.py::NodeCall.laid_keys` is worked out some 35 times a cell on a value that never changes; a frozen value works it out once, if its readers do not write into the dict they get. Say which did.

**Measure, on one machine, base and tip in turn, at least five times each, and give medians with the spread:** grades made per landing cell at 20 cells, evaluator compiles per beat of the feed, processor seconds of the server over 25 s with a mini campaign writing and a dashboard open, processor seconds of one whole offline campaign of each optimizer, and the process's peak memory. A gain inside the spread is reported as none.

**Smaller:** fewer functions than now, lines at most even. A gain that needs more lines than it removes is reported with its number and not pushed as done.

**Files:** `application/scoring/closed_rounds.py`, `domain/{evaluator,scoring,pipeline_params}.py`, `application/pipeline_resolve.py` (`resolved`, `Resolution` and `cycle_config` alone: another chain works in the rest of it), the readers that ask twice. Not yours: `application/scoring/{replies,sample_measurement}.py`, `application/evidence/head_to_head.py`.

**Proof.** No decision, request, digest, key or served value moves: every offline leg's trace and request files byte-identical to base, and a rewind, a fork and a limits change in one living process each read their own resolution and never the one before. Nothing a user sees changes. At most two links.
