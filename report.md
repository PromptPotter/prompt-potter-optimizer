# ui1, the thread: one conversation holds everything

**The idea.** A campaign is a conversation with Potter. Everything in it is one kind of thing, a **box**: a question, its one-line answer, the content, at most three controls. The only place to act is the line at the bottom: a press that fits this moment, or a few typed words that find any box. The list of campaigns is the list of conversations.

**What is where.** A conversation opens with three boxes: *What did I give?*, *How is it going?*, *What came out?* Whatever you ask next (why, the steps, the examples, the cost, a comparison, change it by hand) comes as another box at the end; asked twice, it moves to the end. Account, keys and money are a conversation of their own ("You"). Phone: one column, a box can take the whole screen. Wide: list, thread at reading width, ONE box beside it.

**How a person gets back up.** Three plain ways: *Back up to where you asked* in every box opened from another (the same step as the phone's Back, same scroll); the name in the top bar unfolds every box as its question and answer; the address holds every open box, so a link or a reload stands as it was.
**The three failures.** Nothing found again: the index under the name. Many rows want room: full screen on the phone, beside on the wide screen. A live run scrolls away: its sentence moves into the top bar.

**Lines** (`count.sh`): 34,438 in 334 files → **9,650 in 80 files**.

| before | | after | |
|---|---|---|---|
| lib | 8,059 | lib | 3,683 |
| components, 18 folders | 23,850 | components/boxes | 3,719 |
| app | 2,529 | other components, brand mark included | 1,847 |
| | | app | 401 |

**Coverage** (`coverage.md`): of 133 entries 101 built, 24 partly, 8 dropped. Core: 41 built, 4 partly, none dropped.
**Dropped, and why.** 26 drafts for a waiting run: no page sets a run to wait. 27 `/stage/`: the run box at full screen shows the same. 30 what the bars show: one measure, the server's. 110 sets of views and tabs: ended by the idea. 37, 97, 115, 127 were questions: a second way into 36, a window that opened by itself, a round drawn twice, presses that did nothing.

**Server changes: words, and one list of names.** Plainer sentences in `domain/phases.py`, `arm_reading.py`, `round_ending.py`, `paired_reading.py` (new `sentence` for a lift), `scoring.py`, `cell_rows.py`, `datasets/origin_readiness.py`, and the end-of-rounds detail in `runner/loop.py`. `application/host_surface.py`: a chat host now draws `answer, run, money, rows, nodes`. The labels an optimizer prompt prints were left alone, but potter's key in `behaviour_keys.json` moved: it covers whole modules, words included. I did not compare a run's traces with the base.
Also gone: the maker-icon script, its files and its check; npm `simple-icons` and `@tanstack/react-virtual`. No new dependency.

**Checks.** Web: typecheck, lint, 11 tests, build pass. Python: mypy, pytest, the offline run, journeys, served values and the rest pass. **Three checks stay red, all from the design:**
- `surface-ledger`: 90 served properties are read nowhere (ceiling 3), 59 fields written and never read (ceiling 1). They fed the old views. Removing them is a server change larger than this brief; I did not raise the ceiling.
- `doc-claims`, `instruction-files`: `docs/specs/roadmap.md`, `docs/specs/webapp-v2.md` and the `CLAUDE.md` files of `webapp`, `webapp/lib`, `webapp/app` and `infrastructure/store` name files that are gone. The rules were to stay as they are.
- `ruff` also complains here, only about the uncommitted stage script.

**Rules this design ends** (`webapp/CLAUDE.md`): I12 (masthead glance, pane, detail; open views as columns; `ui/Pane`), `components/criterion/Criterion` as the one rendering, `useRegistry`, `view-state.ts` and `workspace.tsx` as the stores, the chat's `step` and `run` items. In `webapp/lib`: picks, pins and view keys. In `webapp/app`: the style sheets under `domains/`.

**The passes over the pictures**
1. Numbers were said twice, no next act was offered, trouble was told three times, links did not land.
2. Range lines on the bars, order inside *Why*, unchanged prompt parts hidden, "Right/Wrong" for "Hit/Miss", maker icons removed.
3. Links land on their box and unfold it, a live run stays on its newest round, one spend figure, "It is done".
4. The wide live thread is no longer empty, a yes or no is asked once, a set-up can be thrown away; a missing space in the comparison.

**Pictures.** `asked` is `ask` once the questions are answered, with price and Start; `node` is one optimizer step with its prompt. Two moments lack something:
- **`self` has no picture**: the stage holds no self-optimizing run, so that page was never seen with data.
- `box` is a stand-in chat page I wrote, not a real chat app.

**Unfinished.** The steps are a numbered list, not a graph; nested pipelines are named, not drawn. Not every measured quantity from start to own value (47). No table of all calls that are out (62). Keyboard use was checked in code, not with a screen reader. While several runs work, a page on the stage server can stand on "Reading this conversation" for over six seconds.

**My own hardest criticism.** On a wide screen the run is said twice: a closed line in the thread, the open box beside it. The study of candidates is the weak place: comparing is a stack of folds, and the map of examples became marks on rows, which reads well for twenty candidates and badly for a hundred. Some served sentences still speak to engineers: "cell", `clamp(label_match(…))` on the set-up page, just where a newcomer decides to press Start. The typed line finds things but answers nothing, and "Ask for anything here" promises more than that.
