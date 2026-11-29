# wr-scorer: the run's scorer is the session's, built once off the locked config (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
The row is `docs/specs/code-debt-cleanup.md` § 03, "`declare_line_bench` re-derives its scorer and patches the
live reading". w-passes reported it unreached: `Session` needs the locked config, and
`views/measurement_log.py:420` is a dataset-level read with no session.

**The collapse (build it first).**
- Today:
  - `bench/line.py::declare_line_bench` builds `Resolution(config, …).scorer` beside the seated
    `session.state.scoring.scorer`, falls back from `passes` to `line_passes`, and `_replace`s
    `live_cycle_run`'s `selecting`/`ending`.
  - `initialization/scoring_scope.py::scorer_setup` builds the same beside `bound_resolution`, for the config
    the criterion lock moved.
- The move: `Session` carries the locked config, set once at the lock, so the scorer is built once and every
  reader takes the session's. If the lock needs a field, it goes on
  `domain/records/run_wiring.py::ScoringLockedRecord`; that is a RUN reshape, so name it.
- **Decided for the served read:** a dataset-level read with no session grades off the scorer that the cycle's
  `ScoringLockedRecord` names. It reads that record and never re-resolves the config.
- `declare_line_bench`'s `_replace` of the live reading goes. The launch's word is a field of the run it reads.
- Re-test: `git grep -n "Resolution(config" -- promptpotter/application` is empty (2 now).

**Identity.** Decisions and requests are unmoved: the same scorer grades the same cells. A moved grade is a stop.
No key moves.

**Owns:** `bench/line.py` (`declare_line_bench`), `initialization/{session,scoring_scope}.py`,
`domain/records/run_wiring.py`, `views/measurement_log.py`, and `pipeline_resolve.py` (`Resolution`'s scorer only;
wr-shared).

**Done when** the re-test passes, the grades are unmoved, package lines are measured (net negative), and the
full gate is green.
