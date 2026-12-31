# Your first campaign

You need a table of examples with the right answer in it: CSV, JSON or Excel. A run takes minutes to hours.

## Start it

In a terminal, where your table is:

```bash
python -m promptpotter new tickets.csv --set raw_task_description="classify support tickets by urgency"
```

Or on the page, where you drop the table and watch the run:

```bash
python -X utf8 -m uvicorn promptpotter.main:app --port 8001   # then open http://localhost:8001/
```

The page asks for a sign-in, which a fresh install has none of. Alone on your own machine, put `PROMPTPOTTER_AUTH=off` in the `.env` that holds your key, then start the server: whoever reaches the port is then you, so never set it on a server others reach.

Or from Claude, once it is [connected](02-install.md#connect-claude): ask it to start a run, to say how one is going, or why a round went as it did.

Ctrl+C pauses a run in a terminal; `python -m promptpotter resume` goes on. `python -m promptpotter --help` lists every verb.

## What it reads of yours

Hand in, beside the table, anything that says how the task is done: a guide, the prompt you use today, notes. The check-in reads them all and asks only what none of them says. The prompt you use today is the starting prompt, word for word, and a JSON schema of your answer is its shape; where you bring no prompt, the check-in writes one. Say what counts in an answer ("right, a little less for long answers") and it proposes the formula, which scores nothing until you apply it. In a terminal:

```bash
python -m promptpotter new my-rows.csv --file guide.md --file my-prompt.txt
```

A dataset you added earlier takes the same steps when you pick it from the list. `python -m promptpotter delete-dataset <name>` removes one, and its campaigns and their results stay.

When you meet rows the prompt gets wrong, put them into the dataset it was optimized on: `python -m promptpotter edit-rows <name> new-rows.csv --joins training`, under the same column headers. You say which set they join: `--joins training` for questions the next run learns from, `--joins test` for ones only its final test asks, or `--joins-column <header>` for a column of the file that says it row by row. A question a run has read cannot join the test set. Each edit makes the dataset's next version: a run keeps the one it started on, a new run takes the newest. `--take-out 7,12` takes rows out by the number a run shows. A row with a wrong answer is taken out, then added again corrected.

## Which of your rows are read

Your table is split once, at the start:

- **Kept for the final test:** a fifth, at most 100, from 100 different rows up. No model reads them before that test. Any other dataset keeps what its definition says, or what you ask for: `new <name> --set config.dataset_split.bench=50`.
- **Read:** up to 200. The model that writes the prompt sees them with their right answers.
- **Compared on:** the rest. Each round asks new ones, 40, or 20 where your table has under 200 rows. After that the model may read them too, and they are not asked again. The run ends when too few are left for a round.

So under 80 rows give one round, 80 to about 400 give two, 500 give five. A table of 20 rows or fewer is not split: the model reads the same rows its prompts are compared on, so judge that result on new rows.

## What if I have no table yet?

`python -m promptpotter new email-tagging` runs on 15 made-up emails that come with it. The other datasets it lists are fetched at first use, which needs `pip install "promptpotter[benchmarks]"`.

## What if I have prompt blocks of my own?

Put them in one file, a JSON object a line, `{"field": "persona", "text": "You are a referee of arguments."}`, and hand it in like any other file: `--file my-blocks.jsonl`. `field` is a prompt field; whatever else a line says is kept and not read, and the check-in's model never sees the file. It is kept under its SHA-256 and extension, which the check-in and `trail` name.

A start draws on it where the optimizer's `block_pool.active` lists that name: `<hash>.jsonl` for the whole set, `<hash>.jsonl/persona` for one field, `<hash>.jsonl/<block id>` for one block. The optimizer may then reuse a block; with `mating.donor_from: block_pool` a recombination takes its donor from them. To find out which blocks help at all, set `mating.left_empty` as well: every candidate then holds many blocks, each time the ones with the fewest answers so far. A second start on another dataset lists `<campaign>/asked` beside the set and goes on from the first one's counts.

## What if I don't have a backend?

A plain prompt needs none: PromptPotter calls the model itself, on your key. To tune a pipeline of your own, put it behind a backend: [`operations/backend-integration.md`](../operations/backend-integration.md).

## What controls the cost

Each of these decides where the next dollar buys the most evidence:

- **`sp_budget_round`** is how many rows a round compares on: 40, or 20 for a table under 200 rows. The new version and the best so far both answer them, so a round is at most 80 calls to your model, plus one long call that writes the prompt and one that reads the misses.
- **`sp_budget_origin`** (20) is how many rows your starting prompt is measured on before round 1.
- **`epsilon`** stops measuring a candidate once its probability of being the round's best drops too low: [candidate elimination](../methods/candidate-elimination.md).
- **Prior results** replay at zero spend: resume a campaign and no sample it already paid for is bought twice.
- **`set-limits`** caps the run in dollars and in tokens. A call is sent only where the most it may cost still fits, so a run stops before its limit; up to a quarter of the dollars is kept aside for the final test. A run you give no limit has $0.05 and 10 rounds, said in its first lines. Where the money stops it, it names a cap that goes on, for `resume --max-usd N`, or says that none can be named.

```bash
python -m promptpotter set-limits --max-usd N --max-tokens N
```

Next: [Reading the output](04-reading-the-output.md).
