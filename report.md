# ui2: the desk

**The idea.** Everything the app can show is a window on one run, and one small window manager carries them all: docked, in tabs, floating, full, or out in a browser window of its own. One pick (a candidate, a round, an example, a step) moves every window that follows; a pinned window stays, so a pinned one and a following one side by side are a comparison. A newcomer gets one window, Result, and never has to learn that windows move.

**Read first:** `shots/answer-390.png`, `shots/answer-1440.png`, `films/live-390.webm`; then `shots/study-1440.png` for the desk in use.

## What is where
- Thirteen windows: Result, Candidates, Candidate, Examples, Answer, Pipeline, Step, Change by hand, Money, Compare, Log, Runs, Account. Setting up a run is Result's place before there is a result. The table is in `design.md`, every feature in `coverage.md` (128 built, 6 dropped, none only placed).
- One bar: the run (press: all runs), its state and one verb, the bill, Open, New run. Open lists the windows by the question each answers, then Watch, Study, Compare and the arrangements you kept.
- One heading a window: grip, subject and its one result, at most three controls. The address holds the desk (`;desk=`), so a link is an arrangement.
- A phone shows the same tree one window at a time: swipe, or its word at the thumb.

## Lines (`count.sh`, tests and generated files left out)
| folder | before | after | | folder | before | after |
|---|---|---|---|---|---|---|
| lib | 8059 | 8258 | | dashboard | 459 | 440 |
| ui | 4857 | 4455 | | files | 373 | 242 |
| shell | 3165 | 1738 | | chat | 636 | 241 |
| node-surface | 2843 | 2475 | | windows | 0 | 1084 |
| searchpoint | 2824 | 2046 | | desk | 0 | 683 |
| candidates | 2757 | 1596 | | measurements | 635 | 604 |
| app (mostly styles) | 2529 | 1955 | | pipeline | 1562 | 1563 |
| account | 1686 | 1481 | | ingest | 1467 | 1355 |
| onboarding, criterion, brand, login, stage, boxes | 586 | 619 | | **all** | **34438** | **30835** |

## Dropped, each marked "question" in the list
111 typing a view's name (Open says it better) · 127 three switches that did nothing · 97 the verdict that opened by itself (it stands in Compare) · 37 a second way into 36 · 115 a round's file as a table (the text stays; Candidates shows it) · 126 the machine's copy of the "about" record (a sentence stays). Also gone: hover cards on the run list, the freed lineage tree beside the paired one, and deleting never-run forks one by one (one press deletes them all).

## The server
Nothing changed. No route, no field, no new dependency.

## What the passes changed
1. Tables lost their cards and uppercase; copying the prompt became the first act; candidates are listed by their idea; an example shows its question first.
2. A step shows its prompt before its settings; the pipeline lies flat; one drawing of the family; workshop words replaced.
3. Set-up designed; Compare is one line each with its range; repeated numbers and banners removed; the run list says what came out.
4. "Better" is said only where the range says so; a run being read no longer says "Starting"; the bars explain why they differ from the result; every before and after answer is filled; one list of candidates everywhere.
5. Pinning tried by hand: the next pick covered the pinned window. Now nothing covers a pinned window.

## Checked
Build, typecheck and lint pass (lint: one warning that was there before); 13 web tests pass, none was deleted. In a real browser: dock by mouse and keys, tab, float, resize, pop out and back, pin, keep an arrangement, open its link in a fresh browser, swipe. The full gate was not run, as asked. No press was tried against a paid provider.

## Rules in `webapp/CLAUDE.md` and `components/CLAUDE.md` this design ends
I12 (glance, pane, detail; views as columns); the masthead as the one place for "where is this run" (now the bar); `PaneColumn` and Pane's detail slot; the `run` item in the chat thread; the sidebar and its filter; `Forest` and `TreePairing`; the `⋯` toolbar fold. I left the text alone, so those lines and the probes under them now describe files that are gone.

## Not finished
- Real devices: I looked only at Chromium in a phone's size. No Safari, no Firefox, no screen reader.
- The set-up still runs on the old flow machine; Pipeline, Examples and the plot inside Candidates' fold "All on one scale" are old parts in new frames.
- Browser Back leaves the app instead of undoing a window.
- The stage kit: not mended. Its `shoot.mjs` presses the old controls, so I drove its functions with a script of my own, not handed in. The films precede the last two small fixes (a space in Compare, pinning); neither shows in Result.

## My hardest criticism
It is 10% smaller, not much smaller. A window manager let me re-house old surfaces when I should have rewritten them, and it shows two presses down: Compare still prints the server's paragraphs, Examples still says "fitness" and "Predicted", Money's caps read like a ledger. Result is the design; the desk around it is a good frame that most people will use for one window. If you take one thing, take Result and the one-pick rule, then ask whether docking earns its 683 lines.
