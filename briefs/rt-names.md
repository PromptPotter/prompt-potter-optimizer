# rt-names: every changed line says who wrote it

Base: `6757de0f02` on `origin/base/roots60`. Read `briefs/common.md`, `briefs/roots_common.md`, `docs/decisions.md` § 0005, § 0009, § 0013, `promptpotter/domain/change.py`, `promptpotter/domain/opt_search_point.py`, `promptpotter/domain/cycle_state.py` (`hands`), `promptpotter/application/CLAUDE.md`. Work on `arc/rt-names`. Beside you: `rt-brought` (owns `draft_*.py`, `checkin_files.py`, `origin_resolve.py`, `task_context.py`), `rt-read` (owns `tabular_ingest.py`, `answer_text.py`, `matchers.py`): touch none of theirs.

**Why.** Who wrote a prompt is answered in four places, each its own way, and they can disagree: `change.py::_writer` ("written by you" by the last edit alone, "you" to any reader), `Variation.mode` with `OPERATOR_SOURCE`, `IndividualLineage.source` and `.author` (first writer, last writer), evidence `authorship` (first writer, on no page). None knows by which door a person came, nor which model a step used, nor that one line of a drafted prompt was changed by somebody else.

**One fact.** `Author`, one small value: a person (account, door, the chat host's own name where it was given) · an optimizer step (its name, its model) · the check-in's model · the dataset · the backend · another campaign (its address). It stands on the edit (`Variation`), taken from the press or the call that made the edit, never typed. Reuse what `hands` already reads off a press (`command_reading.py`): a second way to say "who pressed" is a failure of this chain. Everything else is a read of it.

**What a person reads**, the same lines on the page, in the terminal and to a chat host:
```
C2.3   changed against C1.1
  − Answer with the category name.
  + Answer with the exact category name, nothing else.   you, through Claude Desktop
  + If two categories fit, take the narrower one.        l1_generate, gpt-oss-120b
Drafted by l1_generate (gpt-oss-120b); 1 line changed by you, through Claude Desktop, in round 2.
```
- "You" only to the account that did it; a reader of a shared run reads "a person". Say "through Claude", never "Claude had the idea": who sent a text is known, who thought of it is not.
- One author for the whole change: said once below, on no line. Several: at the end of each line. On a phone the name goes under the line.
- "Taken from C1.4, written by l1_generate" for a crossover; a block out of a pool names its set and block.
- A file handed out (`optimized.txt`, the report, an export) says "a person, through <door>"; names stay inside the account.
- It rides `one way to show changes` (the minus and plus lines there are); no second diff.

**What goes.** `OPERATOR_SOURCE`; `IndividualLineage.source` beside `.author` (one read); evidence `authorship`; `Reelection.by` storing an optimizer layer as if it were a person; `RoundActivity.members` where the authors say it. `origin.py::_START_LAYER_LINEAGE`, `StartLayer` and `StartingPrompts.laid_by` are the START's writers: a landing of its own after `rt-brought`, so leave them, and leave them one shape to move to.

**Not in this chain:** editing a draft at the gate, the start's writers, the rename of "babysat".
**Must hold.** What any optimizer step is sent, and what the loop decides, equal byte for byte to the base; `behaviour_keys.json` unmoved (a step's own `variation_mode` lines stay what they are). Say which stored shapes move.
**Size.** At most +60 lines in `promptpotter/` net. If it does not fit, stop and say where it goes over: a result, not a fault.
**Show.** Offline: a candidate a step drafted; one a person wrote at a declared gate; one drafted and then changed; a crossover; a block's child; the same candidate read by its owner and by a reader of a shared run. Pictures, base beside tip, desk and phone, dark: the candidate's page, the tree, the comparison. The operator sees them before it lands.
**Rules.** One commit. No line in `CHANGELOG.md`. No new test unless a loss is silent and cannot be undone; the author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 60 lines).
