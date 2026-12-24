# ui4 — one picture

**The idea.** A run is one image: columns are candidates in the order they were born, grouped by round; bands
are the score with its band of doubt, the line of descent drawn through it, every row's answer as a field of
cells, the money, the clock. One cursor runs through all bands. Whatever is under it or picked is said by ONE
document form, below the picture on a phone and beside it on a wide screen.

## Places, and how one gets from each to each

The zoom level IS the served address, so every step is a link and Back is "farther".

| level | address | what is drawn |
|---|---|---|
| all runs | `#/` | every campaign a strip: name, what came out, its score line small |
| run | `#/<campaign or cycle>` | the whole picture at the width of the screen |
| round | `…/r3` | that round fills the width; the gap before it can open: the optimizer's calls |
| candidate | `…/r3/<arm>` | its document; closer, its column wide enough to read answers |
| cell | `…;cell=<answer>` | question, answer, truth as text |

Beside those: `#/new` and `#/d/<draft>` (the same empty sheet, being set up), `;open=<doc>` for a document that
is no candidate (`row`, `node`, `bill`, `log`, `files`, `run`), `;at=` a moment, `;pin=` a run laid beneath
another (comparing), `#/;open=account`. Closer/farther: press, `+`/`-`, pinch, ctrl-wheel. Arrows walk the cursor,
Enter picks, Escape goes one step out.

## One of each

- **Frame**: `Studio` — a 48px bar, the sentence, the picture, the document, the transport. Nothing else frames.
- **Detail**: `Doc` — a sentence, the change or the text, the numbers that matter, what one can do. Every subject.
- **State/failure**: `Read` (one wrapper over the read cache) and `Failure` (the server's words, what to do next).
- **Number**: `Num` renders a served figure and its band; nothing is formatted twice.
- **List**: `Rows` — a label, a value, a note, a press. Knobs, files, steps, rows, keys, bills.
- **Chart**: the picture. There is no other; a strip is the same drawing with fewer bands.

## Where the features live

- Better prompt, copy, how sure, cost: the sentence and the run's document, first screen.
- Candidates, change, parents, statistics, why it was stopped: score band → candidate document.
- Rows/heatmap/samples, hardest first, by class of answer, never/partly/always right: field band → row and cell.
- Optimizer nodes, prompts, calls: the gap between two rounds → node document. Target pipeline: run document.
- Knobs, prompts edited, fork, its limits: candidate document → "Change it and go on from here".
- Pause, resume, step, skip, speed, caps: the transport, always at the thumb.
- Money: cost band → bill document. Time travel: clock band → `at`. Log: document. Files, exports: document.
- Self-optimization: columns are optimizer settings, a cell is a whole run, a press opens its own picture.
- New run, upload, questions, setup, price: the empty sheet. Account, keys, tokens, usage: document.

## Deleted

All of `components/{candidates,chat,criterion,dashboard,files,measurements,node-surface,pipeline,searchpoint,shell,
stage,boxes,ingest,account}`, most of `components/ui`, `app/styles/domains`, and the `lib/derivations` only they
read. The data layer (`lib/api`, `read-cache`, `live-stream`, `workspace`) stays; `address.ts` loses its views.

## Doubts

- A newcomer meets a picture, not a sentence: so the sentence comes first and is the largest thing on screen.
- 3px cells cannot be pressed by a thumb: a press picks the column and row under it, and closer widens both.
- 200 candidates by 300 rows: one path a class, clipped to the window; measure it.
- No arranging of windows: the owner likes it, the one-picture idea has no panes to arrange.
