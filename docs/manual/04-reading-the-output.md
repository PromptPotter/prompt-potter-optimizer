# Reading the output

While a campaign runs, three streams of text tell you what's happening: per-sample lines, round summaries, and annotation lines. Every launch also writes them to the cycle's `readout.log`, whose path it prints as `Readout:`. To watch in the browser, run `python -X utf8 -m uvicorn promptpotter.main:app --port 8001` and open <http://127.0.0.1:8001/>.

## Per-sample lines

For every sample the optimizer scores, you'll see a line like this:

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

You can ignore these most of the time — they reassure you the campaign is moving.

## Round summaries

A round opens with its number and the distance to the next escalation, then the candidates it generates. It closes with one block:

```
ROUND 3/10
  L1 stalled rounds        0
  L2 after stalled rounds  3
...
  SCOREBOARD
  #   Label    Cells    fitness         95% CI   objective      Delta
  1   C3.1        50        74%     [60%, 85%]         74%  +16.0 pts  *
  2   C2.1        50        58%     [43%, 72%]         58%        ---
  3   C3.3     14/50        57%     [29%, 82%]         57%        ---  (eliminated)
  ✓ C3.1: Won round 3: 74% against C2.1's 58% on 50 cells.
  · C3.3: Stopped after 14 of 50 cells. The optimizer's eliminator stopped buying it: a budget call, not a verdict on the idea.
  decided on 50 shared, lift +16.0 pts [+4.0, +28.0]  |  separated by the exact sign test
```

What to read:

- **`L1 stalled rounds`** — rounds with no improvement; the line under it says how many bring in the next layer:
  - **L1** — the normal generate-score-critique loop
  - **L2** — engaged when L1 stalls, or when a round's edits all aim at one failure; it re-aims which evidence L1 looks at and how widely it explores
  - **L3** — engaged when L2 also stalls; it replans the strategy
- **`Cells`** — read it first: how many samples the candidate holds, over those asked of it where it holds fewer. A candidate cut at `14/50` is not comparable to one at `50`.
- **The line per candidate** — why it won or did not (`domain/round.py::Election.why`), the sentence the page, the export and a host show too; `✓` marks the winner. The winner is the candidate with the largest gain over the best so far on the samples both answered, not the highest fitness column. A round that **crowned nobody and moved on** to its leader mutates it next, and is still measured against the best so far. A round an L2/L3 fork **moved the line** in never counts as an improvement.
- **The `decided on` line** — how many cells the round was decided on, and the lift with its interval in its fitness part's unit (points where the formula is one matcher's call, score units otherwise). `not separated by` its test means the round did not really tell them apart, wherever the interval sits.

Candidates are labelled `C0` for the origin and `C{round}.{n}` after it.

## Annotation lines (⚠ / ↳ / ✂)

When the optimizer finds something notable during a round, it surfaces it as a two-line annotation:

```
⚠ <what was found, in data terms>
  ↳ <what the system is doing about it>
```

A candidate cut short says why, starting `✂`:

```
✂ eliminated q18/28  p_best=3.2% < eps=15%  vs C3.2 (of 4 priors)
✂ broken (degradation) q3/4  75% degraded  (llm_only:reasoning_budget_exhausted)
```

`eliminated` means more samples were not worth buying: it could no longer win. `broken` means the pipeline itself was failing (see [Troubleshooting](05-troubleshooting.md)).

You don't need to do anything — the optimizer has already handled it. These lines exist so you can audit its judgment. **A `⚠` without a `↳` is a bug**; report it.

## Where the final results land

Each run is a folder under your user data ([where that is](../developer/stable-api.md#4b-roots--where-the-package-reads-and-writes)). When it finishes, its last lines say what to try next, and the folder holds:

- `export.json` — the winning prompt and configuration, with its provenance
- `optimized.txt` — the best prompt so far, how good it is and what it runs on; it is there from the start of the run and rewritten as better prompts win. `python -m promptpotter export --tier prompt` prints the prompt alone
- `python -m promptpotter export --tier curl` — the best prompt as one `curl` command, for a Unix shell, Git Bash or any tool's "import cURL": the last message, `ROW TEXT`, is where your row's text goes, as the dataset joins its columns, and a `{{column}}` in the prompt takes that column's value. It is the same request, not a promise of the same words, and it does not ask again after a broken reply, as the run does
- `python -m promptpotter export --tier preset` — the same command, storing the prompt at OpenRouter under a name you then type as the model. You run it, with your own management key; storing under a name already used replaces what every tool using that name sends from then on
- `readout.log` — every round's block, and at the stop the spend per node, the optimizer's review and the hard samples
- `python -m promptpotter held-out` — scores the winner on held-out samples, the headline number. A run never sends this test unasked: its price is kept aside inside your limit, and as the run ends it says that price and waits. Run it with this command, raise the limit and search on with `resume --max-usd USD`, or drop it with `held-out --skip`. Until it ran, the result is marked "not tested on unseen rows". It needs samples set aside when the campaign started. A file you upload keeps a fifth of its rows for this, at most 100, from 100 different rows up; any other dataset keeps what its definition says, or what you ask for (`new <name> --set config.dataset_split.bench=50`)

## Stopping and resuming

The first Ctrl+C pauses: everything already measured is kept. A second force-quits. `python -m promptpotter resume` continues from the last finished round; `resume --from N` rewinds to round N.

Next: [Troubleshooting](05-troubleshooting.md).
