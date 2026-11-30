# b11-lock: a def handed a cycle reads the session it carries; the resolution's parts are read off it (cloud · Sonnet)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, by `briefs/b5-shared.md`
and by `briefs/b6-shared.md`.

**BASE.** `origin/release/next` at `ad3f6e319`.

**Why.** `docs/specs/code-debt-cleanup.md` §07 files two rows:
- "A def handed a cycle also takes the session the cycle carries";
- "A scoring scope and the mint keep a config beside the resolution".

A `Session` is frozen. The scoring lock (`origin.py::lock_criterion`, reached from round 0's read at
`runner/measure.py:377`) sets `cycle.session = replace(session, resolution=res)`. After that, a def that took both the
cycle and a session holds the unlocked session. One run then holds two sessions that differ in scoring, and no
reader can tell which one it holds.

**Decided.**
- `runner/loop.py::run_round_loop(cycle, session)` and `bench/line.py::reserve_selection_pass(cycle, session)` lose
  `session` and read `cycle.session` at each use. A local bound once at the top would go stale at the lock, so never
  bind one.
- `runner/entry.py::_run_line` hands `close_cycle` the session its cycle carries. `close_cycle`'s rebase and stop
  exits pass no cycle, so it keeps its `session` parameter.
- `initialization/scoring_scope.py::OpenedDiagnostic.config` goes; its readers read their session's
  `bound_resolution.cycle.config`.
- `initialization/mint.py::refuse_unrunnable` loses `pipeline_params` and reads `res.params`. It has one caller,
  `mint.py:303`.
- **First, check** that `res.params` equals the `pipeline_params` handed at `mint.py:303`, and that every
  `OpenedDiagnostic.config` reader's session is bound to a resolution whose config equals it. Read the defs, and run
  one world leg with a temporary assert if the reading leaves it open. If either differs, stop and report what
  carries the difference. Never add a fallback.

**Links.** One commit.

**Done when:**
- `git grep -nE "cycle: Cycle, session: Session" -- promptpotter` is empty.
- `OpenedDiagnostic` has no `config` field, and `refuse_unrunnable` takes no `pipeline_params`.
- `promptpotter/` nets negative, the full gate is green, every leg reads UNMOVED with derived UNMOVED, and the digests
  are equal at base and tip.
- The two rows are deleted.

**Owns:**
- `application/runner/{loop,entry}.py`, by the lines above;
- `application/bench/line.py::reserve_selection_pass` and its callers;
- `application/initialization/{scoring_scope,mint}.py`, by the lines above;
- the two rows in `docs/specs/code-debt-cleanup.md`;
- the changed defs' call lines in `tests/`.

**Data.** None.
