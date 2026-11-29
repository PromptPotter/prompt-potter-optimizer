# wr2-pairs: a paired reading is `read_pair`; a pass is `drive_pass`; the wrappers go (cloud · Opus)

**Binding.** You are bound by `briefs/common.md`, by `briefs/bb-shared.md` except its BASE, and by `briefs/wr2-shared.md`. Your section is
`briefs/recon-standing.md` § 3 item 4 (N8). About 184 named lines stand, at most 600. N8's one pass driver is in:
`scoring/search_point_scorer.py::drive_pass`, with every bracket going through `pass_bracket`. The wrappers
around it stand.

**Old code.** Account for every item:
- `application/runner/measure.py::_OriginPanelPairs` (≈99 lines) and `::ReferencePairs` (≈46);
- `application/scoring/search_point_scorer.py::ScoredWalk` (≈20) and `::score_search_point` (≈19);
- recount these before building: the `UnreadPair` builders (14 hits in 6 files) and the `PassGradedRecord` builders
  (32 in 8). Each one that builds what `read_pair` or `DrivenPass` already returns goes.

**The collapse.** A paired reading is `read_pair`'s and a pass is `drive_pass` / `DrivenPass`'s. Callers read
those directly; no wrapper re-packages either.

**Out of scope.** Moving `bench/line.py`'s executing half to `bench/held_out.py` deletes nothing.

**Data.** None. Requests, decisions and every pass record are unmoved on every leg. If a pass record's bytes move,
stop and name it.

**Owns:**
- `application/runner/measure.py`, `application/scoring/search_point_scorer.py`;
- the builder sites you list, in files no other wr2 brief owns. Name any in `bench/node_context.py`.

**Done when:**
- every item is accounted for;
- every leg is unmoved;
- package lines are measured;
- the full gate is green.
