# ShARC rule reading on llama-3.1-8b

Apply a rule from a government page to a person's situation: the decision step of ShARC, in four balanced classes.

**Use.** Nothing uses it: no `promptpotter-self` member seats it, its inner runs having carried no signal ([`benchmarks.md`](../../../docs/research/benchmarks.md)).

## Data

- **Source.** ShARC, Saeidi et al. (2018), *Interpretation of Natural Language Rules in Conversational Machine Reading*
  ([arXiv 1809.01494](https://arxiv.org/abs/1809.01494)). Read from the mirror `tasksource/sharc` on the Hugging Face hub,
  rev `fa4605de`, split `train` (19,788 rows): the authors' `UCLNLP/sharc` holds a loading script and no data file, and
  its answer column holds the follow-up question itself where one is due, which no closed label set covers.
- **Labels.** The mirror's `label`: the authors' answer where it is Yes, No or Irrelevant, and `Clarification needed` where
  it is a follow-up question. In `train`: No 6,421, Clarification needed 6,152, Yes 6,071, Irrelevant 1,144.
- **The mirror against the source.** Every mirror row was joined by `utterance_id` to the source's `train` (the hub's own
  parquet conversion of `UCLNLP/sharc`, `ba74859a`): all 19,788 are found and every label agrees. The lines of 2,969 rule
  texts and 2,957 histories stand in another order, and 547 Irrelevant rows carry a situation the source leaves blank.
- **The cut.** 300 rows a class, drawn with the bank seed and shuffled together: **1,200 rows**. The constant-answer floor
  is 25.0%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** CC BY-SA 3.0, stated on the authors' hub card (`UCLNLP/sharc`). The mirror's own card states none. The tree
  holds no row of it.

## Departures

- ShARC scores the decision and the wording of the follow-up question; only the decision is asked here, so no number
  compares with its leaderboard.
- About two rows share a rule text, so a bench row can have a sibling in the search pool: another question, situation or
  history under one rule, never the same query.
- No Irrelevant row holds a history, so a filled history rules that class out.
- Scored by `em_match` on the class name.
