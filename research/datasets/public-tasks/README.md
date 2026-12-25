# Ordinary public tasks

Fourteen public text tasks of the kind people bring to a prompt: sort a request, name a clause, grade an answer, take a
term out of a sentence. They are here because a change to the optimizer that won on our own tasks with unwritten rules won
nothing on ordinary ones, and the ordinary ones we had were read while tuning.

**The banks have not been loaded yet.** The machine that wrote these definitions could not reach the hub, so no row has gone
through the loader. *Rows in the bank* is what the cut asks for, and a cell reads "not measured" where only a load can tell.
A set takes a seat only after it has loaded with at least 630 different rows.

## SEARCH and PROOF

- **SEARCH** sets may seat a campaign, and may be read.
- **PROOF** sets wait for a campaign's winner. **Nothing has read a score on the PROOF half**, and nobody reads its rows.
- **The coin.** The halves were drawn by the sha256 of each hub id, alternating inside each kind of work, and written down
  on 2026-12-25, before any model answered a row. No set changes sides.
- **Reserves.** A set that fails its load is left out, and the next reserve of its own half takes its place.
- **A seat needs 630 different rows**: 150 are the bench, the rest are searched.

## The sets

All are pinned to a hub revision; the full one is in each `dataset.yaml`. Licences are as the hub card states them.

| Set | Job | Source, revision | Licence | Rows in the bank | Labels | Commonest answer | Half |
|---|---|---|---|---|---|---|---|
| `vehicle-part` | which part of a car a complaint is about | `vic35get/nhtsa_complaints_dataset`, `943738a6` | Apache-2.0 | up to 810 | 9 | 11% by the cut | SEARCH |
| `bill-area` | which policy area a bill's title belongs to | `hheiden/us-congress-117-bills`, `9ed940e6` | MIT | up to 1,000 | 31 seen in 300 rows | not measured | SEARCH |
| `question-type` | which of ten kinds an open question is | `launch/open_question_type`, `1cf33ab6` | CC-BY-4.0 | up to 1,000 | 10 | 10% by the cut | SEARCH |
| `news-section` | which section a news item ran in | `heegyu/news-category-dataset`, `304a05a5` | CC-BY-4.0 | up to 900 | 15 | 7% by the cut | SEARCH, reserve 1 |
| `assistant-intent` | which of 59 things a user asks an assistant for | `mteb/amazon_massive_intent`, `940fd47a` | Apache-2.0 | up to 1,000 | 59 | not measured | PROOF |
| `clause-type` | which kind of contract clause a paragraph is | `coastalcph/lex_glue`, `c23fdff1` | CC-BY-4.0 | up to 1,000 | 25 | 4% by the cut | PROOF |
| `wiki-class` | which class the thing an article describes belongs to | `DeveloperOats/DBPedia_Classes`, `4d0aa960` | CC0-1.0 | up to 1,000 | 61 seen in 800 rows | not measured | PROOF |
| `cve-severity` | how severe a software weakness is | `stasvinokur/cve-and-cwe-dataset-1999-2025`, `f19a95aa` | CC0-1.0 | up to 800 | 4 | 25% by the cut | PROOF |
| `answer-grade` | grade a pupil's answer against the reference answer | `nkazi/SciEntsBank`, `abaadf77` | CC-BY-4.0 | up to 800 | 4 | 25% by the cut | PROOF |
| `symptom` | which illness a patient's words describe | `gretelai/symptom_to_diagnosis`, `722cfb0e` | Apache-2.0 | up to 853 | 22 | not measured | PROOF |
| `defined-term` | take the defined term out of a sentence | `nguha/legalbench`, `daec8237` | CC-BY-SA-4.0 | up to 687 | free answers | not measured | PROOF |
| `policy-answer` | does a privacy policy's sentence answer a question | `nguha/legalbench`, `daec8237` | MIT | up to 1,000 | not measured | not measured | PROOF, reserve 1 |
| `study-answer` | does a study's abstract answer its question yes, no or maybe | `qiaojin/PubMedQA`, `9001f285` | MIT | not measured | 3 | not measured | PROOF, reserve 2 |
| `finance-topic` | which of 20 numbered topics a finance tweet is about | `zeroshot/twitter-financial-news-topic`, `acbc8af2` | MIT | up to 1,000 | 20 | not measured | PROOF, reserve 3 |

*By the cut* is one label's share where every label fills its quota; a label with fewer rows moves it.

## Departures from the sources

- Rows are shuffled with the bank seed and a repeated text counts once, so no number compares with a published one.
- `clause-type`, `cve-severity`, `answer-grade`, `vehicle-part`, `question-type` and `news-section` take the same number of
  rows a label. All but `question-type` keep named labels only: `clause-type` the 25 commonest of 100, `answer-grade` four
  of its five grades.
- `answer-grade`, `study-answer`, `symptom`, `cve-severity`, `vehicle-part`, `question-type` and `news-section` read the
  source's `train` split.
- `wiki-class` asks for the middle of three class levels. `bill-area` shows the title alone, never the bill.
- `finance-topic` answers with a bare number, and nothing the solver is shown says what it stands for.
- The solver is shown the labels (`fixed_answers: true`) everywhere but in `defined-term`. All are graded by `em_match`.
