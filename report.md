# sc4: commits 29 to 37, each checked as it will stand

Series `f0790afc8` over `60157bdea`; laid again as `arc/sc4` (`bf3705df7`), generated files fresh. **Every commit of the range has a fault, from four
causes; two are laid before the range.** Import, page types, build scripts, commit hook and subject check: green on all nine.
Tests at commit 37: green. Nothing was mended.

## Faults (`faults.json` holds the output)

| Commits | What | Cause | Change of the plan |
|---|---|---|---|
| 29-37 (stands 15-41) | mypy, and a real `TypeError`: `lineage_queries.py:44` calls `campaign_cycles()` with no id. `iter_family_cycles` cannot run, so `open_family_ray` and the read door `read_params.py:727` raise | 15 made `campaign_id` required; its caller is rewritten in 42 | 15 keeps `campaign_id: str \| None = None` and its `hops =` line; that hunk of `campaign_store.py` goes to 42 |
| 29-36 (stands 22-36) | mypy: `dataset_access.py:28` imports `file_sig` from `read_model`, which only imports it itself since 22 | its one reader `definition_version` lost its last caller in 22 and is deleted in 37 | the deletion of `definition_version` and of that import goes from 37 to 22 |
| 30-34 | mypy, and a real `TypeError` in the offline world: `offline_world.py:667` calls `_shape` without `turn`, wherever a reply comes in the `{"reply": ...}` envelope | 30 was given the call as 35 has it; 35 drops the parameter | in 30 the call reads `self._shape(layer, call, turn, obj["reply"], ...)`; 35 takes `turn` out there too |
| 29-37 | ruff rewraps `launching.py` (stands 23-38) and `views/render/answers.py` (stands 23-40) | both laid unformatted in 23 | 23 takes them as `ruff format` writes them (`arc/sc4` has the text); the rewraps leave the later commits, 39 for the first file, 41 for the second |

The first three cures were tried together on commit 30: mypy finds no issue in 586 files. The first two were not tried at 15 and 22 themselves.

## Passing states

No hunk has ten or more added lines that are gone at commit 47. The smaller ones, traced to the commit that takes them out:

- **35 -> 47, laid to be replaced.** 35 puts a bound on the long-lived worker pool (`offline_run.py`: `Workers._bounded`, `started`, `unexited`, `ended_past`;
  29 lines over six hunks, and its line in `offline-run.md`). 47 deletes the pool: one process a leg, `run_bounded`. Plan: 47's `run_bounded` and the
  deletion of `Workers` go to 35, with their doc lines; then 47's body loses "an offline leg ends with its own process".
- **29 -> 30, 31, 32, laid to be replaced.** 29 rewrites potter's panels, and the next three rewrite the same lines:
  - `_clustered_misses` and the row cap of `_shown_misses` (31 replaces both by the character budget): to 31.
  - `mutation_memory`'s "refused before a cell" row, which 32 takes out as no tried idea: 29 leaves it out.
  - the critique's `priority_fix` bound in characters, in `schemas.py` and `pipeline.yaml` (30 makes it words and splits off `fix_axis`): to 30.
  - the comment on `IDEA_MATCH_REJECT` in `candidate_diff.py` (30 deletes the constant): out of 29.
- **29 -> 45, a rule corrected later.** `capo/members.py`: 29 says which arm may lead when the incumbent was cut, 45 writes the same lines again for an
  incumbent that stands apart. Plan: 45's hunk of that file goes to 29; 45's subject (the corrected p) does not name it.
- Fine, grown as a feature grows: `walk.py` and `results_health.py` (34 -> 44, a cell without a grade joins the holes), `measure.py` (29 -> 44),
  `hierarchy_listing.py` (37 -> 42), the dispatcher and readout lines of 33, the call sites of 36 and 37, the legs 47 adds to.

## Lines not true at their commit

- **29** `promptpotter-self/family.yaml:107`: "NOT the manifest's 0.02". The manifest has 0.05 at 28, 29 and 47; 40 corrects it. Plan: 29 writes 0.05.
- **35** `code-debt-cleanup.md:565`, "a leg is one process": at 35 legs still share the pool, as `offline-run.md:18` says there. Cured by moving the pool's end to 35; else the row goes to 47.
- **36** `dispatch-hub.md`: "`task_context` rides `Cycle.framing`", a field 36 deletes. 46 corrects it. Plan: that word of 46 goes to 36.

## In another commit's subject

- **29**: the ledger row "the ceiling counted across processes" (`_SENDING`, `SendPacings`) is spend: to 38.
- **30**: the JSON schema of `PipelineParams` and `NodeCall` (`pipeline_params.py`, `main.py`, `pipeline_resolve.py`) is about the served API, no potter call.
  Either a commit about the API takes it or the body names it (below).
- **31**, `CHANGELOG.md`: "the reply form your model is asked for" and "no longer refuses a candidate for sharing words" are 30's work: to 30.
- **34**, `CHANGELOG.md`: "`gsm8k_match` reads an amount with its currency sign" is 4's work (`GSM8K_ANSWER_RE`); 34 touches no matcher. To 4. The `ERROR` half is 34's and stays.
- **36**, `CHANGELOG.md`: "the seed (`--set config.run_seed=N`)": 36 changes nothing about the run's seed; it is laid over the config in 23. To 23.

## Messages to mend

Subjects say what the diffs do in 29 and 31 to 37; no body line of 29 or of 31 to 37 was found false. Two to mend:

- **30**: GEPA's reflection sees the reply form too, and the body leaves out the API schema. Subject: `feat(optimizers): potter and GEPA see the reply form the solver is sent`. Body:
  "Potter answers a fork or a stop whole, and its critique's fix and claims are asked for in words, so none is cut mid-sentence. /
  No candidate is refused for sharing its words with one that lost. / The API's schema names what a node's call holds." (last line only if that hunk stays)
- **34**: the body leaves out what most users will notice. Add: "An empty reply is graded as a miss, and no longer stops a campaign at its origin."

## Tests, once, at commit 37

- `gate.py --only pytest`: green (166 collected in `tests/rules` and `tests/edges`). `--only vitest`: green (13 in 6 files). No red test, so no fault of the end state seen here.
- No test covers `iter_family_cycles`, so the first fault passes both suites; it was shown by calling the read directly.
- `tests/journeys` is a check of its own (`--only journeys`, on the offline legs) and was not run: the brief names these two. The fault of 30-34 would show there.

One weakness of a running v0.9.2 to tell apart: none met. No paid call was made.
