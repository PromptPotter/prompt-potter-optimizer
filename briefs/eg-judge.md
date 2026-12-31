# eg-judge: the offline run answers the new round (the judge's side, written before the code it judges)

Base: `origin/base/roots82`. Read `briefs/common.md`, `briefs/roots_common.md`, `briefs/eg-round.md` (what the builder makes; you do not build it), `tests/CLAUDE.md` § The holdout, `docs/developer/offline-run.md`. Work on `arc/eg-judge`. You are the holdout's owner here: `scripts/offline_world.py`, `scripts/offline_run.py`, `tests/journeys/` are yours and nobody else's; no other file is.

**What changes.** Potter's writer (`l1_generate`) stops answering in JSON with line edits. It answers in text: the whole instruction between the tags `application/optimizers/rewrite.py` reads (`<prompt>`), beside it one line `<change>…</change>` and, where it moves a setting, `<settings>{"node": {"param": value}}</settings>`. Some training questions are set aside for the writer to read and are never raced (`BankPartition.shown`, `PartitionRecord.shown_ids`; potter's setting `l1_generate.config.questions_shown`).

**Yours.**
1. `scripts/offline_world.py`: the fake writer (about lines 408-414, 516-528, 550-555, 593-629) answers in the tags. The refused variant of round 3 drops a placeholder instead of naming a bad anchor. The fake critique, L2 and L3 stay as they are, except what named a reply field's rename.
2. `scripts/offline_run.py` (about 846-893): what tested the rename unlock goes. The run has 180 search rows and 4 rounds of 20, so its potter legs lay `questions_shown: 40`; otherwise it ends after two rounds for want of unread questions.
3. One invariant beside "read within draw" in `served_leg.py`: no round, check on saturation or final test asks a row its campaign's filed cut names as shown. One line in the list, held for every leg.
4. Whatever else in these files names `anchor`, `targets_rows`, `evidence_grounding`, `on_targets`, `schema_field_rename`.

Your commit is red until the builder's code stands under it, and that is right. Prove it by `ruff`, `mypy` on your files, and by reading each fake reply against `rewrite.py::tagged` in a scratch script. Push `arc/eg-judge` as soon as it stands (the builder waits for it), then go on: fetch `origin/wip/eg-round` every ten minutes for at most two hours, lay your commit on it, run `offline_run.py`, and mend YOUR side only where your fake answers wrongly; where the code is wrong, write it into the report and leave the check as it is. One commit, no new test function.
**Report** (`out/eg-judge-report`, at most 30 lines): what each fake now answers, the invariant's words, what the run said on the builder's code.
