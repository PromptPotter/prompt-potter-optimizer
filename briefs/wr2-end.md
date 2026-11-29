# wr2-end: a cycle's end is one value; `CycleFinal` restates nothing (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3, item 3's third bullet and item 6's last bullet (N5). N5 made a run's end one
`RunEnd`, decided in `run_stop.run_end`. What stands is the cycle's close restating it.

**Old code.** Account for every item:
- `CycleFinal`'s four restated facts. The recon names them under N5/W. Each is either derivable from the
  ledger's `RunEnd` and the fold, or stored once;
- `application/runner/entry.py::build_cycle_result`;
- `application/runner/entry.py::_CycleOutcome`;
- two of the three `declare_run_stop` sites in `runner/entry.py`. One door declares a stop.

**The collapse.** A cycle's end is the one `domain/stop.py::RunEnd` the loop returns. The close records it once,
and every reader (the result, the readout, the dashboard, a resume) derives the rest from the fold. There is no
second outcome type and no second stop door.

**Data.** This is a wipe if `CycleFinal`'s stored shape changes. Name the kind. Stop reasons, pause causes and
exit codes are unmoved on every leg: the interrupted, paused, gated, budget and hard-cap ends. Ctrl+C still
pauses with exit 130.

**Owns:**
- `runner/entry.py`: wr2-shared's region;
- `domain/stop.py`;
- `CycleFinal`'s record file;
- `application/runner/run_stop.py`.

**Done when:**
- every item is accounted for;
- `git grep -c "declare_run_stop(" -- promptpotter/application` is 1;
- every leg's end is unmoved;
- package lines are measured;
- the full gate is green.
