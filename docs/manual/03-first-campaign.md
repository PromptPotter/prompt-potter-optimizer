# Your first campaign

You run PromptPotter through [Claude Code](https://claude.com/claude-code), which ships with a skill called `/potter-run` that walks you through the whole workflow.

## Launch the skill

Open Claude Code (CLI, desktop app, or IDE extension) in the repo root, then type:

```
/potter-run
```

That's it. The skill takes over from here.

## What the skill does

1. **Checks your setup.** Your `.env`, your backend, and any run already in flight.
2. **Asks about the dataset.** Pass a name (`/potter-run justlogic/d234`) or let the skill show you what's available. Each dataset has its own config and starting prompt.
3. **Launches the campaign.** `python -m promptpotter new <name>` for a fresh one, `python -m promptpotter resume` to continue. Campaigns take minutes to hours.
4. **Watches and explains.** It reads each round as it lands and summarizes it — what won, what failed, what the critique said, what's next.

## What if I have my own data?

Drop your table on the web app's start page, together with anything that says how the task is done: a guide, the prompt you use today, notes. The check-in reads them all, sets up the starting prompt from them and asks only what none of them says. Say what counts in an answer ("right, a little less for long answers") and it proposes the formula, which scores nothing until you apply it. In a terminal:

```bash
python -m promptpotter new my-rows.csv --file guide.md --file my-prompt.txt
```

A dataset you added earlier takes the same steps when you pick it from the list. `python -m promptpotter delete-dataset <name>` removes one, and its campaigns and their results stay.

## What if I don't have a backend?

You'll need one: a dataset names its connector; the shipped datasets name the companion project [TermNorm-excel](https://github.com/runfish5/TermNorm-excel), and `/potter-run` clones and starts it beside this checkout. What a backend must expose: [`operations/backend-integration.md`](../operations/backend-integration.md).

## What if I don't want to use Claude Code?

Drive everything from the CLI: `python -m promptpotter --help` lists every verb. The skill is the recommended path because it handles the boring parts: dataset discovery, resume vs new, error triage.

## What controls the cost

Each of these decides where the next dollar buys the most evidence:

- **`sp_budget_origin`** is how many samples the origin is scored on. Its rows replay free into every candidate, fork and resume, so origin breadth is paid for once per config.
- **`epsilon`** stops measuring a candidate once its probability of being the round's best drops too low: [candidate elimination](../methods/candidate-elimination.md).
- **`lives`** is opt-in. A run banks a life for each round that improves, loses one for each that does not, and stops at zero.
- **Prior results** replay at zero spend: resume a campaign and no sample it already paid for is bought twice.
- **`set-limits`** caps the run in dollars and in tokens; whichever trips first halts it.

```bash
python -m promptpotter set-limits --max-usd N --max-tokens N
```

Next: [Reading the output](04-reading-the-output.md).
