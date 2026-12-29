# rt-shape: four facts that are written down in two shapes

Base: `9cbadf7132` on `origin/base/roots63`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md` § Non-negotiables, `docs/specs/backbone-v2.md` (Law 2). Work on `arc/rt-shape`. Beside you: `rt-vars` (owns `bank.py`, `sample_measurement.py`, `children.py`, `pool.py`, one field of `EditDraftPatch`), `rt-begin` (owns `origin.py`, `datasets/prompts.py`, `origin_provenance.py`, `opt_search_point.py`, `change.py`, `checkin_draft.py`), `rt-where` (owns `application/hierarchy_*.py`, `webapp/lib/`).

**Root.** One fact has one shape (Law 2). Four places still hold a fact twice, so each change to one is made in two files and can be forgotten in one:
1. **A comparison's pairs on the held-out rows.** `bench/line.py::_pair_origins` with `OriginBenchPairedRecord` and its fold pairs the starts when they are measured; `pair_on_bench` pairs the same readings when they are asked. If the second answers every reader, the first goes with its record. A comparison read before its last start is measured may change from "unread" to a pair: say so.
2. **What a task is, in seven fields.** `domain/search_point.py::TaskDecomposition` (with a `from_dict` that drops unknown keys and joins lists) beside `application/bench/task_context.py`'s `CheckinTaskContext`. One model. A file with an unknown key is refused with the key's name. The check-in's reply schema stays byte-equal.
3. **A reading that broke.** `failures.py::RuntimeFailure` beside `arms.py::DegradationContext`: the same rate, count, total and warning. One value; the arm says which of the two it was, if anyone asks.
4. **What a job was asked.** `domain/job.py::JobAsked`'s twelve fields, repeated by `Job` and carried over by `records/box.py::asked_job`. A job holds what it was asked.
If one of them turns out not to be the same fact, leave it and say in one line what differs. If you meet a fifth in a file you already hold open, take it.

**Must hold.** Every surface answers as before, but for point 1's sentence. What any optimizer step is sent and what the loop decides, equal byte for byte; `behaviour_keys.json` unmoved: if one point moves it, leave that point out and say so. Say which stored shapes move.
**Size.** `promptpotter/` shrinks by at least 100 lines, and no line of it by packing code tighter: count what goes by name.
**Rules.** One commit per point. No line in `CHANGELOG.md`. No new test; a test that only held the second shape goes with it. The author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 40 lines).
