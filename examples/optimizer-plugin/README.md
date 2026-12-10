# An optimizer shipped from your own package

The smallest optimizer the bench runs, registered through entry points alone — nothing under
`promptpotter/` names it. Copy the directory, rename `example`, and replace the three members.

| File | What it is |
|---|---|
| `pyproject.toml` | The registration: one `promptpotter.optimizer_nodes` entry per member, one `promptpotter.optimizer_manifests` entry for the manifest's directory. |
| `example_optimizer/pipeline.yaml` | The manifest. `default` walks a sampler, the proposing node `propose`, the bench's measurement and a selector — the least a round takes. |
| `example_optimizer/members.py` | The three members and the manifest's `ManifestDir`. Every arm `propose` makes carries the variation `example:propose` in its lineage. |
| `example_optimizer/prompts.py` | What `propose` sends. |

## Install and check

```bash
pip install -e .
python -c "from promptpotter.application.optimizer_contract import MANIFESTS; print(MANIFESTS.origins['example'])"
```

It prints `example-optimizer: example_optimizer.members:MANIFEST`, the distribution and entry point
that registered the name. `GET /optimizers` serves the same origin.

## Run it

`optimization.optimizer: example` in a campaign's config selects it, and `nodes.{name}.config`
adjusts its knobs, at every entry point. At zero spend, from a PromptPotter checkout:

```bash
python scripts/offline_run.py --optimizer example --straight   # prints `leg example <entry>`
```

The gate runs exactly this from a scratch venv (`scripts/gate.py --only optimizer-plugin`), so a
change to the plug point that breaks this package fails CI.

## What you are building on

Everything `members.py` and `prompts.py` use, and nothing else:

| You write | Against |
|---|---|
| A knobs model per member | `StrictModel`, each field `Annotated[T, Knob(Estimand, …)]`. The manifest's `nodes.{name}.config` is validated as it. |
| A member per manifest node | The Protocol of its node type in `promptpotter/application/optimizer_contract.py` — here `Sampler`, `Proposer`, `RankingSelector`. Each subclasses that Protocol, states `name` and `kind`, and overrides only the declarations it uses (`knobs`, `sees`, `reads` …) and its type's own members. A `RankingSelector` returns a `Ranking`, a score per candidate; the bench crowns, holds and breaks a tie off it (`optimizer_contract.py::RankingSelector`). |
| The round, inside a member | `ctx: NodeContext` (`promptpotter/application/optimizer_contract.py`, the bench's implementation beside it): `ctx.knobs(YourKnobs)`, typed; `ctx.round_num`; `ctx.read(Kind)` for each read the member names under `sees`, refused at load where the member cannot hold it — `Lineage` holds the parent and `population`, the individuals the run carries, which a selector replaces through `Selection.ranked`, best first, a `survival` node after it keeping the top μ; `Replay` its `rng()` for a draw a resume repeats and `decide(inputs, outcome)` to put a decision on the record; `Calls` its `fill(**values)` for the node's template and `ask_each({idx: prompt})` for its llm calls. |
| What a member returns | `nodes.RoundSamples`, `nodes.Proposals`, `nodes.Ranking`; a selector reads `nodes.MeasuredRound`. |
| An arm, from a reply | `paper_templates.child(ctx, node, parents, raw, changes)`, which writes it through `Children.child` — the one writer of an individual, which stamps this node's variation and has the bench admit the child as it is made (`promptpotter/application/bench/children.py`); a node later in the walk changes one through `Children.edit`. A knobs model subclassing `nodes.RewriteKnobs` declares in its one `rewrites` knob whether the reply replaces the node's whole prompt (`prompt`, landing in the field the node declares as `prompt_info.rewrite_field`) or names the one field it replaces; the member's `prompt_arity` (`none` / `one` / `each`) says how many prompt nodes it writes, and both are checked against the pipeline before a mint spends. A member of arity `one` reads its node as `ctx.read(Target).prompt_node`. `paper_templates.task_description(ctx, node)` is the campaign's framing for a template. |
| The state a round banks | The population is the bench's and needs no code. |
| What else a round banks | A `StateSlice` subclass per kind of state (`promptpotter/domain/optimizer_state.py`), registered under its `kind`. A member declares the parts it `reads` and `writes` (here none) and reaches them as `ctx.slice(Kind)` / `ctx.put(value)`; the roster's members ARE the declaration, and a roster leaving a read kind unwritten, or written twice, is refused at load. A member reaching another's knobs or decisions names its class under `consults`. |
| What the harness asks a member | The proposer's `arms`, here; `limits`, `round_facts` and the rest default on `nodes.NodeMember`, a proposer's `arms` and `opening` on `nodes.Proposer`. |
| The manifest | `ManifestDir(name, directory)`, the directory holding `pipeline.yaml`. |

A plugin is trusted code loaded into the process, it may not take a name a built-in holds, and one
that fails to import stops PromptPotter at startup.
