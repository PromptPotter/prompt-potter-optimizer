# ui2: the desk

**The idea.** Everything the app can show is a window over one subject, and one small window manager carries them all: docked, tabbed, floating, or out in a browser window of its own. One pick (a candidate, a round, a row, a step) moves every window that follows; a pinned window stays, so two pinned windows of a kind side by side are the comparison. A first visitor sees one window that answers their question and never has to learn that windows move.

## What the desk shows first, and why
One window, **Result**: what came out, how sure that is, the better prompt, what to do next. While the run works the same window shows **the race**. It is the only window all three readers need, so it is the default at both sizes; a wide screen lays it in two columns, the outcome and the prompt. Every other window opens *from a thing on screen* (press a bar, a row, a step, the bill) or from the one **Open** menu, which says what each window answers, in the order people need them.

## The places (window kinds), and how one gets there
| kind | answers | opens from |
|---|---|---|
| `run` Result | what came out; what is happening now; before there is a result, setting the run up | default; New run in the bar |
| `race` Candidates | who wins, round by round; family; time | the wide desk, Open |
| `why` Candidate | its idea, its change, rows it fixed and broke, acts | any bar, row or name of a candidate |
| `rows` Examples | which examples still fail, as a list or a map | "still fail" in Result, Open |
| `answer` Answer | one answer through every step | a row or a square |
| `nodes` Pipeline | the steps from question to answer, and the optimizer's loop | the strip in Result, Open |
| `node` Step | one step's prompt, knobs, calls | a step |
| `money` Money | the bill by kind and by round; limits | the bill in the bar |
| `compare` Compare | several runs or optimizers, who won, is it fair | Open, a run of a comparison |
| `steer` Change by hand | a hand edit and the fork it starts | a candidate |
| `log` Log | every step of the run in sentences; its files | Open |
| `runs` Runs | all campaigns, by what came out | the name in the bar |
| `account` Account | keys, usage, storage, profile | the face in the bar |

## The one of each
- **Frame**: `desk/Desk.tsx`. A heading (grip, subject and its one result, at most three controls, then out, full, close) over a body that scrolls. The app itself has one bar of 48 points: run, state with its one verb, bill, Open, account.
- **Layout**: `lib/desk.ts`, pure: a tree of splits, tab groups and windows, plus floats; spelled in the address, so a link is a layout. Named layouts live on the device. Three come along: Watch, Study, Compare.
- **Detail**: a window. No drawer, popover or hover card holds content; a dialog is left only for consent and for confirming that something is destroyed.
- **State and failure**: `ReadState` (kept), in the window it happened in, in the server's words.
- **Number**: `Num`: the value, its band in quiet ink, then against what, in words. One per window heading.
- **List**: `ui/Rows` (kept, windowed) through one skin. **Chart**: one plot over rounds with lanes.
- **Pick**: the address's pick, round and window key are the only selections. A pinned window reads the same hooks through a subject of its own.

## Phone
The same tree flattened in reading order: one window at a time, a strip of the open ones at the thumb, a swipe between neighbours. What is opened from a lone window lands right after it, so going back is one swipe.

## Where the groups of `features.md` live
Start 1-16 `run` · watch 17-27 `run`, `race`, `log`, the bar · who wins 28-40 `run`, `race` · one candidate 41-49 `why` · rows 50-57 `rows`, `answer` · steer 58-69 the bar, `why`, `steer` · pipeline 70-78 `nodes`, `node` · optimizer 79-83 `nodes`, `node`, `run` · money 84-92 `money`, `account` · compare 93-99 `compare` and pins · self 100-102 `race`, `runs`, `nodes` · campaigns and files 103-116 `runs`, `log` · account 117-128 `account` · trouble 129-132 a line under the bar, or the window it concerns · host 133 `/boxes/` stacks the same windows.

## What is deleted
The rail, the masthead, the view columns and tabs, the presets, the dock and the drawers of `shell/`; the run item and the cards of the chat; the freed lineage tree and the second and third lists of candidates; the round table of `files/`; most drawers of `searchpoint/`; their styles; `views` in the address.
Kept, against the first plan: `ui/Pane` as the inner frame of a few old surfaces, the plot under "All on one scale" in Candidates, the conversation that sets a run up, the graph's geometry. They were good enough to re-house and are the next to go.
Dropped features, each marked "question" in the list: 111 (typing a view's name), 127 (switches that do nothing), 97 (a verdict that opens by itself), 37 (a second way into 36), 115 (a round's file as a table), 126 (the record for machines on the about page).

## Doubts
1. A window manager is a tax on people who want one answer: hence one window first, and "Open" says what a window answers.
2. Pop out needs a second browser window; both read the same server feed. Where the browser blocks it, the window floats instead and says so.
3. A pinned window reads its own run: one more dashboard read, never a stream per window.
4. Setting up a run keeps today's flow machine (`useIngestFlow`), re-housed; rewriting it is the next root, not this one.
5. A pinned window is never covered: a new one stands next to it, which on a small laptop makes three narrow columns.
