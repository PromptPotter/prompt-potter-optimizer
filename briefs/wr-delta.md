# wr-delta: what a child moved over its parent is computed once, from `loci()` (cloud · Opus)

**Binding.** `briefs/common.md`, `briefs/bb-shared.md` (all but its BASE) and `briefs/wr-shared.md` bind you.
The row is `docs/specs/code-debt-cleanup.md` § 01, "What a child moved over its parent is computed twice", and
W's rider "`CandidateDelta` from `loci()`". N13's upgrade ledger ("step 1 model B → C") reads it, so it lands in W.

**The collapse (build it first).**
- Today:
  - `domain/candidate_diff.py::candidate_delta` diffs flattened prompt maps. `optimizers/potter/{l1,validators,panels}.py`
    and `intelligence/earned_blocks.py` read it.
  - `domain/opt_search_point.py::OptSearchPoint.loci_moved_from` diffs over `loci()`. `domain/export.py` and
    `hierarchy_subtree.py` read it.
  - `flatten_prompts` and `flatten_sp_summary` are a third spelling of a locus, and `parent_param_value` falls
    back with `or {}` twice.
- The move: `CandidateDelta` is built from `loci()`, and one of `candidate_delta` and `loci_moved_from` is left.
- w-status stopped on one ambiguity: potter's callers pass an overlay (a partial map), not a whole individual.
  **Decided:** a delta is between two individuals. A caller holding an overlay lays it on its parent first
  (the one overlay rule, `domain/pipeline_overlay.py`), then asks the delta. An overlay never stands in for
  an individual.
- Re-test: exactly one of `candidate_delta` and `loci_moved_from` is left, and `git grep -c "flatten_sp_summary"
  -- promptpotter` is 0.

**Identity.**
- potter binds the delta's name, so its behaviour key may move by the bound name. Name it.
- potter's L1/L2 requests carry the delta text, so they **may** move only in how a locus is spelled, never in
  which loci moved. Diff one such request by hand and quote it.
- A move in which loci appear is a stop.
- Other built-ins are unmoved. No RUN record reshapes unless a stored delta does; name it if so.

**Owns:** `domain/{candidate_diff,opt_search_point,export,pipeline_overlay}.py`, `hierarchy_subtree.py`,
`intelligence/earned_blocks.py`, and potter's `l1.py`, `validators.py` and `panels.py` (wr-shared's region).

**Done when** the re-test passes, the requests are as above, package lines are measured (net negative), and the
full gate is green.
