# WANLI on llama-3.1-8b

Natural language inference in three balanced classes.

**Use.** Nothing uses it: no `promptpotter-self` member seats it, its inner runs having carried no signal ([`benchmarks.md`](../../../docs/research/benchmarks.md)).

## Data

- **Source.** `alisawuffles/WANLI` on the Hugging Face hub, rev `61c95318`, split `test`: 5,000 pairs, of Liu et al.
  (2022), *WANLI: Worker and AI Collaboration for Natural Language Inference Dataset Creation*
  ([arXiv 2201.05955](https://arxiv.org/abs/2201.05955)). A language model wrote each pair after an ambiguous MultiNLI
  example, and people labelled it.
- **Labels.** `gold`: neutral 2,397, entailment 1,858, contradiction 745 in `test`.
- **The cut.** 500 rows a class, drawn with the bank seed and shuffled together: **1,500 rows**. The constant-answer floor
  is 33.3%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** CC BY 4.0, stated on the hub card. The tree holds no row of it.

## Departures

- The authors' test set is the search pool here and the classes are balanced, so no number compares with a published one.
- Three classes leave the floor at a third: read the origin against it, not against zero.
- Scored by `em_match` on the class name.
