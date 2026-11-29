# bb-walk: move N8's walk, one walk and N walks in turn; a call's span is its send (cloud · Opus)

`briefs/common.md` and `briefs/bb-shared.md` bind you (BASE `origin/release/next`). Spec: `briefs/backbone.md`
§ 4 row **N8** (the walk half), § 2 row 16 (Walk: `scoring/walk.py` + `scoring/turns.py`), § 3's
`walk.py, turns.py ≈1,050 (query_loop.py 1385) [N8]` line, and § 8's rows mapped to N8 (†). N8's driver
half has landed: `scoring/search_point_scorer.py::drive_pass` is the one pass driver, and the flight
timer is gone.

**The root.** `scoring/query_loop.py` (≈1,385 lines) is one walk and N walks in turn in one file, so
every pass reads both. Split it at that seam: `scoring/walk.py` (one walk) and `scoring/turns.py`
(walks in turn). `walk.py` stays central to measuring. Delete what the split leaves with no reader.

**Carry these rows** (debt doc):
- "A call's span starts at its landing less the duration its backend reported". A call's span is the
  dispatch it measured, stamped at send, never re-derived from a reported length
  (`infrastructure/llm/spend_book.py::Admission._write`). Re-test: `scripts/offline_run.py::_MISSED_CALLS`
  goes, and no leg's readout prints `calls outside every phase:`. If the send stamp needs a new record
  field, that is a reshape: file the row onto W with the field named, and stop there. The span's reader,
  `_unbracketed_call_seconds`, now sits in bb-cycle's `domain/cycle_state.py`. Change only its call
  there, and name it.
- "The offline judge still drops a ledger line's index". Re-test: the index leaves `_UNSHARED_KEYS`,
  and `equals-main --derived` stays green.
- "A walk ended outside `land` names nothing it bought" and "A freed slot idles up to `HELD_POLL_S`"
  (also filed as "A freed slot waits on a poll": one root, one fix, delete the duplicate row).
- "`BenchStatus.state` spans `read`".
- "A block race files an `ArmRecord` per arm per turn": if the offline run shows the trace moves, file
  it onto W and stop there.
- **The flight records.** Since the timer went, a flight is filed at each read whose reading moved:
  441 → 18,323 records offline, +23% ledger lines. Decide: if the in-flight reading derives from the
  call records' spans, the record kind is a stored derivation. Its readers then fold the spans, and
  the record kind's deletion is a reshape that rides W (wipe 1). In that case file the row onto W with
  its readers named, and stop filing it only if no derived file moves. Otherwise, name what a flight
  holds that no call record does.

No wipe, no re-key: equals-main shows decisions AND requests unmoved for every leg, `--derived` is
unmoved, and every digest is unmoved. Clock fields may move. If a decision or request moves, stop and
report it with the leg.

Owns: `scoring/{query_loop,walk,turns,search_point_scorer,sample_measurement}.py`, the flight gauge,
`infrastructure/llm/{spend_book,reuse_cache}.py` (the span stamp only), `scripts/offline_run.py`
(`_UNSHARED_KEYS`, `_MISSED_CALLS`), `views/render/phase.py`, with tests and docs. Running beside you:
- `bb-cycle` (N7b) owns `projections/*` and `domain/cycle_state.py`. If a flight or call record's reader
  sits there, change only its import or call line, and name it.
- `bb-inner` (N11) owns `bench/node_context.py`: change only call lines there.
- `bb-mint` touches none of your files.

Done when:
- `query_loop.py` is gone, and `walk.py` plus `turns.py` are given against ≈1,050 lines;
- the carried rows' re-tests pass, or each names why its root is not this chain's;
- equals-main and `--derived` are unmoved for every leg;
- the package lines are given against N8's ≈ −600 (the driver landed +15), with `type_cycles` and
  `ladder_edges`;
- the full gate is green.
