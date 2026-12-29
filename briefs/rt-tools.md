# rt-tools: a chat host reads each thing about our tools once

Base: `2a30ed5d49` on `origin/base/roots62`. Read `briefs/common.md`, `briefs/roots_common.md`, `promptpotter/application/host_surface.py`, `promptpotter/presentation/mcp/server.py`, `promptpotter/application/CLAUDE.md`, `docs/operations/` on chat hosts. Work on `arc/rt-tools`. Beside you: `rt-names` (owns `change.py`, `opt_search_point.py`, `domain/export.py`, evidence `authorship`), `rt-vars` (owns `bank.py`, `sample_measurement.py`, `children.py`, `pool.py`, and may add one field to `EditDraftPatch`).

**Why.** Every chat that connects pays for our tool list before the first word is said. Counted on the base with `HostTool.input_schema()` and `output_schema()`:
- what the tools TAKE: about 175,000 characters, some 44,000 tokens in the model's context. Four tools hold most of it, each with the whole settings tree: `edit-draft-campaign` 33,669, `mint-campaign` 30,171, `start-preview` 29,998, `open-fork-draft` 29,455;
- what they ANSWER: about 1,000,000 characters more on the wire at each listing (`hierarchy` 103,876, `hierarchy-subtree` 102,224, `draft` 97,622, and 92,309 for each of four that answer with a draft).
Small models get lost in it, slow lines wait for it, and it makes a chat dearer than the work it does.

**Root.** A setting is described in several places at once: in each tool that may write one, and again in the served rows of a draft (`SetupRow`: title, path, unit, bounds, choices), which is the one that says what may be written HERE. The rows are the description. So a tool takes a setting by its path and a value, and the tree is written nowhere else in the list. First measure and say who reads an output schema: a client in this repo, the page a host draws, a test, the host's model. What nobody reads is not sent; if something reads it, say what and keep it there alone.

**Must hold.**
- The same acts stay possible from a chat, each refused with the same words as today, naming the path, what it takes and how to read the rows. A wrong path answers with the near ones. A chat that sends the nested shape of today is a second way: it goes.
- One shape for all doors where that shrinks: if the page, the terminal and the API can send a setting by its path too, the patch model is one flat list for all; if that grows the package or touches the page's behaviour, stop at the host's door and say so.
- `ts-types` stays in step; the page looks and acts as before.
- No draft, run, request or key moves. The digests equal the base.
**Aim.** What the tools take at most 60,000 characters, no single tool above 6,000; what they answer near none. **Size.** `promptpotter/` does not grow.

**Show.** The table, tool by tool, before and after. A whole session through the host's door with a stand-in for the chat, offline: open a check-in, read its rows, set three settings (a number, a choice, a nested one), one wrong path, one wrong value, start preview, start. The time and the bytes of one listing, before and after, five times each.
**Rules.** One commit. No line in `CHANGELOG.md`. The author of a change never writes its judge (`tests/CLAUDE.md` § The holdout). No new test unless a loss is silent and cannot be undone. The repository is public: a weakness somebody could use that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 50 lines).
