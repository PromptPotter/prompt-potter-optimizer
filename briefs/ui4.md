# ui4: one picture. A run is a single image you can enter

You are **ui4**. Read `briefs/common.md`, then `briefs/ui-shared.md` (it wins), then this page (it wins over both). `git show origin/brief/wave-5:briefs/<file>`. The stage comes from `out/us1-report` (`ui-shared.md` § The stage).
**Model: Opus. BASE: `276af8cebe3b9085ba8b02f44db3146748dc2a4d`** (`git fetch -q origin release/next && git checkout -B arc/ui4 276af8ceb`).

**The idea.** The candidates chart, the heatmap, the list of rows, the family tree, the time line, the spend chart and the optimizer's rounds all tell the same story on the same axis: candidates in the order they were born, round by round. Today they are seven views. Draw them as ONE picture: columns are candidates, grouped by round; its bands are the score with how sure it is,
who came from whom, every row's answer as a field of small cells, what it cost, and when it happened. One cursor runs through all bands. Think of a score sheet, or of the track view of a video editor.

**Push it to its end:**
- **Going closer shows more, in the same picture**: every campaign as a thin strip in one long list (so the list of campaigns is already the overview) · one run · one round · one candidate's column, wide enough to read its change and its rows · one cell, with question, answer and truth as text. Bands and labels appear as there is room for them. Pinch, wheel, press and keys do
  the same thing, and every step is an address.
- **One inspector** says everything about whatever is under the cursor or picked: below the picture on a phone, beside it on a wide screen. A candidate, a round, a row, a cell, a node and a bill are all said by the same document form: a sentence, the change or the text, the numbers that matter, what one can do with it. There is no other detail anywhere.
- **Live, the picture grows at its right edge**: cells light up as answers land, a column stops where the race drops it, the leader's column rises. The past stands still. Dragging the cursor back shows the run as it stood then (the server serves a moment: `at`).
- Ordering is a tool: rows by how hard they are, by which candidate broke them, by the answer's class, in the server's order.
- **Comparing** is strips above one another on the same axis; self-optimization is a picture whose columns are runs, and each column opens into its own picture.
- The optimizer's nodes and calls are the space between two rounds: open that gap and the round's thinking stands there, node by node.
- Above it all one sentence says what came out and how sure that is; the winning prompt is one press away and copies with one.

**Where it can fail:** a wall for experts that a first-time user cannot read (what do they see first?); cells too small for a thumb; a picture of 200 candidates by 300 rows that stutters. Paint few elements: one path a band where you can, virtualize where you cannot, and measure on the largest run the stage has.
