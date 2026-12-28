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
  ✓ SELECTED C3.1  74% against 58% on the round's cells, lift +16.0 pts [+4.0, +28.0] (9 won, 1 lost, n=50 of 50)
  decided on 50 shared  |  clears 0
```

What to read:

- **`L1 stalled rounds`** — rounds with no improvement; the line under it says how many bring in the next layer:
  - **L1** — the normal generate-score-critique loop
  - **L2** — engaged when L1 stalls, or when a round's edits all aim at one failure; it re-aims which evidence L1 looks at and how widely it explores
  - **L3** — engaged when L2 also stalls; it replans the strategy
- **`Cells`** — read it first: how many samples the candidate holds, over those asked of it where it holds fewer. A candidate cut at `14/50` is not comparable to one at `50`.
- **`✓ SELECTED`** or **`· HELD`** — which candidate won, or that the best so far stands. The winner is the candidate with the largest gain over the best so far on the samples both answered, not the highest fitness column. **`→ MOVED C3.1, uncrowned`** means no candidate won, but the round's leader did not lose either: the next round mutates it, and is still measured against the best so far. **`↺ RE-ELECTED`** marks a round an L2/L3 fork restated onto another arm. Its `decided on:` line reads that arm against the arm the line stood on, and it never counts as an improvement.
- **The `SELECTED` line** — the reading the round was decided on (`paired_reading.py::ReadPair.decided_text`): the winner's level against the best so far's on the cells they were paired on, the lift with its interval in its fitness part's unit (points where the formula is one matcher's call, score units otherwise), and n. A selector that decides on no pair prints the winner's own draw. `spans 0` on the `decided on` line means the round did not really separate them.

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

Each run is a cycle under `.promptpotter/`. When it finishes:

- `export.json` — the winning prompt and configuration, with its provenance
- `readout.log` — every round's block, and at the stop the spend per node, the optimizer's review and the hard samples
- `python -m promptpotter held-out` — scores the winner on held-out samples, the headline number; it needs samples set aside when the campaign started. A file you upload keeps a fifth of its rows for this, at most 100, from 100 different rows up; any other dataset keeps what its definition says, or what you ask for (`new <name> --set config.dataset_split.bench=50`)
- `python -m promptpotter export --tier package` — the winner as a folder another agent opens

## Stopping and resuming

The first Ctrl+C pauses: everything already measured is kept. A second force-quits. `python -m promptpotter resume` continues from the last finished round; `resume --from N` rewinds to round N.

Next: [Troubleshooting](05-troubleshooting.md).
