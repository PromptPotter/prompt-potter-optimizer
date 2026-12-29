# rt-begin: the start says who wrote it, by the same fact as every edit

Base: `9cbadf7132` on `origin/base/roots63`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/domain/change.py`, `promptpotter/domain/opt_search_point.py` (`Author`, `Variation`), `promptpotter/application/origin.py`, `promptpotter/application/datasets/prompts.py` (`StartLayer`, `StartingPrompts`), `promptpotter/domain/origin_provenance.py`, `promptpotter/application/CLAUDE.md`, `docs/decisions.md` § 0013. Work on `arc/rt-begin`. Beside you: `rt-vars` (owns `bank.py`, `sample_measurement.py`, `children.py`, `pool.py`, and one field of `EditDraftPatch`), `rt-shape` (owns `bench/line.py`, `evidence/head_to_head.py`, `domain/cycle_state.py`, `domain/job.py`, `domain/records/box.py`, `domain/failures.py`, `domain/search_point.py`), `rt-where` (owns `application/hierarchy_*.py`, `webapp/lib/`).

**Why.** Since `9cbadf7132` one value says who wrote an edit (`Author`: a person or an optimizer step). A run's START is still told by an older second way: `StartLayer`, `StartingPrompts.laid_by` and `_START_LAYER_LINEAGE` hold three fixed sentences, and a start prompt that the check-in's model wrote is filed as if the person had written it. A name not recorded now can never be recovered.

**Root.** The start is a row of edits like any other candidate's: what the backend serves, what the dataset lays over it, what the check-in's model writes, what a person types, hands in as a file, or takes over from another campaign. Each is a `Variation` with its `Author`, filed where the text is laid, never guessed later. `Author.kind` gains what is missing: the check-in's model · the dataset · the backend · another campaign (its address). `changed_from` and `author_said` then say the start with no code of their own.

**What a person reads**, the same on the page, in the terminal and to a chat:
- `Written by the check-in (deepseek-v4.1-flash-1214); 1 line changed by you, through the page.`
- `Served by the backend.` · `Laid by the dataset over what the backend serves.` · `Written by you, handed in as start.txt.` · `Taken from <campaign>, C2.3, written by l1_generate (…).`
- A file handed out and a reader of a shared run are told "a person", never a name.

**What goes.** `_START_LAYER_LINEAGE`, `StartLayer` and `StartingPrompts.laid_by` as sentences of their own. `Provenance` keeps its one question, "is this settled", and answers no longer who wrote it. A field that only carried the old sentence goes with it.
**Not in this chain:** editing a draft at the gate, the rename of "babysat". No new surface on the page: the sentence stands where a candidate's stands today.
**Must hold.** What any optimizer step is sent and what the loop decides, equal byte for byte to the base; `behaviour_keys.json` unmoved. Say which stored shapes move.
**Size.** At most +40 lines in `promptpotter/` net. If it does not fit, stop and say where it goes over: a result, not a fault.
**Show.** Offline, as text: a start served by the backend; one a dataset lays; one the check-in's model wrote and a person then changed by one line; a prompt handed in as a file; a duplicate of a finished candidate; the second of these read by a reader of a shared run and in the files handed out. Pictures of the candidate page of the start only, base beside tip, desk and phone, dark.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test unless a loss is silent and cannot be undone; the author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 50 lines).
