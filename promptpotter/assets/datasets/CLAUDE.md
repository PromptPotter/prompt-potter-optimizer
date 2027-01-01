# assets/datasets/ — the shipped template definitions

Each `dataset.yaml` directory is a definition named by its path, read-only in the wheel; a tenant definition resolves first. **The wheel ships only what a user may start**: research and test tooling (L4's `promptpotter-self`) is the checkout's [`research/datasets/`](../../../research/datasets/CLAUDE.md), never listed. `defaults.yaml` (`{campaign:}` and the `pipeline.connector` of whoever names none) lies under every definition and every upload's draft; a node's template is its connector's (`protocol.py::Connector.node_templates`); a `{family}/family.yaml` holds shared sections and is no dataset. Beside a `dataset.yaml`: `task.md` (L1's framing: front matter committed, body the description), `origin.yaml` (optional starting prompts per node), `README.md` (source, split, every model screen).

## A dataset file is a partial

**Every reader sees the chain laid together** (`infrastructure/store/dataset_access.py::definition_chain`): `defaults.yaml`, each `family.yaml` / `dataset.yaml` root-down, then the leaf, its connector's node templates under the nodes it declares. A value the chain already holds is deleted from the lower file; a key goes up only where every dataset reading it agrees; a value its reader derives is not written. A cell hashes the merged document, so moving a value between layers moves no key.

## `source:` is where the rows come from

Rows are a recipe (`loaders.py::BANK_RECIPES`, or a panel recipe: core's `loaders.py::CORE_PANEL_RECIPES` or its connector's `Connector.panel_recipes`, one roster `dataset_source.py::PANEL_RECIPES`) plus the cut beside it, whose keys the recipe declares (a bank recipe's `dataset_source.py::RECIPES` row, a panel recipe's own `Recipe`), so a section lacking one refuses at its parse; a new cut is a new definition, never a recipe edit. A recipe names no benchmark: a benchmark's loader is a field mapping in `source:` (`columns` maps its query template, truth column, per-stratum cut and `paragraphs`, a struct of parallel title/text lists rendered as paragraphs), and a panel's task files are the template layers under `assets/panels/` its `harbor_tasks` source lists, formatted over the fields its `fields:` maps to dotted row paths (any row: a NeMo Gym one is `assets/panels/nemo-gym/`). A cut's identity digests the code the cut calls, prose stripped (`loaders.py::cut_identity`): a comment edit, or an edit to a def it never calls, re-cuts no bank, and an edit inside a def or class it calls (the class whole) re-cuts every bank it cuts. A re-cut is a new `dataset_hash` and needs no new name: the next `new` moves the label, and per-sample history carries over by `sample_key`.

## Declarations, not defaults

- `fixed_answers: true`, beside `source:`: every answer is one of the labels the rows hold, so the solver is shown them
  and its reply is read by them (`bank.py::Bank.closed_labels`). Unstated, the answers are open and nothing is listed:
  no reader guesses it, a check-in on the dataset asks, and a start by name says so in its header. A cycle keeps what stood at its draw (`PartitionRecord.closed_labels`).
- `keeps: [column, …]`, inside `source:` of a bank recipe: the columns a prompt may name as `{{column}}`, part of each row's `sample_key` ([`datasets.md`](../../../docs/operations/datasets.md) § What a prompt may name).
- `dataset_split: {bench: N, demo: M}` holds out the bench and the only rows a node's `shots` may name (`demo`).
- **Unframed is a declaration, never an absence**: `task_framing: off` is the ablation arm. Absent front matter, the first framed mint decomposes `task.md`'s body into the tenant's task-context tree (keyed by `dataset_id_prefix`), never back here. A launch's own `task_text` frames its campaign alone (`MintLaid.framing`), never the dataset.

## Sole route for backend tunable changes

**The backend overlay (`dataset.yaml` `pipeline.nodes.{name}.config`) is the only way to switch model, provider, temperature or any `optimizer.param_keys` tunable — never edit the backend repo**, TermNorm included. An LLM node declaring no `model` raises. `route_order` is [`infrastructure/llm/CLAUDE.md`](../../infrastructure/llm/CLAUDE.md)'s.
