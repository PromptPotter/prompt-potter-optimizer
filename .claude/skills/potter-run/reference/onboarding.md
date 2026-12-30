# Onboarding a dataset that has never run

No campaign, no loader, or a cold machine. A registered benchmark skips all of it: `new <name>`.

## The flow — files → context → origin → select · modify · start

One check-in, one origin, no hand-written loader. Web: `#/new` → drop the rows and whatever says how the task is
done → a durable draft at `#/d/<draft id>` → one `checkin` turn proposes column map, prompt fields
(where nobody brought a prompt) and `task_context`, asking only what neither the rows nor the files say → a checklist gate (no LLM)
blocks mint until query + ground_truth + framing are CONFIRMED, answers that look like a fixed set of labels are
said to be one or not (`fixed_answers`: by the turn where the rows or files show it, else by you), and every active
LLM node owns a model → C0 → the picker → mint. The CLI
rides the same seam and lays that proposal itself, saying so (`--set fixed_answers=false` refuses it):

```bash
python -m promptpotter new <file.csv> --file guide.md --file prompt-in-use.txt
```

`--file` takes any text or table, again on the kept draft (`new --draft <draft_id> --file more.md`), and each buys
a turn that reads them all. A row one of them quotes is left out of what the model reads. **A prompt in use is laid
word for word** on the step that answers (the turn names the file, the program lays it), as `--set origin_prompts…`
is: no turn rewrites either, or lays a later file over it, until it is emptied. A JSON schema of an object is laid as
that step's answer shape the same way. A backend whose node declares no `rewrite_field` takes no whole prompt, so
there the turn still writes the fields. A saved dataset takes the
same steps from `open-dataset-draft <name>`, and one of its campaigns' own start from `<campaign>` beside it.

Omit `--set` to let the resolver propose the framing and ask; `--set` takes `EditDraftPatch`'s own
dotted paths: `--set config.optimization.optimizer=capo` and
`--set config.optimization.nodes.<node>.config.<knob>=V` are the picker's answers. The goal is one block,
`config.goal`: `--set config.goal.right=0.9` (stop there; unset, the budget ends it), `config.goal.within_s=3` and
`config.goal.within_usd=0.0001` (past it a reply scores less) and what counts beside right answers, `--set
config.goal.then=time` (unset, the price) with `--set config.goal.more_right=20` (twice of it for 20 more right in
100, half of it for 20 fewer; unset 3, `null` between prompts as right alone); say it back once at the start, as the run's
`goal` line does. A run stopping short
of a complete origin keeps its check-in: `new --draft <draft_id> --set …` edits, resolves and starts it
(an `open-dataset-draft` one too); Discard is `discard-draft <draft_id>`.

## Fast path — Claude-simulated check-in

When the operator says the data is ready **and it loads cleanly**, author the origin yourself:

1. **Test the load first**: raw file → `POST /commands/ingest-upload` (a form); a registered dataset →
   `POST /commands/open-dataset-draft`, with a `campaign_id` for that campaign's own start.
   **If the load fails, do NOT simulate.**
2. **Author the origin** via `POST /commands/edit-draft-campaign`: prompt fields, `task_context`, the
   column map, a plain `task_description`, and `fixed_answers` where the draft's `proposals` offer it; its `start` holds the roots, budget and look-ahead its Start runs under. Where the gold is an object of fields the check-in
   drafts `fitness`, the share right, and `fields`, which names the fields a reply missed: keep both.
3. **Gate, then start**: `origin_readiness` complete, then `POST /commands/start-checkin` with `{draft_id}`.

## Cold machine

- **Missing `.env`.** Ask for `OPENROUTER_API_KEY`; add another provider's only if named. `.env.example` is the template.
- **Backend unreachable.** A plain prompt has none. On a dataset naming `connector: termnorm`: `git clone
  https://github.com/runfish5/TermNorm-excel` beside this repo, record it as `termnorm_checkout` in
  `CLAUDE.local.md` (`promptpotter/connectors/CLAUDE.md` § TermNorm is not a third party), start
  `start-server-py-LLMs.bat` (the autonomy mode says who), wait for `/status` 200.
- **No loader.** A tenant dataset is ingested, never given a loader. A new fetched benchmark (rare): a
  field mapping in its `source:` on the `columns` recipe, never code, and a dataset folder drafted from
  `justlogic/d234`, per `docs/operations/datasets.md` § Adding a dataset.

## First-run smoke

If `{name}` has never produced a measurement, one round (it mints, so the autonomy mode decides):
`python -m promptpotter new {name} --max-rounds 1 --set config.optimization.nodes.l1_generate.config.n_variants=3 --set config.optimization.nodes.adaptive_queue.config.sp_budget_round=5 --set config.optimization.nodes.escalation.config.l1_patience=1`.
