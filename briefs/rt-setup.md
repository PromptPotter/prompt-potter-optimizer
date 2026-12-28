# rt-setup: a setting in the setup keeps what the person did, and says what is wrong in their words

Base: `3c7375fcf3` on `origin/base/roots47`. Read `briefs/common.md`, `briefs/roots_common.md`, `webapp/CLAUDE.md`, `docs/developer/offline-run.md`. Work on `arc/rt-setup`.

**The root.** One row of one shape shows every setting (`SetupRow`, `Setting`), but what a press may do, what a value may be and how a refusal is worded are still decided beside it, in several places. After this chain the server says for each row what it accepts, the page offers exactly that, and a refusal is worded once.

**Symptoms, from a walk through the built page; reproduce each first and again after:**
1. **Stuck for good.** Pipeline, the lock on "Answer format": one press and Start is refused ("optimizer_narrowing opens ['answer_format'] ... which its dataset does not offer"); the lock still shows closed, every further press sends "open" again, only discarding the check-in helps. Offered at `NodeSurface.tsx:126`, refused at `pipeline_resolve.py:630`: a lock the server would refuse is not offered.
2. **Silently deletes.** Scoring, "Dials": it looks like a change of view, but it drops the answer time the goal line set ("within 2 s"), and the goal line then opens an empty box. `Criterion.tsx:287`, `ScoringSection.tsx:40`, `GoalLine.tsx::GoalPart`. Changing the view changes no value.
3. **Loses typing.** Any box: type 0.1, Enter, go on typing 55 while it saves: the box goes back to 0.1 (`CommitInput.tsx:59`).
4. **The wrong chat.** "+ New campaign" after a start opens with the whole chat of the campaign just started, growing with each start until a reload (`useIngestFlow.ts:508`; discarding resets it, `:518`).
5. **No bounds.** temperature 9 or -1, top_p 7, max_tokens 0 are taken and Start stays open (`pipeline_params.py:101`). The bounds stand with the param, once; a provider's own narrower one stays the provider's answer.
6. **Wire words.** "patch.config.optimization.halt_at_fitness: a number ≥ 0.0 ≤ 1.0 or null or unbounded" for a typed "abc"; the caps already say "“abc” should be a number" (`SetupFields.tsx:66`). One wording for all rows, and it goes when the box holds a good value again.
7. A failed check-in turn says "re-run the check-in", but the button shows only for a degraded turn; after a key was added the red refusal stays (`IngestConversation.tsx:257`, `useIngestFlow.ts:583`).
8. Dropping a folder: "Could not reach the server. Anything you sent may not have been applied." (`Composer.tsx:46`). It says that a folder cannot be read here.
9. A prose file dropped first becomes a dataset of one row, and the real table dropped next is only read as context, with no way to swap. The table wins, whichever came first; if there is a reason against it, say it.
10. A comparison with no held-out rows tells the browser's person to add `--set config.dataset_split.bench=N` (`mint.py:679`): each reader gets the name of the control in front of them, on the channel the caps already use.
11. Two help texts end in the middle of a sentence, cut at the colon of `stops_on: p_best` (`pipeline_schema.py:831`).
12. Terminal: a path that does not exist, or a folder, is called "Invalid dataset name" (`launch.py:433`); `new` reports "unresolved fields: column.query" while the name to type is `column_query`, does not list the file's columns as the page does, and `--help` does not name `within_s`.
13. A goal of 99.999 reads "100 % right" (`GoalLine.tsx:17`).
14. A saved dataset whose `dataset.yaml` names no model (`nodes: {llm_only: {}}`, as earlier releases wrote it when the connector supplied one) answers a new start with a 422 that names a file a browser's person cannot reach (`domain/pipeline_parsing.py:593`), and `/datasets` serves `refusal: null` for it. It opens in the setup with the model's row empty, and Start says that a model has to be named. No model is guessed.

**Not yours:** keys and "Paid by", what a budget is and what a start costs, the final check. They are being changed elsewhere.

**The look stays as it is.** No new control, no moved one. Words may change; list each. Pictures before and after of 1, 2, 6 and 7, desk and phone.

**Size:** more goes than comes. No new test unless a loss would be silent and beyond undoing.

**Report** (`out/rt-setup-report`, at most 70 lines): per symptom before and after, what went, lines + and −, what stays open.
