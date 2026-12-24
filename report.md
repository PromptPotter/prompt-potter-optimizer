# ui4: one picture

Base `276af8ceb`. App: `arc/ui4`, 8 commits. Pictures and films from the stage; no paid call.

**The idea.** A run is one image: columns are candidates in the order they were born, grouped by round; its bands are the score with its doubt, the descent, every answer as a cell, the money, the clock. Going closer shows more of the same image, and each step is an address. Whatever is under the cursor is said by one form of document, below the picture on a phone and beside it on a wide screen.

**What is where** (`design.md` in full; `coverage.md` entry by entry)
- Foot of the page: what the run does now, pause, go on, one more round, speed and limits.
- Above the picture: one sentence with the result and how sure it is, and the best prompt to copy.
- Documents: Result, Examples, Optimizer, Pipeline, Money, Log, Compare; and candidate, round, row, answer, step.
- List of all runs, New run and Account are the same sheet without a picture.

**Lines** (`count.sh`), before → after: 34,438 → 13,791 (−60%); files 334 → 143.

| before | after |
|---|---|
| lib 8,059 · components/ui 4,857 · app 2,529 · account 1,686 · brand 110 | lib 6,460 · ui 733 · app 659 · account 633 · brand 110 |
| shell 3,165 · dashboard 459 · stage 75 · boxes 29 · login 96 | studio 493 · list 284 |
| candidates 2,757 · measurements 635 | picture 1,024 |
| searchpoint 2,824 · files 373 · criterion 124 | doc 2,081 |
| node-surface 2,843 · pipeline 1,562 | node 670 |
| ingest 1,467 · chat 636 · onboarding 152 | start 644 |

**Coverage**: 121 built, 7 in part, 6 dropped, of the 134 entries `features.md` holds since 24 December, 23:34. All 45 core entries are built. Dropped whole: 37, 97, 111, 115, 127 (marked "question") and **110, arranging views side by side**, which this idea has no use for: there is one picture. In part: 30, 57, 85, 86, 105, 106, 124.

**What the server serves differently**: nothing. No dependency was added. The tokens have a new, shorter scale (`design.md`).

**Reworks.** 1: labels collided at 390, the gap between rounds was empty, so bands got room by zoom and the gap holds the optimizer's calls. 2: comparing was a table, now runs lie above one another on one axis. 3: runs of runs open each inner run; the chat box has the picture's height. 4: the run bar lost what the run waits for, so it came back; what-if goes on for real; unused code went. 5: before any lead the page said nothing useful; now it offers the start to read. The Start bar stood above the bottom edge with rows showing under it: mended.

**Checks.** `gate.py --web` green (build, types, eslint, lockfile, vitest 12 facts, vendor marks), `size-tokens` green. One test went, `candidates/__tests__/series.test.ts`, with the bar chart it held; the irreversible-send facts stand.
`doc-claims` is **red with 15 claims**, all about the old structure and left as the brief says. This design ends, in `components/CLAUDE.md`: the shell and Pane columns, one table core, two `role="table"`, one tree, `ui/Plot` and its lanes, `ui/press::ownPress`, `measured` columns, the lineage layout, and the `.note-failure.` count (10 now); in `app/CLAUDE.md`: `styles/domains`; in `webapp/CLAUDE.md`: I12's Pane and masthead, `Criterion`, the chat thread's steps. `docs/specs/webapp-v2.md` (3) and `roadmap.md` (1, not mine to edit) name deleted symbols.

**Measured** (headless, software rendering; phone at a quarter of the CPU). Largest stage run, 21 candidates: 227 to 286 elements, a frame every 16 ms under the cursor. Made up, 201 candidates by 300 rows: 1,809 elements for 60,000 cells; median 28 ms a frame on the phone, 17 ms on the desktop.

**Not finished**
- Opening a candidate at 201 by 300 costs one frame of about half a second.
- A what-if lists its new values and leader, but does not redraw the picture's dots.
- `vendor-marks.generated.ts` is no longer used by the app; its generator and check still hold it.
- The live answers' read slows as one dataset's archive grows. On the stage with some 15 more runs on one dataset and two in flight it took 8 to over 15 s, against 2 s on a fresh stage: the difficulty scale is worked out anew over the whole archive after each write (`measurement_log.py::_dataset_view`, `difficulty.py::calibrate_delta_ruler`). The picture then shows scores with no answers below them, and does not say it is behind. The root is the server's, untouched here.

**My hardest criticism**
- The picture answers "what happened" before a newcomer has asked it. The sentence carries them; the image earns its place on the second visit.
- On a phone the picture takes half of the screen, so every document begins below the fold.
- The server's words are the engine's: "Round 3: moved, uncrowned", "l1 critique·r1", "sample look-ahead depth 1 per candidate" stand on the first screen of a live run. They need rewording where they are served.
- A run of runs is all oxblood when nothing scored: the cells say "wrong" of a whole run, by its served status.
- Cells are 3 to 9 px high. A thumb picks a column, then a row by going closer; nobody will guess that without the keys or a pinch.
- The document tabs clip at 390 (they scroll), and so do the account's.
