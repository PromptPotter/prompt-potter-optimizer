# wr2-origin: round 0 is a round, walked by the round walk (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`
except its BASE and its "Running together" table; `briefs/wr3-shared.md` gives both, and you run beside the wr3 chains.

**BASE.** `origin/base/w-wave2` at `5442906bd`; read `git log -9 5442906bd` first; equals-main runs against `5442906bd`.
What the second wave moved under you:
- wr2-end merged `_run_single_cycle` into `entry.py::_run_line`, so `open_origin_round` has one call site there.
- wr2-standing deleted `node_context.py::closed_round`; `RoundClosedRecord.of(..., outlay=)` is the one close builder.
- wr2-pairs rewrote `node_context.py::measure_as_parent` and the origin panel's pairs (`measure.py::measure_overlap`).
- wr2-resolve made the session's `bound_resolution` the one resolution; `open_launch(session, budget=)`.

**The operator's rule (2026-11-29, "unify it").** The origin (C0) is an individual like every candidate. It may
differ only in:
- **values**: a field with a different number;
- **acts**: check-in authors it, and the origin gate approves it;
- **language**: "origin" in labels.

It never differs in layers: no separate walk, data path or branch. Today round 0 has its own walk beside
`runner/round.py::execute_round`. You delete that walk.

**Read first: `origin/out/r0-round-report:report.md`.** An earlier chain, r0-round, stopped before building, and its
Appendix A lists the 13 steps where the round walk assumes a candidate round. As a set of round-0 branches, that
work nets about zero lines. What closes it:
- The round's values become fields of the member face, `NodeContext`: the draw size, whether arms race, and the
  parent or none. Each member's sampler, eliminator and selector then answers round 0 by itself (`capo`, `gepa`,
  `levi` and `potter`'s `draw`, `race`, `parent_cells` and `select`).
- `Cycle` builds round 0 through `_round_result`.

So you own `optimizers/**` and `application/optimizer_contract.py` (the face) as well. If a member cannot answer a
value without a round-0 test, stop and report that member.

**Old code. Account for every item in the report: deleted, or re-homed (where, and why).**
- `runner/loop.py::open_origin_round` (≈48 lines), `::walk_round_zero` (≈28) and `::bench_line_origin` (≈19)
- `runner/round.py::emit_origin_round` (≈9)
- `bench/node_context.py::walk_origin`
- `bench/cycle.py::Cycle.origin_cells` and `::Cycle.seat_origin`, together with `Cycle.origin_round` as a slot apart from
  `Cycle.rounds`. There are 35 `origin_round` uses in `promptpotter/` at `5442906bd` (`git grep -c "origin_round\b"`).
- `bench/line.py::bench_origin`
- `runner/loop.py` builds round 0's context and its door apart from the loop's `while`.

**The collapse.** Round 0 goes through `execute_round` → `close_round` → `post_round`, like round N. Each
difference is a VALUE on an existing field or state, never a `round_num == 0` test:
- **The proposal.** Round 0's one arm is the origin individual that check-in authored. Look for the existing proposal
  channel the round walk reads, and use it.
- **The sample.** The origin's cells are drawn at `sp_budget_origin`, the field that exists for this. Today it is
  `Cycle.origin_cells`. That count is the round's per-arm cell count.
- **The race.** With one arm there is nothing to race, and that must hold by construction. If CAPO's or potter's race
  walks one arm in blocks, the block order may move the request order. Name that, as an expected move.
- **The parent.** The origin has none (`None`). The overlap and paired readings that need a parent read nothing.
  This holds because their input is empty, not because a branch skips them.
- **The acts at its close.** These are the origin gate, the line's bench, the noise floor and the criterion
  lock. His rule allows them, because they are acts. Each is triggered by the state it acts on, never by the
  round number:
  - the criterion is still unlocked;
  - the line's head has no bench;
  - the gate has not passed;
  - replicates are asked and no floor stands.
- **Resume and replay.** The `at_offset` and `resumed_from_round` paths of `open_origin_round` fold into the round
  walk's own resume.

**Expected moves**, named so that wr2-shared's stop rule does not fire on them:
- round 0's RUN records take the round family's shape. W may reshape run data; name each kind;
- every digest re-keys (re-key 3). Name old → new;
- on a racing leg, the request order inside round 0 may move.

**Unmoved, and stop if any moves:**
- the origin's cell set and its score;
- the gate's verdict on the `wounded` leg;
- the bench pass;
- round 1's proposals and every later decision.

Check these with `scripts/offline_run.py --against <BASE home>`.

**Owns:**
- `runner/loop.py`, `runner/round.py`, `origin.py`;
- `bench/cycle.py`: the origin slot and its methods;
- `bench/node_context.py::walk_origin`, `bench/line.py::bench_origin`;
- `runner/entry.py`: its call site in `_run_line`.

**Done when:**
- every old-code item is accounted for;
- `git grep -nE "round_num == 0|round == 0|round_num > 0" -- promptpotter/application/runner promptpotter/application/bench`
  gains no hit against `5442906bd`. List the hits that stand at `5442906bd`;
- the parity checks above hold;
- package lines are measured, with every growth justified;
- the full gate is green.

If the collapse cannot be built, stop. Report which difference has no value to ride on and what it would need.
