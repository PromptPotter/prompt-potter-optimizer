# Datasets — which ones, which model, how to add one

The measurement roster, the admission bar and the order of use are [`../research/benchmarks.md`](../research/benchmarks.md)'s (§ Every dataset we measured, § The admission bar, § Order of use). A dataset's model pin is its own `{dataset}/dataset.yaml::pipeline`; this page holds the rules choosing it.

## Selection criteria

A focus dataset for L1 optimizer prompt evolution:

1. **Origin in band** — the band, and how far to trust it, is [`../research/benchmarks.md`](../research/benchmarks.md) § The admission bar's.
1b. **Origin clears its CONSTANT-ANSWER floor** — a stub emitting the commonest label, which every origin round with a two-valued fitness serves paired against the origin on its cells (`RoundHealth.origin`, `warn` where the floor is above; on any other scale the pairing is unknown and not served). An origin with no reply right, the floor separated above it, grades critical and the origin gate halts it.
2. **Reachable ceiling** of 50–75% under strong prompt engineering.
3. **N ≥ 400, preferably 800+**: with 100 held out, 400 rows give 2 rounds as shipped and 800 give 12. Smaller N needs per-subtask stratification.
4. **Multiple distinct subtask categories** — each an independent L1 lever.
5. **Deterministic per-sample grading** (exact match, MC, F1, regex). An LLM grader is admissible only as two evaluator parts (§ A grader is two parts), only where no matcher can grade, validated against the published grader before a number is quoted.
6. **No mode-collapse on one gold class** — a modal answer over 40% of gold inflates the origin; stratify by `prop` / `category` / `subtask` first.
7. **HF-loadable.** 8. **Contamination-resistant** — 2024+ or synthetic. 9. **Anchored by measurement** — a 25-sample recon on `gpt-oss-20b @ low` is the verdict.

