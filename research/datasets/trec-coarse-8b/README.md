# TREC coarse on llama-3.1-8b

Six-way question classification: the type of answer a question asks for.

**Use.** No `promptpotter-self` member seats it; kept for the runs [`benchmarks.md`](../../../docs/research/benchmarks.md) quotes on it (`trec-coarse-8b`).

## Data

- **Source.** `SetFit/TREC-QC` on the Hugging Face hub, rev `0a34640b`, split `train`: 5,452 questions, the
  training set of Li & Roth (2002), *Learning Question Classifiers*, COLING ("Training set 5(5500 labeled
  questions)" on [cogcomp.seas.upenn.edu/Data/QA/QC](https://cogcomp.seas.upenn.edu/Data/QA/QC/)), converted by the
  repo's `prepare.py` from `train_5500.label`. The authors' test set is the 500 TREC 10 questions (`TREC_10.label`,
  the hub's `test` split), not used here. `CogComp/trec` is a script repo, which `datasets` 5 refuses.
- **Labels.** The coarse code, `label_coarse_original`: ABBR (abbreviation), DESC (description and abstract
  concepts), ENTY (entities), HUM (human beings), LOC (locations), NUM (numeric values), as the repo's
  `question_types.txt` names them. Codes, not names: each is one token, none holds an article or punctuation, so
  `em_match`'s normalization leaves every gold non-empty (`abbr`, `desc`, …) and a reply's case never decides.
- **The cut.** 200 rows per coarse class, drawn per class with the bank seed (`stratum: label_coarse_original`,
  `per_stratum: 200`), shuffled together. Train holds only 86 ABBR questions, so ABBR gives 86; NUM's 200 draws
  repeat 3 questions, which the bank keeps once. **1,083 rows**: ABBR 86, DESC 200, ENTY 200, HUM 200, LOC 200,
  NUM 197. The modal class is 18.5%.
- **Split.** 100 rows held out as the bench (`dataset_split.bench: 100`), the rest the search pool.
- **Licence.** None stated: the `SetFit/TREC-QC` card names none, `CogComp/trec`'s card says `license: unknown`, and
  the CogComp page states no terms. The TREC terms for the question text itself are not verified.

## Departures

- The approved cut was 1,200 rows at 200 per class; ABBR's 86 caps it at 1,083. Reaching 1,200 means another cut
  (more than 200 of the other five classes, which unbalances them against ABBR), the operator's to choose.
- The pool is the authors' training set, and the class balance is ours, not train's (ABBR 1.6%, ENTY 22.9% there), so
  a number here is not comparable to a TREC-10 test accuracy.
- Scored by `em_match`.
