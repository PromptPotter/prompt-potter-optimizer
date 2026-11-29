# wr3-origin: round 0 is a round, walked by the round walk; its members are the bench's (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr3-shared.md`.
You run beside the wr3 chains. The BASE is `5442906bd`; read `git log -9 5442906bd` first; equals-main runs against `5442906bd`.

**The operator's rule (2026-11-29, "unify it").** The origin (C0) is an individual like every candidate. It may
differ only in:
- **values**: a field with a different number, or a slot holding a different value;
- **acts**: check-in authors it, and the origin gate approves it;
- **language**: "origin" in labels.

It never differs in layers: no separate walk, data path or branch. Today round 0 has its own walk beside
`runner/round.py::execute_round`. You delete that walk.

**Read first: `origin/out/wr2-origin-report:report.md`**, its § "What would close it" and Appendix A. wr2-origin
asked each member to answer round 0 by itself and stopped. Every member would move round 1:
- capo's block draw truncates the origin's 40 cells to 30;
- capo's race settles a lone arm;
- gepa's first draw writes `ParetoSet`;
- levi calibrates on the first round it ranks;
- potter's election cannot elect without a parent.
**Decided (orchestrator, on that report):** round 0's three values are the bench's, not a member's.

**The collapse.** A round carries its members as a value. The walk is `execute_round` → `close_round` →
`post_round` for every round, and it resolves the round's members in one place:
- **a line that holds an election**: the optimizer's sampler, eliminator and selector, as today;
- **a line that holds none** (a state, never `round_num == 0`): the origin's members, which are check-in's acts.
  - The draw is the cells check-in sealed (`CampaignOrigin`), at `sp_budget_origin`.
  - There is no eliminator, so one arm never races.
  - The selection is `Selection(ADOPTED, parent=None)`.
- **Members untouched.** gepa's `ParetoSet` and levi's calibration stay on round 1. No file under `optimizers/`
  changes. If one must, stop and name it.
- **The parent is `None`** on the face (`optimizer_contract.py::MeasuredRound.parent`, `Lineage`), and the bench
  holds that state. The overlap and paired readings read nothing because their input is empty, not because a branch
  skips them. `Cycle.parent` and `Cycle.elected` answer a line with no election instead of raising `StopIteration`
  (`cycle.py:330-338`): `rounds[0]` is no longer seated before its walk.
- **The acts at its close.** These are the origin gate, the line's bench, the noise floor and the criterion lock.
  Each is triggered by the state it acts on:
  - the criterion is still unlocked;
  - the line's head has no bench;
  - the gate has not passed;
  - replicates are asked and no floor stands.
- **Resume.** A line halted at `ORIGIN_GATE` re-enters round 0 through `_next_round`. Repair is the archive
  replaying the held cells and re-sending the holes. That deletes `walk_round_zero`'s `at_offset` branch and
  `Cycle.reopen_origin`.
- **The ruler.** `DifficultyView.open_round(rounds, reach, origin=)` judges `{origin} ∪ parent_line`, so round 0's
  ruler holds without an `open` of its own.

**Old code. Account for every item in the report: deleted, or re-homed (where, and why).**
- `runner/loop.py::open_origin_round`, `::walk_round_zero` and `::bench_line_origin`
- `runner/round.py::emit_origin_round`
- `bench/node_context.py::walk_origin`
- `bench/cycle.py::Cycle.origin_cells`, `::Cycle.seat_origin` and `::Cycle.reopen_origin`, with `Cycle.origin_round`
  as a slot apart from `Cycle.rounds`. There are 35 `origin_round` uses in `promptpotter/` at `5442906bd`.
- `bench/line.py::bench_origin`. `commands/measuring.py:135` (the held-out verb) reads it. Re-home the reader or
  keep the function with its reason.
- `runner/loop.py` builds round 0's context and its door apart from the loop's `while`.
- The three round-number tests at `5442906bd`: `bench/cycle.py:315`, `bench/difficulty.py:253` and
  `bench/resume.py:220`. Each one goes, or stays with its reason.

**Expected moves**, named so that the stop rule does not fire on them:
- round 0's RUN records take the round family's shape. W may reshape run data, so name each kind;
- every digest re-keys (re-key 3), so name old → new. The base digests are in the report;
- on a racing leg, the request order inside round 0 may move.

**Unmoved, and stop if any moves:**
- the origin's cell set and its score;
- the gate's verdict on the `wounded` leg;
- the bench pass;
- round 1's proposals and every later decision, gepa's Pareto set and levi's calibration included.

Check these with `scripts/offline_run.py --against <BASE home>`.

**Owns:**
- `runner/loop.py`, `runner/round.py`, `runner/measure.py`'s parent reads, `origin.py`;
- `bench/{cycle,node_context,line,difficulty,resume}.py`;
- `application/optimizer_contract.py`: the face's parent;
- `domain/records/rounds.py`: round 0's record shape;
- `commands/measuring.py`'s `bench_origin` call;
- `runner/entry.py`: its call site in `_run_line`.

**Done when:**
- every old-code item is accounted for;
- `git grep -nE "round_num == 0|round == 0|round_num > 0" -- promptpotter/application/runner promptpotter/application/bench`
  is empty, or each remaining hit is named;
- the parity checks above hold;
- package lines are measured, with every growth justified;
- the full gate is green.

If the collapse cannot be built, stop. Report which difference has no value to ride on and what it would need.
