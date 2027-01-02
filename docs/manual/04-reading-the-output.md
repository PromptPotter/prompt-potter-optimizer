# Reading the output

A running campaign prints per-sample lines, round summaries and annotation lines. Every launch also writes them to the cycle's `readout.log`, whose path it prints as `Readout:`. To watch in the browser, [start the page](03-first-campaign.md#start-it).

## On the page

A run has two pages. **Chat** follows its answers as they come in. **Campaign** shows the run, and whatever you press slides in from the right:

- **The figures** go from the start prompt to the best so far: right answers, price, time, prompt length. `All candidates` under them unfolds every prompt of the run side by side. The small ring beside the pipeline opens the optimizer around it, here and in the chat; a step of it pressed shows its parts one under another, each with its settings, the prompt as it was sent and what came out.
- **The chart** draws each round's candidate against the prompt it had to beat, on the same questions. The green mark is the test set. Its `⋯` sets the questions, the formula and the rows it reads, and opens a second chart.
- **The best prompt** starts with the path to it, each prompt kept with what it gained over the one before. Below, its settings and each part of its text are one line each; pressed, a line shows its text with what is new in it marked. `marked against` picks what it is held against: any prompt of this run, or the best of another run on the same questions.
- **Press anything** to read it: a candidate in the chart, a round in the page's head, a step of the pipeline, or a word at the top for the questions, the evidence or the files of the whole run. Back, Esc, ✕ and a press on the empty page each let go of it.
- **Change anything** in a step of the pipeline, a setting or a part of its text, and a fork's setup opens with your change in it. Nothing runs before you press Start.

`⋯` › `Keep it beside` gives what you read a box of its own. You move a box by its head and resize it at its edge; your account keeps where they stand.

## Per-sample lines

Every sample scored prints a line:

```
69.9s #042 MISS [ai] io=86279/5670 c41% -> 'unknown' gt:'disproved' q:'was the hypothesis disproved?'
```

Reading left to right:

- `69.9s` — how long the backend took to answer
- `#042` — the sample's ID
- `HIT` or `MISS` — whether the answer matched the ground truth; `ERR` is a pipeline error
- `[ai]` — the pipeline node the answer came from
- `📖` (when shown) — replayed from an earlier measurement: no call, no money
- `io=86279/5670` — input / output tokens
- `c41%` — the share of the input the provider served from its own cache, at a discount
- `-> 'unknown'` — what the pipeline returned
- `gt:'disproved'` — the ground-truth answer
- `q:'...'` — the query that was asked

Most of the time you can ignore these.

## Round summaries

A round opens with its number and the distance to the next escalation, then the candidates it generates. It closes with one block:

```
ROUND 3/10
  L1 stalled rounds        0
  L2 after stalled rounds  3
...
  SCOREBOARD
  #   Label    Cells    fitness         95% CI      Delta
  1   C3.1        50        74%     [60%, 85%]  +16.0 pts  *
  2   C2.1        50        58%     [43%, 72%]        ---
  3   C3.3     14/50        57%     [29%, 82%]        ---  (eliminated)
  ✓ C3.1: Won round 3: 74% against 58% for C2.1, on the same 50 questions.
  · C3.3: Stopped after 14 of 50 cells. The optimizer's eliminator stopped buying it: a budget call, not a verdict on the idea.
  decided on 50 shared, lift +16.0 pts [+4.0, +28.0]  |  separated by the exact sign test
```

This round had two new versions; as shipped a round has one, on 40 rows. What to read:

- **`L1 stalled rounds`** — rounds with no improvement; the line under it says how many bring in the next layer:
  - **L1** — the normal generate-score-critique loop
  - **L2** — engaged when L1 stalls, or when L1's last reply or the round's answers could not be used; it tells L1 what to do differently and may change what L1 reads
  - **L3** — engaged when L2 also stalls; it replans the strategy
- **`Cells`** — read it first: how many rows the candidate answered. `14/50` was stopped after 14 of 50, so its score does not compare with one at `50`.
- **The line per candidate** — why it won or did not (`domain/round.py::Election.why`), the sentence the page, the export and a host show too; `✓` marks the winner. The winner ([how it is picked](03-first-campaign.md#what-counts-as-better)) is read on the rows both answered, so it need not have the highest fitness column. A round that **crowned nobody and moved on** to its leader mutates it next, and is still measured against the best so far. A round an L2/L3 fork **moved the line** in never counts as an improvement.
- **The `decided on` line** — how many rows the round was decided on, how far ahead the winner is, and the range that lead may really have. `not separated` means the lead could be chance.

Candidates are labelled `C0` for the origin and `C{round}.{n}` after it.

## Annotation lines (⚠ / ↳ / ✂)

Something notable in a round prints two lines:

```
⚠ <what was found, in data terms>
  ↳ <what the system is doing about it>
```

A candidate cut short says why, starting `✂`:

```
✂ eliminated q12/40  p_best=3.2% < eps=20%  vs C2.1 (of 1 prior)
✂ broken (degradation) q3/4  75% degraded  (llm_only:reasoning_budget_exhausted)
```

`eliminated` means more samples were not worth buying: it could no longer win. `broken` means the pipeline itself was failing (see [Troubleshooting](05-troubleshooting.md)).

The optimizer has already handled it; the lines let you audit its judgment. **A `⚠` without a `↳` is a bug**; report it.

## Where the final results land

Each run is a folder under your user data ([where that is](../developer/stable-api.md#4b-roots--where-the-package-reads-and-writes)). When it finishes, its last lines say what to try next, and the folder holds:

- `export.json` — the winning prompt and configuration, with its provenance
- `optimized.txt` — the best prompt so far, how good it is and what it runs on; it is there from the start of the run and rewritten as better prompts win. `python -m promptpotter export --tier prompt` prints the prompt alone
- `python -m promptpotter export --tier curl` — the best prompt as one `curl` command, for a Unix shell, Git Bash or any tool's "import cURL": your row's text goes in the last message, `ROW TEXT`, its columns joined as the dataset joins them, and a `{{column}}` in the prompt takes that column's value. The request is the same, the words that come back may differ, and a broken reply is not asked again, as the run does
- `python -m promptpotter export --tier preset` — the same command, storing the prompt at OpenRouter under a name you then type as the model. You run it, with your own management key; storing under a name already used replaces what every tool using that name sends from then on
- `readout.log` — every round's block, and at the stop the spend per node, the optimizer's review and the hard samples
- `python -m promptpotter final-test` — asks the winner the test set, the final result. A run never sends this test unasked: as it ends it says the price, kept aside inside your limit, and waits. Run it with this command, raise the limit and search on with `resume --max-usd USD`, or drop it with `final-test --skip`. Until it ran, the result is marked "estimate": the start's level, then the best prompt's, on training questions. It needs a [test set](03-first-campaign.md#which-of-your-rows-are-read), drawn when the campaign started

## Stopping and resuming

The first Ctrl+C pauses: everything already measured is kept. A second force-quits. `python -m promptpotter resume` continues from the last finished round; `resume --from N` rewinds to round N.

Next: [Troubleshooting](05-troubleshooting.md).
