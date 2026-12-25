# nd1: fourteen ordinary public tasks as datasets, half of them kept unread for a proof

You are chain **nd1**. Read `common.md` and `wave-9.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over both.

- **Model: Opus. BASE: `77e99645546f` in full (`origin/arc/ck19c`):** `git fetch origin arc/ck19c && git checkout -B arc/nd1 FETCH_HEAD`, and check that `git rev-parse HEAD` starts with `77e996455`. It is the base and the `--against` everywhere. You land AFTER the release, with the self-optimization family.
- **Why.** A change to the optimizer that won 16 points on our own hidden-rule sets won nothing on eleven ordinary public ones, and those eleven are used up: they have been read while tuning. The next self-optimization campaign needs ordinary work among its seats, and its winner a proof on sets nobody has read. The sources are chosen and were cut into a SEARCH half and a PROOF half by a coin before any model answered a row: `git show origin/brief/wave-5:briefs/nd1-sources.yaml` (hub id with full revision, columns, strata, licence, half, what the task is). The halves are fixed: no set changes sides.
- **No model call, no paid call, no score.** You define and load; the start levels are read later by somebody else, and only for a set that passed here.

## What to build
1. **One family, `research/datasets/public-tasks/`**, as `unwritten-rules/` is one: `family.yaml` states once what all share (the TermNorm connector, the `llm_only` node with `deepseek/deepseek-v4.1-flash-1214`, `max_price {prompt: 0.021, completion: 0.101}`, `max_tokens: 1536`, `reasoning_effort: none`, its `optimizer.param_keys` and observation mapping; `campaign.sp_budget_origin`, `dataset_split: {bench: 150}`), and each `<set>/` its own `dataset.yaml` (`card`, `fixed_answers`, `source`, the matcher), `origin.yaml` and `task.md`. If the loader cannot take a family whose members each bring their own hub `source` and `task.md`, say what stops it and use the smallest root fix; if that is more than a few lines, plain sibling folders instead.
2. **The start prompt is short and plain**, as a person would first type it: what to decide, and the form of the answer. It names no trick you noticed in the rows. `fixed_answers: true` shows the labels to the solver, so the prompt does not list them. `defined-term` has free answers: `fixed_answers: false`, and `em_match` on the term.
3. **`task.md`** as its neighbours write it (`wanli-8b/task.md`): domain, purpose, data, goal, where it is hard. Facts from the dataset's card and paper, not from reading many rows.
4. **One `README.md` for the family**, a table row a set: job, source with revision, licence as the card states it, rows in the bank, labels and the share of the commonest answer, SEARCH / PROOF / reserve with its place in line. Beneath it: the coin and when it was thrown, "nothing has read a score on the PROOF half", what a seat needs (630 different rows), departures from the source.
5. `docs/research/benchmarks.md`: the roster's lines for them, short.

## Load each one once
- Try the hub first (`curl -sI https://huggingface.co`). If this machine reaches it, load every bank through the repo's own loader. **Keep the disk small:** one source at a time, its cache removed after its numbers are taken.
- For each bank: rows after the cut, different texts, texts with two golds (the loader refuses them: cut or change nothing by hand; name the count and take the smallest honest remedy, for example dropping both rows by a `where`), labels spelled in two ways, the commonest answer's share, longest text. **At least 630 different rows**, a gold that is short and exact, a licence that lets the task be used: a set that fails is left out, named with its reason, and the next reserve of ITS half takes its place.
- If the hub cannot be reached from here, write the definitions from the sources file, say so in the report's first line and list the exact commands that load them.
- Where one of the source blocks is wrong (a column renamed, a split missing), mend it from the card and say so.

## How
- Two commits: the family with its members; the docs. No row of any dataset in the tree, in a message or in the report. No change under `promptpotter/` unless 1 needs it, then in a commit of its own.
- **Proof:** the repo's own check that every dataset definition parses and lays (`python scripts/gate.py --changed`, then once `--py --web --against <base sha>`), and `python -m promptpotter new public-tasks/<set> --preview` for one set, if it needs no key.
- **Push** `wip/nd1` after every commit, then `arc/nd1` and `out/nd1-report` (under 40 lines: the table with the measured numbers, what was left out and why, what you had to mend). No pull request. Trailer: `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`.
