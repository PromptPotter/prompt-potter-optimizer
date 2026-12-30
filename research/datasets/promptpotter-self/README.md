# promptpotter-self: PromptPotter optimizing its own optimizer

**Experimental, and not proven**: nothing it found has yet proved better than the prompts potter ships with. It is for
people who work on the optimizer. It runs from a checkout only, needs an OpenRouter key, and costs
money there.

```bash
python -m promptpotter new promptpotter-self/run --preview   # what it may cost; starts nothing
python -m promptpotter new promptpotter-self/run
```

An outer potter run rewrites the prompts potter itself works with, and may choose the model each step runs on; a
candidate whose inner runs cost more than usual loses up to a fifth of its score. To score a rewrite it runs potter with it, whole, on
public datasets, and reads how much each of those inner runs gained on rows it never searched
([`l4.md`](../../../docs/concepts/l4.md) § The measurand).

- **Six inner runs score each candidate**: question types (`trec-coarse-8b`) and word sorting twice each, and two sets
  of arithmetic. Two more, on court opinions (`legalbench-fods`), are held out: no round searches that task.
- **An inner run is the one you get**: potter's own defaults, over three rounds, at temperature 0, with 100 rows held
  out. Seeds are fixed, so a second start replays every inner run of an optimizer nobody changed.
- **It stops at $2.50 or two rounds**, whichever comes first. The dollars are a cap, not an estimate. To spend less, cut
  rows or rounds, never datasets.
- **Left out of the known seats**: `hotpotqa-distractor` and `justlogic/d234`, whose inner runs mostly gained nothing
  ([`benchmarks.md`](../../../docs/research/benchmarks.md) § What the roster decided).

`run/dataset.yaml` names the seats and `family.yaml` says the rest, with its reasons. `smoke/` is a fixture of
the offline run, never a paid run. What is still owed: [`roadmap.md`](../../../docs/specs/roadmap.md) § L4 closure.
