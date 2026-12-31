# promptpotter-self: PromptPotter optimizing its own optimizer

**Experimental, and not proven**: nothing it found has yet proved better than the prompts potter ships with. It is for
people who work on the optimizer. It runs from a checkout only, needs an OpenRouter key, and costs
money there. The steps, from a clone to a first round: [`potter-self`](../../../.claude/skills/potter-self/SKILL.md)
§ A first outer round.

An outer potter run rewrites the prompts potter itself works with, and may choose the model each step runs on. To
score a rewrite it runs potter with it, whole, on public datasets, and reads what share of the way to full marks each
of those inner runs went on rows it never searched; between two it cannot tell apart, it takes the cheaper
([`l4.md`](../../../docs/concepts/l4.md) § The measurand).

- **Six inner runs score each candidate**: question types (`trec-coarse-8b`) and word sorting twice each, and two sets
  of arithmetic. Two more, on court opinions (`legalbench-fods`), are held out: no round searches that task.
- **An inner run is the one you get**: potter's own defaults, over three rounds, with 100 rows held out. Seeds are fixed, so a second start replays every inner run of an optimizer nobody changed.
- **It stops at $2.50 or two rounds**, whichever comes first. The dollars are a cap, not an estimate. To spend less, cut
  rows or rounds, never datasets.
- **Left out of the known seats**: `hotpotqa-distractor` and `justlogic/d234`, whose inner runs mostly gained nothing
  ([`benchmarks.md`](../../../docs/research/benchmarks.md) § What the roster decided).

## Your own seats

Name a file of yours, kept outside the repo, as `PROMPTPOTTER_SELF_SEATS` in `.env`, and the panel is drawn from it:
six searched and two held out, half of each from a prompt an earlier run ended on.

```yaml
draw: 0                                  # another number draws other seats
seats:
  - {id: trec-0, inner_dataset: trec-coarse-8b, run_seed: 0}          # from the dataset's own prompt
  - id: trec-stuck                                                    # from the prompt a run ended on
    inner_dataset: trec-coarse-8b
    run_seed: 2
    inner_model: qwen/qwen3.7-flash                                   # left out: the dataset's own model
    start: {llm_only: {instruction: "Name the type of answer the question asks for."}}
  - {id: court-0, held_out: true, inner_dataset: legalbench-fods, run_seed: 0}
```

`run/dataset.yaml` names the shipped seats and `family.yaml` says the rest, with its reasons. `smoke/` is a fixture of
the offline run, never a paid run. What is still owed: [`roadmap.md`](../../../docs/specs/roadmap.md) § L4 closure.
