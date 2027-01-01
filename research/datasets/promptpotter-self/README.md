# promptpotter-self: PromptPotter optimizing its own optimizer

**Experimental, and not proven**: nothing it found has yet proved better than the prompts potter ships with. It is for
people who work on the optimizer. It runs from a checkout only, needs an OpenRouter key, and costs
money there. The steps, from a clone to a first round: [`potter-self`](../../../.claude/skills/potter-self/SKILL.md)
§ A first outer round.

An outer potter run moves one setting of potter at a time, or two that belong together: how long the text it writes may
be, how long it thinks, how many questions it reads, how many each round asks, and what its critique is shown. To score
a change it runs potter with it, whole, on public datasets, and reads where each of those inner runs ended on rows it
never searched. Price counts as in any run: twice the price must buy more than 3 points, half may cost up to 3
([`l4.md`](../../../docs/concepts/l4.md) § The measurand).

- **Six inner runs score each candidate**: question types (`trec-coarse-8b`) and arithmetic
  (`bigbench-multistep-arithmetic-two/8b`), three seeds each. Two more, on deduction (`justlogic/d234`), are held out: no
  round searches that task. Six see only a large difference; a pool of your own can draw more.
- **An inner run is the one you get**: potter's own defaults, over three rounds, with 100 rows held out. Seeds are fixed, so a second start replays every inner run of an optimizer nobody changed.
- **It stops at $2.50 or two rounds**, whichever comes first. The dollars are a cap, not an estimate. To spend less, cut
  rows or rounds, never datasets.
- **Left out of the searched seats**: `hotpotqa-distractor` and `justlogic/d234`, whose inner runs mostly gained nothing
  ([`benchmarks.md`](../../../docs/research/benchmarks.md) § What the roster decided), and word sorting, the small
  arithmetic set and `legalbench-fods`, which hold too few rows for one inner run.

## Your own seats

Name a file of yours, kept outside the repo, as `PROMPTPOTTER_SELF_SEATS` in `.env`, and the panel is drawn from it: as
many seats of each role as it asks for, half of each from a prompt an earlier run ended on.

```yaml
draw: 0                                  # another number draws other seats
searched: 24                             # 12 from the dataset's own prompt, 12 stuck
held_out: 8
seats:
  - {id: trec-0, inner_dataset: trec-coarse-8b, run_seed: 0}          # from the dataset's own prompt
  - id: trec-stuck                                                    # from the prompt a run ended on
    inner_dataset: trec-coarse-8b
    run_seed: 2
    inner_model: qwen/qwen3.7-flash                                   # left out: the dataset's own model
    start: {llm_only: {instruction: "Name the type of answer the question asks for."}}
    came_from: <campaign id>             # that run, or the ids of the rows its writers read: read: [3, 17, 42]
  - {id: logic-0, held_out: true, inner_dataset: justlogic/d234, run_seed: 0}
```

A round asks every searched seat only where the campaign says so: give `adaptive_queue`'s `sp_budget_round` the file's
`searched` ([`potter-self`](../../../.claude/skills/potter-self/SKILL.md) § A first outer round). A seat is refused by
name, with what to change, where

- its dataset holds fewer rows than one inner run asks, each once: 420 at potter's own settings (100 held out, 200 the
  writer reads, 40 in each of three rounds), and for a stuck start those its writers read besides, so about 620;
- it starts with less than 20 points of room above it;
- its `start:` names neither the run it came from nor the rows that run read.

`run/dataset.yaml` names the shipped seats and `family.yaml` says the rest, with its reasons. `smoke/` is a fixture of
the offline run, never a paid run. What is still owed: [`roadmap.md`](../../../docs/specs/roadmap.md) § L4 closure.
