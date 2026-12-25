# BANKING77 on llama-3.1-8b

Choose which of 77 intents a bank customer's message states.

**Use.** No `promptpotter-self` member seats it; kept for the runs [`benchmarks.md`](../../../docs/research/benchmarks.md) quotes on it (`banking77-8b`).

## Data

- **Source.** `PolyAI/banking77` on the Hugging Face hub, rev `18469841`, split `train`: 10,003 messages, of Casanueva et
  al. (2020), *Efficient Intent Detection with Dual Sentence Encoders*
  ([arXiv 2003.04807](https://arxiv.org/abs/2003.04807)).
- **Labels.** The intent's name, 77 distinct; under `em_match`'s normalization they stay 77 distinct, non-empty golds.
- **The cut.** 16 rows an intent, drawn with the bank seed and shuffled together: **1,232 rows**. The constant-answer floor
  is 1.3%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** CC BY 4.0, stated on the hub card, whose section on personal information reads "[N/A]". The tree holds no
  row of it.

## Departures

- The search pool is cut from the authors' training set and the intents are balanced; their 3,080 test messages are not
  used.
- A 100-row bench reads an intent about once, and some never.
- An earlier screen of this set on this solver read 40%
  ([`benchmarks.md`](../../../docs/research/benchmarks.md) § Every dataset we measured), on another cut and prompt, so it
  is no origin of this definition.
- Scored by `em_match` on the whole intent name.
