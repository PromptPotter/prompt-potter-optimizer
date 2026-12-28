# An optimizer shipped from your own package

The smallest optimizer the bench runs from outside the package: its node members registered through
entry points, its manifest a folder in the install — nothing under `promptpotter/` names it. Copy
the directory, rename `example`, and replace the four members.

| File | What it is |
|---|---|
| `pyproject.toml` | The registration: one `promptpotter.optimizer_nodes` entry per member, under the name a manifest row's `member` says. |
| `example/pipeline.yaml` | The manifest. `default` walks the rows `draw`, `rephrase`, `reword`, `score` and `keep`: a sampler, the proposing member `propose`, the member `reword` adding one arm answered in its own reply model (`schema_family`), the bench's measurement and a selector, each row named apart from its `member` — the least a round takes. Its folder's name is what `optimization.optimizer` selects. |
| `example_optimizer/members.py` | The four members. Every arm the `rephrase` row makes carries the variation `example:rephrase` in its lineage: a row's name, never its member's. |
| `example_optimizer/prompts.py` | What `propose` and `reword` send. |

## Install and check

```bash
pip install -e .
cp -r example "$PROMPTPOTTER_HOME/optimizers/example"
python -c "from promptpotter.application.optimizer_manifest import optimizer_names; from promptpotter.infrastructure.store.root import Root; print(optimizer_names(Root.from_env()))"
```

It lists `example` beside the shipped optimizers: a folder `<home>/optimizers/<name>/` holding a
`pipeline.yaml` is an optimizer, under any name none ships (a shipped name's folder there is that
manifest's shadow). `GET /optimizers` serves it with its folder as its `origin`. A node's reply
schema is the `response_model` its member declares, as `reword`'s is; a row binding a
`schema_family` its member declares no model for is refused at selection. A row whose `member` is the library's `rewrite` needs no code at all: its
`member_data` states the reply's `form`, its template's `slots` and the child's `changes`
(`promptpotter/application/optimizers/rewrite.py::RewriteData`), as CAPO's two rewrites do.

## Run it

`optimization.optimizer: example` in a campaign's config selects it, and `nodes.{name}.config`
adjusts its knobs, at every entry point. At zero spend, from a PromptPotter checkout, with the
folder laid in `$PROMPTPOTTER_HOME`:

```bash
python scripts/offline_run.py --optimizer example --straight   # prints the folder it ran in
```

The gate runs exactly this from a scratch venv and home (`scripts/gate.py --only optimizer-plugin`),
so a change to the plug point that breaks this package fails CI.

## What you are building on

Everything `members.py` and `prompts.py` use, and nothing else:

| You write | Against |
|---|---|
| A knobs model per member | `StrictModel`, each field `Annotated[T, Knob(Estimand, …)]`. The manifest's `nodes.{name}.config` is validated as it. |
| A member per manifest node | The Protocol of its node type in `promptpotter/application/optimizer_contract.py` — here `Sampler`, `Proposer`, `RankingSelector`. Each subclasses that Protocol, states `name` and `kind`, and overrides only the declarations it uses (`knobs`, `sees`, `reads` …) and its type's own members. A `RankingSelector` returns a `Ranking`, the arms that may win and the part they rank on; the bench reads their levels, crowns, holds, breaks a tie and files the decision a resume makes again (`optimizer_contract.py::RankedWinner`). |
| The round, inside a member | `ctx: NodeContext` (`promptpotter/application/optimizer_contract.py`, the bench's implementation beside it): `ctx.knobs(YourKnobs)`, typed; `ctx.round_num`; `ctx.read(Kind)` for each read the member names under `sees`, refused at load where the member cannot hold it — `Lineage` holds the parent and `population`, the individuals the run carries, which a selector replaces through `Selection.ranked`, best first, a `survival` node after it keeping the top μ; `Replay` its `rng()` for a draw a resume repeats and `decide(inputs, outcome)` to put a decision on the record; `Calls` its `fill(**values)` for the node's template and `ask_each({idx: prompt})` for its llm calls, each reply a `Replied` (`said`, the text, beside the call that said it). |
| What a member returns | `nodes.RoundSamples`, `nodes.Proposals`, `nodes.Ranking`; a selector reads `nodes.MeasuredRound`. |
| An arm, from a reply | A rewrite (`promptpotter/application/optimizers/rewrite.py::Rewrite`), which `Propose` subclasses: an llm proposer declaring its reply's `form` (`tag`, `fence` or `array`), whose `self.child(ctx, node, parents, raw, changes)` takes the `Replied` reply and lands its text or, out of form, one refused child, through `Children.child` (its `built_from` names the reply item each child came from, `raw.item()`) — the one writer of an individual, which stamps this node's variation and has the bench admit the child as it is made (`promptpotter/application/bench/children.py`); a node later in the walk changes one through `Children.edit` (`Rewrite.rewrite`). A knobs model subclassing `nodes.RewriteKnobs` declares in its one `rewrites` knob whether the reply replaces the node's whole prompt (`prompt`, landing in the field the node declares as `prompt_info.rewrite_field`) or names the one field it replaces; the member's `prompt_arity` (`none` / `one` / `each`) says how many prompt nodes it writes, and both are checked against the pipeline before a mint spends. A member of arity `one` reads its node as `ctx.read(Target).prompt_node`. `rewrite.task_description(ctx, node)` is the campaign's framing for a template. |
| The state a round banks | The population is the bench's and needs no code. |
| What else a round banks | A `StateSlice` subclass per kind of state (`promptpotter/domain/optimizer_state.py`), registered under its `kind`. A member declares the parts it `reads` and `writes` (here none) and reaches them as `ctx.slice(Kind)` / `ctx.put(value)`; the roster's members ARE the declaration, and a roster leaving a read kind unwritten, or written twice, is refused at load. A member reaching another's knobs or decisions names its class under `consults`. |
| What the harness asks a member | The proposer's `arms`, here; `limits`, `round_facts` and the rest default on `nodes.NodeMember`, a proposer's `arms` and `opening` on `nodes.Proposer`. |
| The manifest | A folder holding `pipeline.yaml`, laid at `<home>/optimizers/<name>/` (`optimizer_manifest.py::optimizer_directory`). A row naming its `member` states no `type`: the member's `kind` is the row's. |

A plugin is trusted code loaded into the process, it may not take a name a built-in holds, and one
that fails to import stops PromptPotter at startup.