**Any task is a candidate, chosen by these criteria** (operator, 2026-12-09). NeMo Gym's environment table is the widest
catalogue ([`../research/external-constraints.md`](../research/external-constraints.md) § TOOL and interop — pick one, never invent a third): a single-turn
environment with a public dataset whose verifier a registered matcher already grades enters as an ordinary
definition, its rows HF-loaded, any departure stated in the README; every other one enters through `connectors/harbor.py`
([#100](https://github.com/PromptPotter/prompt-potter-optimizer/issues/100)): a native resources server as a
`harbor_tasks` panel laid from `assets/panels/nemo-gym/native/` and graded by its own server, no per-environment code
(`research/datasets/nemo-gym-reasoning-gym/`).

Toy and demo datasets are picked on deliberation length: prefer one-pass tasks; read `reasoning` against `output` in `dashboard.json::spend_metered.kinds.backend.tokens` on the first round. The pin holds because `model` starts locked (`LOCKED_AT_START`); `provider` cannot be opened (`PARAM_FORBIDDEN_KEYS`). **A verdict is an ENVIRONMENT's** — the dataset under the solver named. Each L4 seat runs the solver its own `dataset.yaml` pins.

### Rejected without trial

Not to be re-investigated: **GPQA Diamond / Main** (top of band, N=198); **MMLU-Pro**, **AGIEval-EN**, **StrategyQA** (above band); **HLE**, **ZebraLogic**, **ARC-AGI-2**, **FrontierMath** (floors); **SimpleBench** (private test set), **LiveBench** (monthly refreshes); **DROP** (F1 tokenization bug); **ReClor** (bimodal), **ANLI R3** (strictly worse than FOLIO); **LogiQA 2.0** (translation artifacts), **HumanEval / CRUX** (single axis), **IFEval** (superseded by IFBench); **τ-bench** (tool calls outside the connector boundary); **AA-LCR** (a per-sample judge — re-read criterion 5 first); **GDPval-AA** (pairwise Elo breaks PoBB); **GSM-Plus** (its card prohibits use as a training set, and each seed problem recurs across its perturbation types, so a bench row has siblings in the search pool).

**JustLogic:** depth cuts do not compare — [`../../research/datasets/CLAUDE.md`](../../research/datasets/CLAUDE.md) § L4 — `promptpotter-self`; its hedge to `Uncertain` yields to attacking the chain, not the conclusion.

**Deferred, pending a recon at the bar:** **AA-Omniscience** (`ArtificialAnalysis/AA-Omniscience-Public`; floor risk); **the Popper task families** ([arXiv 2005.02259](https://arxiv.org/abs/2005.02259)); **Nemotron-PII** (`nvidia/Nemotron-PII`; needs a span-F1 matcher).

A trialed dataset rejected for a measured reason (no headroom over its floor, saturation, a broken grader) is recorded in benchmarks.md with that reason, and its tenant definition and recipe are deleted.

### What a cell costs

A containerized agent episode costs 14–48× an `llm_only` call. Latency survives a cache replay; the tail is the host's more than the model's — a wall-clock claim names the host, pinned by `route_order` where the connector sends it (`direct`, Harbor, DB-LLM-Bench). TermNorm does not: the gateway picks its host, at up to several times the cheapest one's price, and `max_price` on the node (`{prompt, completion}`, dollars a million tokens) is what holds the price.

## The model a dataset runs

- **`max_tokens` is never a numeric default in a `{dataset}/dataset.yaml::pipeline` node config** — the provider ceiling applies. A Harbor or DB-LLM-Bench node is the exception: its `max_tokens` (and Harbor's `max_turns`) bound its cell's spend beside the window its model's catalogue card holds, and a node missing one refuses before a cell is bought. A Harbor agent node may declare `context_limit` (tokens, at most that window): each send is held at it instead of the window, the agent summarizes against it, and a send past it halts the cell unsent.
- **The default for a new dataset** is `tencent/hy4-flash` via OpenRouter with no `reasoning_effort`, so it runs at `none`; one rung up costs ten times as much.
- **"Model floor" is a rung the MODEL decides.** An unset `reasoning_effort` resolves to the lowest rung its node declares and the model offers: what its catalogue row states, else what OpenRouter's model list states (`low` on `openai/gpt-oss-*`). Where neither states any, it is the lowest declared one that the model was not measured to refuse; with none declared, none is sent. A rung spelled in the file holds for the file's model: a model laid over it without its own runs at its own lowest.
- **`model` and `reasoning_effort` start locked** (`LOCKED_AT_START`), every other key a dataset offers open: `--set config.optimizer_narrowing.<node>.model.open=true`, or the padlock on the page, opens one, and a search then moves it only among its ticks (`….model.allowed`). A key the dataset does not offer (`optimizer.param_keys`) opens nowhere.
- **What a dataset DECLARES is not what the axis SEARCHES** — `PipelineSchema.param_options` replaces the declared values with the model's own answer, a campaign narrowing intersects ([`../../promptpotter/infrastructure/llm/CLAUDE.md`](../../promptpotter/infrastructure/llm/CLAUDE.md) § LLM client).
- **What each endpoint refuses is its model catalogue row's `profile`** (`infrastructure/llm/model_catalogue.py`: the shipped `assets/model_catalogue.yaml`, under the host's `<data root>/model_catalogue.yaml`, key by key, so a model arrives or a row moves with no release), a row earned by a round whose arms differ in `reasoning_effort` (a rung the endpoint refuses reads REFUSED on its arm); re-measure rather than trust a remembered reading. An indistinct ladder is served as a caveat, never narrowed.
- **Groq caps output per model** (~2048 tokens on `gpt-oss-20b`) and charges reasoning against it: `medium` on a hard puzzle exhausts it before any content (`llm_only:reasoning_budget_exhausted`), and the retry trips the same trap.

### Reading a model A/B

`evidence --subject <campaign> --subject <campaign> --metric latency` names which factors are ALIASED — an `agent.model` split that `dataset` aliases is a slow bank read as a slow model; a panel declaring `axes:` (`application/inner/tasks.py::InnerTasks`) generates the full product, which cannot alias. Rank speed, then cost, then quality. `:nitro` changes PRICE, not only speed — price an arm off the wire `cost_usd`, never the listing. `GLM-5.2` is excluded by operator decision.

### The agent model on a Harbor dataset

The candidate prompt reaches the agent only as an injected `SKILL.md`. Operator decisions: **two delivery modes, and a result names its mode** — *advanced* (default; the agent must open the skill, so read `skill_opened` before the score) and *primitive* (the skill injected into context; cheap, fast models do not open a skill, so SealQA at `max_turns: 4` is primitive-mode). **Rank by speed** (`step_phases.agent_execution`, never total cell time), then headroom, then cost (ceiling 3× `gpt-oss-20b`); banned on cost: `google/gemini-3.5-flash`, `qwen/qwen3.6-27b`. **Pin one host per model via `route_order`, and probe hosts first** — one model's hosts differed tenfold in throughput.

### Pick the model for what the run does

**A model is judged by its seat's work, never by its own percent right** (operator, 2026-12-26). The answering model is the
instrument: what counts is the information a cent buys, the gain a better prompt makes visible on it, squared, over what the
rows cost, read per (dataset, model) pair. The optimizer's counts for how fast and how cheaply it optimizes: the area under
the gain over rounds and over money. A start level says only whether the pair is in the band.

A prompt-cache discount holds only while many calls share one prompt on one host (dies on every new candidate or ablation arm); a flat input price rewards shortening it. A listed price is the cheapest host's, and OpenRouter's cheapest answers where a node names none, at most at twice that price (`pricing.py::LIMIT_OVER_CHEAPEST`); a `:nitro` model has no such limit. A cost is known from the bill. A search needs a model that misses a fair share; an ablation one that gets most right.

**What the role may cost (operator, 2026-10-24)** — list OUTPUT price per M tokens: a **prompt** target below $0.10 (the free tier admits only what `promptpotter/assets/model_catalogue.yaml::menu` gives a level), an **agent** target below $0.30, the **optimizer** below $0.60. Read prices off `https://openrouter.ai/api/v1/models`.

## Adding a dataset

A new dataset is a tenant definition (`.promptpotter/projects/{tenant}/datasets/{name}/`), never a package one ([`../../promptpotter/assets/datasets/CLAUDE.md`](../../promptpotter/assets/datasets/CLAUDE.md)).

An uploaded file becomes one at its Start, with the bench its rows draft (`promptpotter/domain/bench.py::upload_bench`) written into the definition unless the operator set the number, and each node's `config` as its connector shipped it that day; a definition written by hand states its own `dataset_split`.

1. **Research the canonical protocol first** — the author-recommended split and evaluation protocol, every claim cited; for a private task the operator names the slice reserved as test.
2. **Record it in `README.md`** — a **Data** section quoting the protocol with citations, sample counts and any sister training set. A multi-turn task is ONE cell with a fixed SEMANTIC step schema, never a turn index ([`../specs/roadmap.md`](../specs/roadmap.md) § Judged and turn-structured scoring; § The step schema).
3. **The operator confirms the cut before any wire.** Never invent a split; a canonical test set consumed as an optimization pool is not leaderboard-comparable, and the operator accepts that; any deviation is stated in `README.md`.
4. **Then wire** `dataset.yaml` (WHOLE — [`../../promptpotter/assets/datasets/CLAUDE.md`](../../promptpotter/assets/datasets/CLAUDE.md) § A dataset file is a partial; its `card:` is what the listing calls it, exactly a plain-text `title` and `summary`, and any other shape refuses the run), `task.md`, `origin.yaml`, `README.md`. Without `origin.yaml` the origin is empty and the solver is never told the matcher's grammar. Where every answer is one of a fixed set, say `fixed_answers: true` beside `source:`, or the solver is shown no labels. A node graded on several fields names them in `config.answer_fields`, scores with `fitness: average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))`, says which fields were missed with a second part beside it, `fields: (same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))`, and gives each `rows` item an object `ground_truth` ([`../research/structured-output.md`](../research/structured-output.md) § Several graded fields).
5. **A shipped one opens at the gate**: `definitions-open` opens every install and research definition to its first row read, and a `source:` lacking a key its recipe reads (`dataset_source.py::RECIPES`, or a panel recipe's own `Recipe` in `dataset_source.py::PANEL_RECIPES`) refuses at its parse.

### Adding rows to one, and taking rows out

`edit-rows` files each row on a line of `added.jsonl` in the account's own folder of the dataset, a shipped one's too, and every read lays those lines over the dataset's own rows (`loaders.py::laid_rows`). A dataset whose rows a connector owns takes none.

- **A row is its question** (`bank.py::Sample.question_key`): the text without its outer blanks, its kept columns too, never the answer. A file fed back adds nothing twice, and one that answers a question otherwise is refused. Rows apart in case or inner blanks alone are both added and named.
- **The person says which set a row joins, always**: `--joins training` or `--joins test` for the file, or `--joins-column <header>` row by row. Said nowhere, the edit is refused; an assistant asks the person and never picks.
- **A question any search has read never joins the test set** (`session.py::questions_read`): drawn, scored, quoted in a starting prompt, or shown to a check-in's model, its campaign deleted since or not (`questions-read.jsonl` beside the account's datasets). The edit is refused with how many and the first of them. An added row that a search read since moves to the training set at the next edit, which says so.
- **A row taken out keeps its place and is asked nowhere**; adding it again puts it back in the set said, but one of the dataset's own training rows is refused for the test set. A test row taken out leaves the test set one row shorter. The last row is never taken out. A prompt that quotes a row taken out still starts, the row its example alone.
- **A version is read off the rows, and no file holds one** (`loaders.py::version_of`): version 1 is the dataset as it came, each edit that leaves other rows the next, and two that leave the same rows in the same sets one version. A campaign's is the one whose rows it drew (`RunSpec.dataset_hash`), kept through a resume, a rewind, a fork and a copy; a new start takes the newest. It is said only once there are two, and not of a campaign whose dataset was cut anew or deleted since.
- **A campaign keeps the rows it drew**, so a run in flight, a resume and a fork read none of it; the next start does. An L4 inner run measures the dataset's own rows alone (`loaders.py::own_bank`).
- **Every set of rows it has had is still this dataset** (`loaders.py::sets_had`): its campaigns are listed and compared together, a cell is priced off all their answers, and `delete-answers` takes them all.
- **A line of `added.jsonl` that does not load blocks this dataset alone**, never a landing.
- **The final result is one number over the version's whole test set, the added rows among them.** Rows added because today's prompt fails them flatter every new one: compare campaigns of one test set. Two versions with the same one are compared, labelled "not controlled"; where theirs differ, the comparison is refused and says by how many questions.
- **A new right answer in a dataset with `fixed_answers` changes every question sent**, so nothing stored counts any more: the edit is refused with the count of answers lost, until sent with `force`.

### What a prompt may name

A `{{name}}` in a target prompt is filled per question as it is sent, in one pass, so braces inside a value stay text.
One list says which (`promptpotter/domain/bank.py::Bank.names_on`); a prompt naming anything else is refused by that
name before anything is paid, a candidate of a run at its mint, and a pool's block naming one is never drawn.

| name | what it holds | where |
|---|---|---|
| `{{question}}` | the question, without the context a row packs beside it where the row tells them apart | every dataset |
| `{{query}}` | the whole input as the row holds it | every dataset |
| `{{labels}}` | the closed answers, one a line: put it last, a full stop after it sticks to the last answer | `fixed_answers: true` |
| `{{a column's own header}}` | that row's cell; the header as the file spells it, spaces, dots and hyphens too, but no brace | the columns the dataset keeps |
| what the backend declares for the node (`template_variables`) | filled by the backend, and never lost by an edit | that node |

- **JSON, code and a template language stay text**: what stands between the braces is no name where nothing fills it and
  it reads as code (`search_point.py::unfilled`: a quote, `|`, a square bracket, a call, `:`, `=` and the like), so `{{"a": 1}}` and `{{ user | upper }}` are sent as written. A plain `{{word}}` meant as
  text takes a space between its braces: `{ {word} }`.
- **A dataset keeps a column only where it says so**: `source.keeps: [context]`, or an upload's check-in, which keeps those
  the prompt you brought names and those added by hand (`edit-draft-campaign`'s `kept_columns`). A kept column is part of its
  question, so keeping one more measures the rows anew; a dataset keeping none is addressed as before.
- **The right answer's column is never kept**, under its own header or as a copy under another.
- **An upload's row whose input its starting prompt quotes is measured on neither side** (`source.leaves_out`, its number
  in the file): the prompt would hold its answer. A saved dataset measures the rows its definition says.
- **An upload's row its check-in's model read is never held out** (`source.shown`, its number in the file): it stays on
  the search side, first among the questions a writer is shown, and the bench is shorter by each such row its split
  would have held.
- **An upload under 200 rows is drafted races of 20** (`draft_patch.py::SMALL_UPLOAD`), until you set another size.
- **The closed answers are those of all rows**, held-out ones included: the list the reply form already shows the solver.
- **`direct` sends the question as the user message whatever the prompt says**, so a prompt placing `{{question}}` or
  `{{query}}` there shows it twice. Leave it out of the prompt and name only what the message lacks.

### A grader is two parts

An LLM grader is two text lines under `evaluator:`: `<term>_rubric`, a quoted Python literal with its slots as `{name}`, and `<term>`, the `score_of(model(…, render(<term>_rubric, …)), …)` expression a role's part reads. The shipped four are `promptpotter/assets/checkin/graders.yaml`, under each grader's name, pasted as they stand; each states its route, which a user replaces. A changed rubric or model is a new part id, so its readers re-read the stored answers and buy only its own calls.

### The step schema

- **One schema per task SHAPE, its steps the map's terms**: `retrieve → ground → answer` is the search-augmented one, `open → adhere` the agent-harness one; a third shape earns a third schema. retrieve = `evidence_retrieval` (no gold; never reads the answer); ground = `answer_grounding` (traceable to the cell's own evidence); answer = `sealqa` / `simpleqa`, or the backend's verifier (`connectors/harbor.py::REWARD_KEY`). A step may be graded by a free connector observation (`open` by `connectors/harbor.py::_skill_opened`).
- **The schema is fixed BEFORE a cell is bought**: a grader's rubric and model are in its part's closure id, so one formula over two graders is two evaluators.
- **Our rubrics (and `PARTIAL = 0.5`) are invented**: screen them on an origin round (its constant-answer floor, and `origin_replicates`' noise floor) before funding a campaign; the reading, and any departure from the upstream grader, goes in the dataset's `README.md`.
