# bb-stop: move N5, the end of a run is one value (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N5**, § 8's rows mapped to N5, and § 10's items naming it. N4 has landed: a run reads one
context, `session.py::Launch` and an always-bound `Session` (`LaunchSpan` holds the launch's fields).

**The root.** How a run ended is decided in more than one place: `run_stop.py`, `run_phase_control.py`,
the runner (`entry.py::declare_run_stop`, `loop.py::end_run_on`, `round.py`), `query_loop.py::_budget_stop`
and `jobs/launcher/opening.py` each reach a stop of their own. Make the end of a run ONE value, decided
in one place, which every door reads. The stop record's shape stays (its shared field rides W).

**Carry this row** (debt area 03): "A flight record's place on the ledger is set by a timer".
`run_phase_control.py` publishes `FlightRecord` on a `call_later`, so a ledger's length and order
depend on timing (s2-derived measured 6 against 2 flight records in one leg). Its root is a flight
fact filed at the act it reports. Close it, or name why its root is not N5's.

Owns: § 4 N5's file set, and the tests and docs of those files. Running beside you:
- `bb-store` (N6) moves `append_record` to `infrastructure/ledger.py`, so it changes import lines in
  your files: leave those lines to it.
- `bb-resolve` (N9) owns `pipeline_resolve.py`, `initialization/wiring.py` and the datasets readers.
- `bb-keyset` owns `scripts/offline_run.py` and re-points `domain.sample`/`scoring`/`spend` import lines.

No wipe, no re-key: equals-main shows decisions and requests unmoved for every leg, and every digest
is unmoved. If the flight fix moves a derived file, `--derived` names it: say which and why.

Done when:
- one function decides a run's stop, and `git grep` shows no second decider (name the command);
- two offline runs of one tree give equal record sequences per ledger, or the flight row says why not;
- the package lines are given against ≈ −100, with `type_cycles` and `ladder_edges`;
- the full gate is green and equals-main is unmoved.
