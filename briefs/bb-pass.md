# bb-pass: move N8, one pass driver, the walk, and measurands as columns (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N8**, § 8's rows mapped to N8, and § 10's items naming it. N4 and N5 have landed: a run reads
one context (`session.py`), and the end of a run is one value.

**The root.** A measuring pass is driven in more than one place: `passes.py`, `pass_run.py`,
`query_loop.py`, `walk.py` and `turns.py`, plus the runner's origin and noise-floor passes in
`runner/{measure,loop,round}.py`. Make ONE pass driver over one walk, with each measurand a column of
the walk's rows rather than a pass of its own. Catch-up's records are W's, not yours.

**Carry this row** (area 03, re-filed by bb-stop): "A flight record's place on the ledger is set by a
timer". `run_phase_control.py::FlightGauge.touch` publishes `FlightRecord` on a `call_later`, and each
reading sweeps every walk's order (`query_loop.py::_ScoringPhase.reading`). Filing it at the act
means filing from `_ScoringPhase.step`/`land`, which is your one pass driver's turn loop. Close it, so
that two offline runs of one tree give equal record sequences per ledger. **Tie-break:** closing it
moves the `FlightRecord` sequence on a ledger, and that is the row's point. Name each derived file it
moves, with the mechanism. Decisions and requests still stay unmoved. If closing it would move one of
them, leave the row open and say why.

**Carry this row too** (area 03, B6's parity proof): "A call's span leaks outside its phase bracket on
some runs". Your one pass driver opens a pass's bracket before its first dispatch and closes it after
its last await, so `scripts/offline_run.py::_MISSED_CALLS` (the judge dropping the readout's
`calls outside every phase:` line) goes. Name the edge the call outran.

Owns: § 4 N8's file set, plus `run_phase_control.py`'s flight gauge, with their tests and docs.
Running beside you:
- `bb-fold` (N7) owns `scoring/closed_rounds.py` (you change its import lines only) and `hierarchy.py`
  except its pair builders, which are yours. Name each shared edit in the commit body.
- `bb-launch` (N10) is file-disjoint from you. Its `origin.py` holds a fork's origin seat; the origin
  pass is yours (`runner/{loop,measure}.py`). `runner/round.py::run_init` is a function, not the
  `runner/run_init.py` module that N10 deletes. Rename the function if your driver keeps it.
- `bb-fold` keeps the names of the `ledger_scan`/`money_fold` symbols it moves, and re-points their
  import lines in your files. At landing its import lines win, and your logic stays.
- N9 (landed) shares one site of `bench/line.py`, and N11 waits on `bench/node_context.py`.

No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg, and every digest is
unmoved. If a request moves, stop and report it with the leg; do not re-key.

Done when:
- one function drives a pass, and `git grep` shows no second driver (name the command);
- the runner's origin and noise-floor passes go through it;
- equals-main and `--derived` are unmoved for every leg;
- the package lines are given against ≈ −600, with `type_cycles` and `ladder_edges`;
- the full gate is green.
