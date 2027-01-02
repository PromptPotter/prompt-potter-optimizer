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

When you meet rows the prompt gets wrong, add them to its dataset, under the same column headers: `python -m promptpotter edit-rows <name> new-rows.csv --joins training`. `--joins training` is for questions the next run learns from, `--joins test` for ones only its final test asks, and `--joins-column <header>` names a column that says it row by row. A question a run has read cannot join the test set. Each edit makes the dataset's next version, which new runs take; a run keeps the one it started on. `--take-out 7,12` takes rows out by the number a run shows. To correct a row's answer, take it out and add it again.

## Which of your rows are read

Your table is split once, at the start:

- **Test set:** a fifth, at most 100, from 100 different rows up. No model reads them before the final test, and a run started from another run's prompt takes none that run has read. Any other dataset keeps what its definition says, or what you ask for: `new <name> --set config.dataset_split.bench=50`.
- **Questions the writer read:** up to 200. The model that writes the prompt sees them with their right answers, so they never grade a prompt it wrote.
- **Training set:** the rest. Each round asks new ones, 40, or 20 where your table has under 200 rows. After that the model may read them too, and they are not asked again.

The run ends when too few are left for a round, and says `no unread question is left`. A table of 100 rows keeps 20 for the test, has 40 read and compares on 40, 20 a round: it ends after two rounds. 40 to 79 rows give one, 80 to about 400 give two, 500 give five. A table of fewer than 40 rows is not split, since 20 to read and 20 to compare on are the fewest that tell anything: the model reads the same rows its prompts are compared on, so judge that result on new rows.

## What a round does

1. **One request writes the prompt.** The model reads the task, the current prompt, its rows and the misses, thinks once and rewrites elements of the prompt: every one in the first round, later those the misses speak for, and it may add one or take an added one out. Of a pipeline's several prompts it writes one a round, in turn.
2. **The new version and the best so far answer the same new rows.** You see each answer come in. A version that can hardly win any more is stopped early.
3. **The one worth more wins**: right answers, weighed against the price. The round's block says who won and whether the lead could be chance ([Reading the output](04-reading-the-output.md#round-summaries)).
4. **A second request names what the misses share**, for the next round.

In full: [the loop](../concepts/the-loop.md#one-round-start-to-end).

## What counts as better

The goal line under the chat's input asks for these, and each may stay blank:

- **Right answers**, in %: the run stops once its winner, asked again on later rows, surely gets that share. Blank is 100: the budget or the rows end it.
- **Time limit**, in seconds an answer, and **Price limit**, in dollars per 1,000 answers: within it an answer keeps its full score, at twice it three quarters.

The price always counts, and more the dearer a prompt gets: twice the price must buy more than 3 more right in 100, four times 6. A prompt at half the price wins with up to 3 fewer. You can change the 3, or count the time and not the price. Left blank, more right wins at any price, and of two prompts as right the cheaper does. In a terminal: `--set config.goal.right=0.9`, `config.goal.within_s=2`, `config.goal.within_usd=0.0001` (dollars for one answer), `config.goal.then=time`, `config.goal.more_right=5` (`null` is blank).

## What if I have no table yet?

`python -m promptpotter new email-tagging` runs on 15 made-up emails that come with it. The other datasets it lists are fetched at first use, which needs `pip install "promptpotter[benchmarks]"`.

## What if I have prompt blocks of my own?

Put them in one file, a JSON object a line, `{"field": "instruction", "text": "Name the rule you used."}`, and hand it in: `--file my-blocks.jsonl`. `field` is a prompt field your pipeline declares: a start says which of your blocks it cannot use; the rest of a line is kept unread, and the check-in's model never sees the file. It is kept under its SHA-256 and extension, which the check-in and `trail` name.

A start draws on it where the optimizer's `block_pool.active` lists `<hash>.jsonl` (the whole set), `<hash>.jsonl/instruction` (one field) or `<hash>.jsonl/<block id>` (one block). The optimizer may then reuse a block; with `mating.offspring: 1` and `mating.donor_from: block_pool` each round also draws one candidate from them, where they fill two fields or more. To find out which blocks help at all, set `mating.left_empty` too: every candidate then holds many blocks, those with the fewest answers first. A start on another dataset that also lists `<campaign>/asked` goes on from the first one's counts.

## What if I don't have a backend?

A plain prompt needs none: PromptPotter calls the model itself, on your key. To tune a pipeline of your own, put it behind a backend: [`operations/backend-integration.md`](../operations/backend-integration.md).

## What controls the cost

- **`sp_budget_round`** is how many rows a round compares on. Two versions answer them, so 40 rows are at most 80 calls to your model, beside the round's two requests.
- **`sp_budget_origin`** (20) is how many rows your starting prompt is measured on before round 1.
- **`epsilon`** stops measuring a candidate once its probability of being the round's best drops too low: [candidate elimination](../methods/candidate-elimination.md).
- **Prior results** replay at zero spend: resume a campaign and no sample it already paid for is bought twice.
- **`set-limits`** caps the run in dollars and in tokens. A call is sent only where the most it may cost still fits, so a run stops before its limit; up to a quarter of the dollars is kept aside for the final test, which asks fewer questions where that does not pay for all: the first answers give the price. A run you give no limit has $0.04 and 10 rounds, said in its first lines. Where the money stops it, it names a cap that goes on, for `resume --max-usd N`, or says that none can be named.

```bash
python -m promptpotter set-limits --max-usd N --max-tokens N
```

Next: [Reading the output](04-reading-the-output.md).
