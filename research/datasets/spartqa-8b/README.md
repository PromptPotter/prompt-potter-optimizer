# SpartQA on llama-3.1-8b

Spatial puzzles: which of two objects stands in the asked relation, by chaining the relations a scene states.

**Use.** Nothing uses it: no `promptpotter-self` member seats it, and no doc quotes a run on it.

## Data

- **Source.** SpartQA's generated set, Mirzaee et al. (2021), *SPARTQA: A Textual Question Answering Benchmark for Spatial
  Reasoning*, NAACL ([2021.naacl-main.364](https://aclanthology.org/2021.naacl-main.364)), its choose-object questions as
  `tasksource/spartqa-mchoice` on the Hugging Face hub, rev `d29ba456`, split `train`: 22,749 questions.
- **Labels.** `answer`, the option's index: 0 the first object, 1 the second, 2 "both of them", 3 "none of them". In
  `train`: 5,771, 5,764, 10,085 and 1,129.
- **The cut.** 300 rows an option, drawn with the bank seed and shuffled together, a repeated question kept once: **1,199
  rows**. The constant-answer floor is 25.0%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** MIT, stated on the hub card; the authors' generator (`HLR/SpartQA_generation` on GitHub) is MIT too. The
  scenes are generated. The tree holds no row of it.

## Departures

- The answers are balanced by option, where the source has 5% "none of them", so no number compares with a published one.
- A few scenes carry two of the rows, with different questions.
- Scored by `label_match` on the option's number.
