# ui6 — The prompt is the page

**The idea.** A run is a text that gets better, so the page of a run *is* that text: your prompt, large, with
every sentence the optimizer added standing in full ink and marked at its edge. Press a sentence and the sheet
beside it says who wrote it, on what evidence, and which of your examples it fixed or broke. Everything else in
the product (a race of candidates, a pipeline step, the optimizer's own prompts, the money) is another sheet
laid beside the last one, opened by pressing the thing it is about.

## Places and moving
There are two places and one gesture.
- **Runs** (`#/`): every run as one line that says what came out, and one field to start a new one.
- **A run** (`#/<address>`): the document. A set-up not yet started (`#/d/<draft>`) is the same document, still
  being written: the same prompt, the questions as lines above it, Start in the same bar.
- **The gesture:** press a thing, its sheet opens beside what you pressed. The stack is the address
  (`#/<run>/r4/<version>/row=<answer>`), so a link shows exactly it and the browser's Back closes the last sheet.
- Phone: one sheet at a time, pushed over, back at top left. Wide: the run and the last one or two sheets side by
  side; with nothing open the run keeps a companion (live: the race; finished: the versions), never blank paper.
- **The bar** at the foot of a run holds the next act in words (Pause · Resume · Use this prompt) and `…` with the rest.

## The few parts
| part | the ONE | used for |
|---|---|---|
| `Sheet` | frame | every place: title, back/close, body, foot. No card inside it, only rules and space |
| `Line` | list row | mark · sentence · one number · optional strip; opens a sheet. Runs, versions, rows, steps, bills, files |
| `Text` | text with marks | a prompt, an answer, an optimizer's prompt: kept words quiet, new words in ink, struck words folded |
| `Track` | chart | a 0–100 % line with point, band and the start's tick; stacked it is every comparison there is |
| `Strip` | example squares | right · wrong · failed · not asked yet, in one order everywhere; fills while it runs; stacked it is the map |
| `Said` | state and failure | waiting, empty, gone, refused: the server's words, its next step as a button |
| `Fold` | depth | the exact term, the band, the raw value: one press, in place |

## The eight jobs, smallest complete form on a phone
1. **Get a better prompt**: the document. Two numbers above it (your prompt → this one), the text, *Copy the prompt*.
2. **See that it works, worth waiting?** Live: the sentences being tried now, each a line whose strip fills; the ones
   dropped fade with their reason; one line says what it is doing, one what it has cost.
3. **Trust it**: one sentence under the two numbers, in the served side and band, with its Track. Fold: the exact terms.
4. **Understand why**: press a sentence → its version: the change, the example it cites, rows fixed and rows broken.
5. **Make it do something else**: any prompt can be typed in where it stands. The bar turns to *Run this*, the numbers
   to `?`, and the server says what will run. Knobs edit the same way on a step's sheet.
6. **Money in hand**: `$0.02 of $2.00` in the run's fact line, everywhere; it opens the bill and the limits, one sheet.
7. **Judge an optimizer**: several runs of one set-up are Tracks on one axis; the served verdict on top, fair or not, next step.
8. **Study the optimizer**: its steps are documents too, so they open in the same `Text` with the same marks and knobs.

Why no ninth screen: jobs 1–5 are one text at different moments, 6 and 7 are the same `Track` on another axis, 8 is
job 4 one level up. Only the list of runs is no document, so it is the only other place.

## Where the feature groups live
| features.md | place |
|---|---|
| Start 1–16 | Runs (field, file, data on the server) → the draft document: questions, prompt, columns, steps, scoring, stop, price, Start |
| Watch 17–27 | run: line of state, the race; time travel in *Log*; other runs at work: the mark at top |
| Who wins 28–40 | run head; sheet *Versions* (Tracks by round, family by indent, common examples, what-if) |
| One candidate 41–49 | sheet *Version* |
| Rows 50–57 | sheets *Examples* (list, or map of strips) and *Answer* (previous/next, every step) |
| Steer 58–69 | the bar and `…`; writing in the text; check and held-out on the version and the run |
| Nodes 70–78 | *Pipeline* (steps as lines in order, nested ones indented) → sheet *Step*: purpose, prompt, settings, calls |
| Optimizer 79–83 | the same two sheets, its own half, per round |
| Money 84–92 | sheet *Money*; account's own under *Account* |
| Compare 93–99 | sheet *Compare*: verdict, tracks, pairs, factors, noise, metrics |
| Self 100–102 | inner runs are lines under a version; they open as runs, with the outer one as the way back |
| Campaigns, files 103–116 | Runs; its line's `…`; sheets *Take it with you*, *Files* |
| Account 117–128, trouble 129–132 | sheet *Account*; one urgent line over the run; notices at the top of Runs |
| Chat host 133 | the same sheets in the host's frame, chips for the views it may draw |

## Look
System sans, large; weight and size do the ranking, one accent for what can be pressed and what is new. Three text
sizes for reading, one giant for the two numbers. Rules and space, no cards. Green only on a measured gain. Movement:
a square lands, a line leaves the race, a sheet slides in. Nothing else moves.

## Deleted
All of `components/`, all domain styles, the hash's eleven families, the chat thread, the floating dock, the sidebar,
the masthead, `workspace`, `view-state`, `ingest-flow`, `lineage`, the plot, the forest, the graph geometry.
Kept: `lib/api`, the read cache, the live stream, `useRead/useCommand/useLaunch`, sign-in state, theme, brand.

## In doubt
- The chat goes: its sentences become the draft's lines and the run's state line. Somebody who liked to talk to it loses that.
- A prompt of 3,000 words is a long first screen; unchanged stretches fold, but then the page shows less of the prompt.
- Pipelines that branch are drawn as an ordered list with "after …", not as a graph.
- A run that changed settings and no words has a quiet text; the changed settings must then stand where the words would.

## What building it changed
- The prompt's changed fields stand first and the untouched ones small under "As you gave it": on a phone the result, its certainty and the first underlined sentence share one screen.
- The bar never turns into *Run this*: typing in the prompt happens on its own sheet (`write`), where the old score turns to `?` and the server says what will run.
- The race and the versions are one sheet; a finished run keeps it as its companion on a wide screen.
- A step's sheet shows its calls folded, its prompt one press away and its settings open; a link to one call opens that call's answer.
- Words for how a version ended, how a round went on and why a run stopped are the server's, in tables beside the engine's own.
