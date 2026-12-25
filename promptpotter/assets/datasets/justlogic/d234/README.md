# JustLogic d234 — deductive reasoning, depths 2 to 4

3-class deductive reasoning (Chen 2025, `michaelchenkj/JustLogic`, [arXiv 2501.14851](https://arxiv.org/abs/2501.14851)):
given a paragraph of logical premises and a claim, answer `TRUE` / `FALSE` / `Uncertain`. Synthetic
and knowledge-independent — no factual recall.

## The cut

An iid random mix of JustLogic depths 2, 3 and 4, interleaved before numbering, so any `n`-sample
prefix is an iid draw across d2/d3/d4. The depths, the per-depth count and the seed are all derived
from the `source:` this definition and its `family.yaml` lay together, cut by the `columns` recipe
(`promptpotter/domain/dataset_source.py::stratified`) — read them there; a new combination such as
`justlogic/d34` needs a dataset dir and no code.

**Each cut is a separate dataset name, never a re-cut of another** — owned by
[`research/datasets/CLAUDE.md`](../../../../../research/datasets/CLAUDE.md) § L4 — `promptpotter-self`; here that means a
cross-cut comparison reads a difference of δ scales, not of capability.

Three things no other file carries:

- **The authors' canonical test set is withheld** (leakage control), so numbers here are NOT
  leaderboard-comparable. HF `train` is the public training fold.
- **Mode-prediction baseline = 33%.** Per-depth label distribution is ~balanced, so a class bias the
  pipeline shows is a reasoning failure, not a label-skew artifact.
- **Seed 7 is no L4 seat** (operator, 2026-08-02): its origin measured lowest, and a fresh screen cannot tell hard from impossible.

## Pinning

The model, provider and the `output_schema` that carries the answer enum live in `../family.yaml::pipeline`;
the pin rationale in
[`docs/operations/datasets.md`](../../../../../docs/operations/datasets.md) § The model a dataset runs.
`provider` is operator-locked engine-wide (a cost lever, never any dataset's to open). `model`
COULD be an axis now — the engine searches it wherever a node lists it — and this dataset
deliberately does not: its menu is one model under two ROUTES (`:nitro` and plain), so opening it
would let L1 flip the host while reporting a prompt.

**The `:nitro` suffix is a deliberate speed trade.** Nitro routes each call to the fastest upstream,
so a `seed` buys nothing across stacks and is not set — inner-run noise is drawn fresh per arm
instead of cancelling as common random numbers in the paired (variant − origin) outer diff, raising
the bar every optimizer prompt verdict must clear. Panel size is the lever that buys
minimum-detectable-effect back. A true pin needs OpenRouter provider pass-through or a single-stack
provider — both operator calls, not loop decisions.
