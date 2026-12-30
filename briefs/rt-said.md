# rt-said: what a person says is used or refused, never dropped in silence

Base: `origin/base/roots75`. Read `briefs/common.md`, `briefs/roots_common.md`, root `CLAUDE.md`, `docs/architecture.md` §0, `docs/operations/datasets.md`, `docs/operations/persistence-and-state.md`. Work on `arc/rt-said`. Beside you `rt-twice` works in `domain/command_kinds.py`, `domain/pipeline_schema.py`, `domain/pipeline_overlay.py`, `application/pipeline_*.py` and the words "babysat"/"babysit" everywhere: leave those alone, and leave `assets/optimizers/` and `application/optimizers/potter/` alone, a paid test reads them.

**The root.** A door takes a word, a file or a setting, does something else with it, and says nothing. Each below was seen on a run. Reproduce it, close it where the words are read, once for every door (terminal, chat, MCP, API, embedded), and look for its siblings.
1. `edit-rows --take-out` given twice keeps only the last; `--take-out '#007'` is refused though the help shows that form.
2. A request key used again with another file answers with the first file's answer.
3. `ab` given an address that names a step ignores the step.
4. A block of a pool that can never be drawn (its field is filled by the reply form, or it names a column the dataset lacks) is left out without a word: one line at the start and in the preview, with how many and why.
5. A block that stands inside a longer one is credited for the longer one's answers (`application/bench/node_context.py`, the test by containment): credit what was drawn.
6. `launching.py::_framing_asked` pays an optimizer call for prompt fields nobody reads: send no call whose answer has no reader.
7. A truth column misspelled in a dataset file ends in a bare `KeyError`; a shipped dataset whose host cannot be reached prints a traceback: one sentence that names the column or the host, and what to do.
8. The rows of an upload shown to the check-in's model are not filed as read, so one of them may later join the test set.
9. A workbook with several sheets does not say which was read; a file opening with Excel's `sep=;` line is read as data.

**Must hold.** `offline_run.py` on base and tip identical but for legs that press one of the above, each named. Nothing moves on the page beyond a sentence that appears where nothing was said; list each such sentence, exact words.
**Size.** `package_lines` ends at or below the base: the silent paths and the special cases that go pay for the sentences.
**Rules.** One commit, two if they tell two stories. No line in `CHANGELOG.md`. `tests/journeys/` and `scripts/offline_run.py` hold your judge: do not touch them. No new test function; a row in an existing table where a loss would be silent and could not be undone. The repository is public: a weakness somebody could use against others that `v0.9.3` also has is written nowhere, say only "one finding held back, ask me".
**Report** (at most 45 lines): a table of the nine (and siblings found): before, after, exact words; what you left and why; lines + and −.
