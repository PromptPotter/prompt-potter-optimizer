# wr2-shared: W's second remainder, the old code the backbone left standing (binds every `wr2-*` brief)

**BASE.** `origin/base/w-whole` at `c2fa59f04` (also `origin/release/w`): main, then #82's 12 commits, then W's four.
`common.md`'s ancestor check runs against `c2fa59f04`; report it. Read `git log -6 c2fa59f04` first. Every name in those
messages is current. The plan of record is `briefs/endstate-map.md`: find your rows there, by title, with their
expected solution and confidence. An `open` row's recon question is yours to answer first.

**Why you exist.** The backbone landed each move's new shape, but mostly kept the old code: it was renamed,
re-homed or moved file to file. From main to `c2fa59f04` the refactor commits net about −285 package lines, against
≈ −5,050 planned. A read-only recon checked, item by item, what still stands (`briefs/recon-standing.md`, § 3
"Next wave"). Your brief is one of its collapses. Read your section there, then build it.

**The done rule** (operator, 2026-11-29: "unify everything"):
- Your brief lists the old code by `file::def`.
- Your report accounts for EVERY item: **deleted**, or **re-homed**, saying where and why it has to live on.
- A rename is not a deletion. A def that moves to another file with the same body counts as re-homed, and a
  re-home needs its reason.
- Package lines are measured and reported, with each growth justified. A line figure is a signal, never a stop
  line.
- Grep re-tests are necessary but not sufficient: they name symbols, and a rename passes them.

**One collapse per brief.** Build it first. If it cannot be built, stop and report its design:
- what it would move;
- what it would need.

Never put a smaller item in its place.

**Data.** W has not merged, so a reshape of RUN data still rides W's one wipe:
- Name every kind and file that moves.
- Move a behaviour key only by a name a member binds. Name each move as old → new digest.
- A moved **decision** or **request** on an offline leg stops the chain with that leg, unless your brief names
  that move as expected.
- No SURVIVOR, CACHE or data-root row moves unless your brief says so. `job` and `queued launch` are survivor
  rows.

**Equals-main** runs against `c2fa59f04`:
1. `scripts/offline_run.py` writes a base home at `c2fa59f04`.
2. Run it again with `--against` that home, from your tip and from a worktree. An edit mid-run breaks the
   children's imports.
3. Add `--digests`.

Two notes:
- The judge does not judge `potter/rebased`. Read that leg's "rebased N times" line; it is 1 at `c2fa59f04`.
- Two derived-file noises are known: a clock-hashed fork id in `index.json`, and `at_offset` after a record
  reshape. Name them; they are not moves.

Run every leg, not `--straight` alone; the gate's offline check is straight only.

**Running together.** All wr2 briefs run at once on `c2fa59f04`. Each brief's **Owns** is its own. A file that two
briefs name is listed here, with each brief's region. Name anything else you touch in the report.

| File | Regions |
|---|---|
| `runner/entry.py` | wr2-origin: the two `open_origin_round` call sites. wr2-end: `build_cycle_result`, `_CycleOutcome`, the `declare_run_stop` sites |
| `runner/round.py` | wr2-origin: all but `close_round`. wr2-standing: `close_round`'s `cycle.standing` line |
| `bench/node_context.py` | wr2-origin: `walk_origin`. wr2-standing: `closed_round`. wr2-pairs: none, unless a pair builder lives there |
| `domain/cycle_state.py` | wr2-fold: `_CycleFactsFold`, `StandingBudgetFold`, the fold half. wr2-resolve: `ResolvedRun`, `_ResolvedRun` |
| `domain/hierarchy.py` | wr2-fold: the `Subtree*` twins. wr2-twins: `ForkStart` / `CycleStart`, if they live there |
| `domain/records/rounds.py` | wr2-standing owns it. wr2-origin: round 0's record shape only |

The orchestrator combines the briefs on `release/w` and re-runs parity across the whole of W.

**Report** as `common.md` asks, and also give:
- the old-code accounting, item by item;
- the moves against `c2fa59f04`, each with its mechanism;
- every RUN kind and file reshaped;
- package lines, `type_cycles` and `ladder_edges`, measured.
