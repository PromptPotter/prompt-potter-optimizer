# n7-judge: the judge reads the served files, and a claim is the holds fold's (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `17aa10e78`.

**Design.** `briefs/n7-design.md` is N7's design note, written at `935d07f6f`. It is decided. Re-count every grep at
your BASE, and report both counts. You own three links; each is one commit.

1. **§ 2 chain J.** `BehaviourTrace.write` writes `served.json`, and `derived_files` reads it together with
   `export.json`. Follow its Owns, done-when and data line ("none") as written.
2. **§ 2 chain C, link 1.** `_HoldsFold` takes `RunPhaseRecord`, `CycleHolds` gains `declared`, and `holders.py` reads
   `CYCLE_HOLDS`.
   - Done when `git grep -nE "_HoldFold|_CycleHold" -- promptpotter | wc -l` reads 0.
   - `holders.py` reads `job` files, a SURVIVOR, and writes none: keep it that way.
3. **The pool's legs miss the trace.** A leg the pool ran (`offline_run.py::serve_legs`) writes its atexit lines
   without `ran-lines`. The trace's writer must take them, or the judge reads less than a straight leg gives it.
   Done when a pooled leg's trace equals a straight one's.

**Shared.**
- b6-pool landed `offline_run.py::{Workers,serve_legs,leg_env}`. You fix link 3 inside `serve_legs` only.
- w-rest's link 3 renames the leg words in this file later; it touches names only.

**Done when:**
- Two runs of one tree read `derived UNMOVED` on every leg.
- Every grep reads its target.
- The full gate is green.
