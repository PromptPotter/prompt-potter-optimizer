# Your first campaign

You run PromptPotter through [Claude Code](https://claude.com/claude-code), which ships with a skill called `/potter-run` that walks you through the whole workflow.

## Launch the skill

Open Claude Code (CLI, desktop app, or IDE extension) in the repo root, then type:

```
/potter-run
```

That's it. The skill takes over from here.

## What the skill does

1. **Checks your setup.** Your `.env`, the dataset's backend if it names one, and any run already in flight.
2. **Asks about the dataset.** Pass a name (`/potter-run justlogic/d234`) or let the skill show you what's available. Each dataset has its own config and starting prompt.
3. **Launches the campaign.** `python -m promptpotter new <name>` for a fresh one, `python -m promptpotter resume` to continue. Campaigns take minutes to hours.
4. **Watches and explains.** It reads each round as it lands and summarizes it — what won, what failed, what the critique said, what's next.

## What if I have my own data?

Drop your table on the web app's start page, together with anything that says how the task is done: a guide, the prompt you use today, notes. The check-in reads them all and asks only what none of them says. The prompt you use today is the starting prompt, word for word, and a JSON schema of your answer is its shape; where you bring no prompt, the check-in writes one. Say what counts in an answer ("right, a little less for long answers") and it proposes the formula, which scores nothing until you apply it. In a terminal:

```bash
python -m promptpotter new my-rows.csv --file guide.md --file my-prompt.txt
```

A dataset you added earlier takes the same steps when you pick it from the list. `python -m promptpotter delete-dataset <name>` removes one, and its campaigns and their results stay.

## What if I have prompt blocks of my own?

Put them in one file, a JSON object a line, `{"field": "persona", "text": "You are a referee of arguments."}`, and hand it in like any other file: `--file my-blocks.jsonl`. `field` is a prompt field; whatever else a line says is kept and not read, and the check-in's model never sees the file. It is kept under its SHA-256 and extension, which the check-in and `trail` name.

A start draws on it where the optimizer's `block_pool.active` lists that name: `<hash>.jsonl` for the whole set, `<hash>.jsonl/persona` for one field, `<hash>.jsonl/<block id>` for one block. The optimizer may then reuse a block; with `mating.donor_from: block_pool` a recombination takes its donor from them. To find out which blocks help at all, set `mating.left_empty` as well: every candidate then holds many blocks, each time the ones with the fewest answers so far. A second start on another dataset lists `<campaign>/asked` beside the set and goes on from the first one's counts.

## What if I don't have a backend?

A plain prompt needs none: PromptPotter calls the model itself, on the key in your `.env`, for the shipped datasets and your own table alike. To tune a pipeline of your own, put it behind a backend: [`operations/backend-integration.md`](../operations/backend-integration.md).

## What if I don't want to use Claude Code?

Drive everything from the CLI: `python -m promptpotter --help` lists every verb. The skill is the recommended path because it handles the boring parts: dataset discovery, resume vs new, error triage.

## What controls the cost

Each of these decides where the next dollar buys the most evidence:

- **`sp_budget_origin`** is how many samples the origin is scored on. Its rows replay free into every candidate, fork and resume, so origin breadth is paid for once per config.
- **`epsilon`** stops measuring a candidate once its probability of being the round's best drops too low: [candidate elimination](../methods/candidate-elimination.md).
- **Prior results** replay at zero spend: resume a campaign and no sample it already paid for is bought twice.
- **`set-limits`** caps the run in dollars and in tokens; whichever trips first halts it.

```bash
python -m promptpotter set-limits --max-usd N --max-tokens N
```

Next: [Reading the output](04-reading-the-output.md).
