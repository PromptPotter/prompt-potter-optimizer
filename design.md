# ui4: one picture

**The idea.** A run is one image: columns are candidates in the order they were born, grouped by round; bands
are the score with its doubt and the line of descent through it, every row's answer as a field of cells, the
money, the clock. One cursor runs through all bands. Whatever is under it or picked is said by ONE document
form, below the picture on a phone and beside it on a wide screen.

## Places, and how one gets from each to each

Every step is an address, so every step is a link and Back is "farther".

| level | address | what is drawn |
|---|---|---|
| all runs | `;open=all` | every campaign a strip: name, what came out, its line of leaders small |
| run | `#/<campaign or cycle>` | the whole picture at the width of the screen |
| round | `;round=3` | that round fills the width |
| the gap before it | `;open=steps.3` | the optimizer's calls, node by node, between two rounds |
| candidate | `/r4/<arm>` | its column wide enough to read rows; its document |
| cell | `;open=cell.<answer>` | question, answer, truth as text, and how it got there |

Beside those: `#/new` and a draft's sheet, `;open=<kind>` for a document that is no candidate (`rows`, `row`,
`node`, `bill`, `limits`, `log`, `files`, `compare`, `steer`, `account`), `;at=` a moment, `;pin=` a run laid
beneath another, `;lens=` and `;samples=` a what-if. Closer and farther: press, `+` and `-`, pinch, ctrl and
wheel. Arrows walk the cursor, Enter picks, Escape goes one step out.

## One of each

- **Frame**: `studio/Studio`: a bar, the sentence, the picture, the document, the run's own controls at the foot.
- **Detail**: `doc/parts::Doc`: a sentence, the change or the text, the numbers that matter, what one can do.
- **State and failure**: `ReadState` over the read cache, `FailureLine` and `Said` in the server's words.
- **Number**: `Num`, a served figure with its band; `Pair`, one against another.
- **List**: `Rows`: a label, a value, a note, a press. `Fold` for what is rarely asked.
- **Chart**: the picture. A strip in the list, a lane in a comparison and the chat box are the same drawing.

## Where the features live

- The better prompt, how sure, copy: the sentence. What it changed, held-out grade, branches: Result.
- Candidates, change, parent, why it was stopped, a check on fresh rows: the score band, then its document.
- Examples, hardest first, by answer wanted, by what changed: the field of cells, then row and cell.
- The optimizer's nodes and calls: the gap between two rounds. Both pipelines, their prompts and knobs: Pipeline.
- A hand edit, a fork and its limits: a candidate, "Continue from here".
- Pause, go on, one round, skip, speed: the foot of the page, at the thumb.
- Money: the cost band, then the bill. Time: the clock band, or a step in the Log.
- Comparing: strips above one another on one axis; the statistics in the Compare document's folds.
- Self-optimization: a cell is a whole run, a press opens its own picture.
- New run: one sheet of folds, what is still open standing over Start. Account, keys, usage, storage: one sheet.

## Deleted

`components/{candidates,chat,criterion,dashboard,files,ingest,measurements,node-surface,onboarding,pipeline,
searchpoint,shell,login,stage,boxes}`, most of `components/ui`, `app/styles/domains`, and the derivations only
they read. The data layer (`lib/api`, `read-cache`, `live-stream`, `workspace`) stays.

**The tokens have another scale**: five text sizes for nine (12, 14, 17, 22, and 28 to 40 for the one sentence),
fixed spaces of 4, 8, 12, 16, 24 and 40, three grounds, two inks, one line; oxblood is a token of its own, and
the cells and the cost band have their inks. Mirror them in `BRAND.md` of the site if this design is taken.

## Doubts

- A newcomer meets a picture, not a story: so the sentence comes first and is the largest thing on the screen.
- A cell of 3 px is no target for a thumb: a press picks the column and row under it, and closer widens both.
- 200 candidates by 300 rows: one path a class, cut to the window. Measured in `report.md`; the first frame of
  opening a candidate is the weak spot.
- No arranging of windows: some like it, and this idea has nothing to arrange.
