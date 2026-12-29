# rt-vars: a prompt may name what each question brings

Base: `d769c333d7` on `origin/base/roots61`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/domain/bank.py`, `promptpotter/application/scoring/sample_measurement.py` (`interpolate_prompt`), `promptpotter/application/bench/children.py` (`placeholder_failures`), `promptpotter/domain/pipeline_schema.py` (`prompt_info`), `promptpotter/domain/pool.py`, `promptpotter/application/optimizers/variation/members.py`, `docs/operations/datasets.md`, `promptpotter/infrastructure/store/CLAUDE.md`. Work on `arc/rt-vars`. Beside you: `rt-names` (owns `change.py`, `opt_search_point.py`, `domain/export.py`), `rt-read` (owns `tabular_ingest.py`, `answer_text.py`, `matchers.py`).

**Why.** The operator: "a pipeline gets not just prompt, but they get dynamic, and every question might have its own thing there. And if we wouldn't have this feature, then we would need to cut open blocks to provide that." He wants it before any set of prompt blocks is measured. Today `{{name}}` in a prompt is filled for each question, but:
1. a `Sample` keeps the question, the answer and nothing else, so `{{premise}}` or `{{labels}}` reaches the model as literal braces, and the run says nothing;
2. only a declared name that got LOST is refused, never one that nothing fills;
3. a block takes over a whole field, so where the field holds a declared name every block without it is refused, late, as a dead child;
4. the optimizer is never told which names exist;
5. `{{question}}` writes "None" where a question has no separate one, `{{held_out}}` is filled with True or False (the filler works from a list of forbidden names), and it replaces name after name, so a VALUE holding `{{x}}` is read as a template.

**One list: the names a step can fill.** Three sources: what the backend declares for the step · the columns the dataset says its questions keep · what belongs to the whole dataset (`labels`; `label_definitions` where it has them). One function gives it, and all of these read it, none its own rule:
- **The filler**, in one pass, by allowed names. A backend's own names stay as written, for the backend.
- **The check on every prompt**, wherever it came from (a start, a prompt brought word for word, an edit, a candidate, a block): a name outside the list is refused by its name, at the start before anything is paid; a declared name that got lost, as today.
- **The draw of a block and of a donor:** only blocks whose names all can be filled and which drop none the field must keep. Nothing is drawn to be refused.
- **The writer of candidates:** one line saying which names the step fills, only where there is one beyond the question itself.

**A question's columns.** `Sample` holds them under one field; they are part of its key and left out of it where there are none, so every stored answer of today keeps its address: prove that on the shipped datasets. The dataset definition states which columns are kept; an upload's check-in states those the brought prompt names, and a person can add one, on the existing edit. Never the column with the right answer, under any name: refused, by name. No column is kept unasked: a kept one is sent to a provider and stored.
**Whole-dataset values** come from where they are known already (the closed set of answers, `answer_terms`); no second list. Held-out rows never lend a label no other row shows: say what the closed set holds today and keep to it.
**The direct connector** sends the question as the user's message whatever the prompt says. Say in the dataset guide that a prompt which places the question itself shows it twice, and what to do about it. Change nothing there unless it is a few lines; propose it otherwise.

**Beside it, one line:** a donor's picked blocks stand in the order they were drawn, by the run's seed, not in the file's order: the same block always first reads position as part of its effect.

**Must hold.** Where a dataset keeps no column and no prompt names one: every request, digest, decision and stored address equal byte for byte to the base; `behaviour_keys.json` unmoved, or the lines that moved it named. TermNorm's declared names (`core_concept`, `entity_profile_json`, `matches`) work as today.
**Size.** At most +110 lines in `promptpotter/` net, forbidden-name list and any second rule deleted. If it does not fit, stop and say where: a result, not a fault.
**Show.** Offline, a made-up dataset with `question`, `context` and a closed answer set: a prompt naming all three; one naming an unknown name (the refusal, word for word, in the terminal and on the page); one naming the answer's column; a block with `{{labels}}` drawn, one with `{{context}}` not offered where no column is kept; a value that holds braces. The names a question can fill, as a table, for the block set's authors.
**Rules.** One commit. No line in `CHANGELOG.md`. The author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). A test only where a wrong fill would be silent: one, generic, that no filled prompt ever carries the right answer's column, if none of today's holds that. Pictures only if the page changes. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me". Name no block set and no source of one.
**Report** (at most 60 lines).
