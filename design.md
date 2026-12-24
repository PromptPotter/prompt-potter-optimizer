# ui1, the thread: one conversation holds everything

**The idea.** A campaign is a conversation with Potter: what you gave, the run as one living message, the answer, and under it whatever you ask for next. Everything in it is one kind of thing, a **box**: a line that says what it is and its one result, the content, and at most three controls. There is one place to act, the line at the bottom: press a chip that fits this moment, or type what you want to see.

## The places
1. **Home** (`#/`): the conversations, newest first, what runs now on top; the line at the bottom takes a file, a data set's name or an earlier start. On a wide screen it is the left column and never leaves.
2. **A conversation** (`#/<address>/<box>/<box>…`): the thread. Address and boxes are the link, so a link is exactly what you see.
3. **One box, full screen**: the same box, larger. Nothing else is a place: account, money, a row, a node are boxes, the account's in a conversation of its own (`#/you`).

Home to thread: press a row. Thread to home: the arrow at the top left, or Back. Box to box: press a thing in a box, it comes at the end of the thread. A box asked for twice moves to the end.

## The way back up
- Opening a box is a step in the browser's history: **Back** (the phone's own gesture) returns to where the press was, at the same scroll. The box says "from <the box>" in its line, which is the same step for the eye.
- The one bar at the top (48 points) holds the arrow home, the name, and the run's sentence of this second once the run has scrolled away. **Pressed, it unfolds the index**: every box of the thread as its one line. This one bar answers "nothing is found again" and "a live run scrolls away".
- Many candidates or rows want room: full screen on a phone, **beside the thread** on a wide one.

## One of each
- **Frame**: `Box`. Closed it is its line; open it is as tall as it needs; full screen it is larger. Controls: beside or full, away.
- **Detail of a thing**: its own box, at the end of the thread. No dialog, popover, hover card, inspector or tab strip. Consent and sign-in are the only things that stand in the way of the thread.
- **State or failure**: `Say`, one line with a tone, in the server's words, with what to do next as a chip.
- **Number**: `Fig`: the value, what it is of, its band. The answer has ONE large number: held-out right answers, start to pick; where nobody has checked yet, the search's own, and it says so.
- **List**: `List`, a pressable row with a lead, a line and a figure. **Table**: only the rows' map.
- **Chart**: `Bars`: values with their bands on one axis, grouped; the run, money, comparison and activity are all it.
- **Field**: `Field`: text, number, choice, tick, lock, laid anew when what it was read from moves.
- **Act**: `Act`: a button that files one command, says what is in flight and says the refusal under itself.

## The boxes, and which of `features.md` lives there
| box | what | features |
|---|---|---|
| `setup` | what you gave: task, data, pipeline, scoring, optimizer, limits; before Start the same box is the form with its price | 1-16, 40, 73-77, 83, 93 |
| `run` | the living message: what it does now, candidates by round as bars with bands, the race of the round, how it ended | 17-19, 21, 24, 25, 28-31, 33-35, 37, 41, 100 |
| `answer` | the better prompt, how much better, how sure, what it cost, take it away | 25, 28, 33, 43, 44, 49, 66 |
| `candidate` | one candidate: idea, change to the prompt, score against parent and start, fixed and broken rows, check, steer | 42-49, 65, 69 |
| `family` | who descends from whom, forks, what-ifs | 32, 36-39, 67, 106 |
| `nodes` | the pipeline and the optimizer's loop, the step at work lit, for any round | 20, 70, 78, 80, 102 |
| `node` | one step: purpose, prompt, settings, calls of a round | 71, 72, 81, 82 |
| `rows` | examples by difficulty, or the map of examples against candidates | 50-53, 56, 57 |
| `row`, `cell` | one example with every answer; one answer through every step | 54, 55 |
| `steer` | change prompt, settings and limits by hand and go on from it; what will run | 63, 64, 74, 76 |
| `money` | by kind, by round; the limits and how to move them | 84-88 |
| `speed` | examples and candidates at once, calls that are out | 61, 62 |
| `compare` | the held ones: who won, is it fair, for what money, next step | 94-96, 98, 99, 101 |
| `history` | every step as a mark in time; press one to see the thread as it stood | 22 |
| `take` | the prompt as text, deploy file, notebook, report, agent folder; files the run wrote | 113, 114 |
| `about` | name, group, archive, delete, size, run id, steered by hand | 68, 105, 108, 109 |
| `you` … | profile, keys, usage, activity, storage, preferences, about | 89-92, 116-126 |
The line: 58-61, 69, 110-112, 128. The list: 6, 23, 103, 104, 107, 129, 132.

## The wide screen
List 264, thread at a reading width of 680, and beside it ONE box that stays: the run until another is put there. Its place in the thread keeps its line. Nothing else is added.

## The chat host
`app/boxes/` mounts the same `Thread` with neither list nor line: chips and boxes. The browser's app is that page plus two components.

## Deleted
All of `components/` but the brand mark; every stylesheet but tokens, themes and base; `address`, `workspace`, `view-state` become one store, `lib/thread.ts`; the check-in's client machine (`useIngestFlow`) goes, since the draft the server holds is the state; three tree layouts, two setting editors, six candidate lists, the masthead, tabs, dock, hover cards.

## Doubts
- A thread is one column: comparing two boxes needs the wide screen. The phone answers only with `compare`.
- Evidence for the owner (pairs, power, factors) could end up as a long box; it stays behind folds in `compare`.
- Typed text only finds and opens things: nobody answers a question, and the line must say so rather than pretend.
