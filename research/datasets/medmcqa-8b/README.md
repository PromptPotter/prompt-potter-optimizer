# MedMCQA on llama-3.1-8b

Four-option medical entrance exam questions.

**Use.** No `promptpotter-self` member seats it; kept for the runs [`benchmarks.md`](../../../docs/research/benchmarks.md) quotes on it (`medmcqa-8b`).

## Data

- **Source.** `openlifescienceai/medmcqa` on the Hugging Face hub, rev `91c6572c`, split `validation`: 4,183 questions, of
  Pal et al. (2022), *MedMCQA: A Large-scale Multi-Subject Multi-Choice Dataset for Medical domain Question Answering*
  ([arXiv 2203.14371](https://arxiv.org/abs/2203.14371)).
- **Labels.** `cop`, the letter of the right option: a 1,348, b 1,085, c 925, d 825 in `validation`. The explanation
  column is not read.
- **The cut.** 400 rows a letter, drawn with the bank seed and shuffled together: **1,600 rows**. The constant-answer floor
  is 25.0%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** Apache-2.0, stated on the hub card; the authors' repository (`medmcqa/medmcqa` on GitHub) is MIT. The tree
  holds no row of it.

## Departures

- The authors' validation set is the search pool here and the letters are balanced, so no number compares with a
  published one.
- Dental questions are about a third of `validation`.
- An earlier screen of this set on this solver read 53%
  ([`benchmarks.md`](../../../docs/research/benchmarks.md) § Every dataset we measured), on another cut and prompt, so it
  is no origin of this definition.
- The questions ask for recall, and a prompt supplies no missing fact: the reachable gain may be small.
- Scored by `label_match`: `em_match` drops the article "a", which is a gold here.
