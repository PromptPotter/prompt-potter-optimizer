# Ordinary public tasks

Thirty public text tasks of the kind people bring to a prompt: sort a request, grade an answer, take a name out of a
record, work out a figure. They are here because a change to the optimizer that won on our own tasks with unwritten
rules won nothing on ordinary ones, and the ordinary ones we had were read while tuning.

## Pool and proof

- **`pool`** sets tune: they may seat a campaign, and may be read.
- **`proof`** sets are put aside for a campaign's winner. Nobody reads their rows, and none sits in a search.
- **The coin** is the sha256 of the hub id: divisible by three is `pool`, everything else is `proof`. It was thrown before
  any model answered a row. The older ten (`vehicle-part` to `news-section`, `assistant-intent` to `defined-term`) were
  drawn before that rule, by the same sha256 alternating inside each kind of work, and keep their side.
- **A set that ever tuned is never proof.** A set may leave `proof` for `pool`, never the other way.
- **Sets of one hub share a side.**
- **A seat needs 630 different rows**: 150 are the bench, the rest are searched.

## The sets

All are pinned to a hub revision; the full one is in each `dataset.yaml`. Licences are as the hub card states them, or
where the row says. For the older ten, *rows* is the most the cut can give, and *by the cut* is one label's share where
every label fills its quota. For the other twenty, rows, labels and the commonest answer's share were counted when the
set was chosen; the machine that wrote their definitions could not reach the hub, so load each once before it is seated.

| Set | Job | Source, revision | Licence | Rows in the bank | Labels | Commonest answer | Side |
|---|---|---|---|---|---|---|---|
| `vehicle-part` | which part of a car a complaint is about | `vic35get/nhtsa_complaints_dataset`, `943738a6` | Apache-2.0 | up to 810 | 9 | 11% by the cut | pool |
| `bill-area` | which policy area a bill's title belongs to | `hheiden/us-congress-117-bills`, `9ed940e6` | MIT | up to 920 | 23 | 4% by the cut | pool |
| `question-type` | which of ten kinds an open question is | `launch/open_question_type`, `d2b3b179` | CC-BY-4.0 | up to 1,000 | 10 | 10% by the cut | pool |
| `news-section` | which section a news item ran in | `heegyu/news-category-dataset`, `304a05a5` | CC-BY-4.0 | up to 900 | 15 | 7% by the cut | pool |
| `workorder-urgency` | how urgent a maintenance work order is | `karthe05/maintenance-work-order-triage-data`, `b36e43ed` | MIT | 936 | 4 | 32% | pool |
| `tender-division` | which purchasing division a public tender belongs to | `sinceaihq/eurotender-cpv`, `f5578210` | CC-BY-4.0 | 1,000 | 41 | 12% | pool |
| `report-criterion` | which of 20 criteria an excerpt of a German report belongs to | `ReminiScenceAI/GermEval-SustainEval-2025`, `e7bda588` | Apache-2.0 | 1,000 | 20 | 5% | pool |
| `job-seniority` | how senior an advertised job is, from its title | `theirstack/united-kingdom-job-postings-dataset`, `bc1089a6` | CC-BY-4.0 | 884 | 5 | 35% | pool |
| `accident-defining-event` | which event defined an aircraft accident | `FuzzyLabs/ntsb-accident-extraction`, `b52a4e34` | CC0-1.0 | 980 | 10 | 10% | pool |
| `why-a-petition-was-refused` | why a petition was refused | `Bryson2345/petition-moderation-2022-2026`, `c638ff98` | CC-BY-4.0 | 900 | 4 | 25% | pool |
| `assistant-intent` | which of 59 things a user asks an assistant for | `mteb/amazon_massive_intent`, `940fd47a` | Apache-2.0 | up to 1,000 | 59 | not measured | proof |
| `wiki-class` | which class the thing an article describes belongs to | `DeveloperOats/DBPedia_Classes`, `4d0aa960` | CC0-1.0 | up to 1,000 | 61 seen in 800 rows | not measured | proof |
| `cve-severity` | how severe a software weakness is | `stasvinokur/cve-and-cwe-dataset-1999-2025`, `f19a95aa` | CC0-1.0 | up to 800 | 4 | 25% by the cut | proof |
| `answer-grade` | grade a pupil's answer against the reference answer | `nkazi/SciEntsBank`, `abaadf77` | CC-BY-4.0 | up to 800 | 4 | 25% by the cut | proof |
| `symptom` | which illness a patient's words describe | `gretelai/symptom_to_diagnosis`, `722cfb0e` | Apache-2.0 | up to 853 | 22 | not measured | proof |
| `defined-term` | take the defined term out of a sentence | `nguha/legalbench`, `daec8237` | CC-BY-SA-4.0 | up to 687 | free answers | not measured | proof |
| `caller-request` | which of 26 requests a caller makes | `splevine/dstc11-intent`, `76f096d1` | Apache-2.0 | 1,017 | 26 | 4% | proof |
| `museum-earliest-year` | the earliest year a museum object can date from | `nyuuzyou/ClevelandMuseumArt`, `f19b039e` | CC0-1.0 | 950 | free, 260 different | 7% | proof |
| `coin-moneyer-name` | who had a Roman Republican coin struck | `dejp3/republican-coins-PAS`, `df30c3be` | CC-BY-4.0 | 969 | free, 94 different | 3% | proof |
| `hurt-body-part` | which part of the body was hurt | `Gydeai/oiics-3.0-injury-coding-bench`, `342b409e` | CC0-1.0 | 986 | 17 | 6% | proof |
| `find-meeting-time` | find the slot that fits everybody's calendar | `tuandunghcmut/natural-plan-benchmark`, `3f625a7b` | CC-BY-4.0 | 1,000 | free, 116 different | 6% | proof |
| `table-sum` | calculate a figure from a company table | `kensho/bizbench`, `c3496f4a` | Apache-2.0; TAT-QA beneath it CC-BY-4.0 | 1,000 | free, 913 different | 1% | proof |
| `maths-and-units` | work out a short maths exercise | `Muennighoff/natural-instructions`, `a29a9757` | Apache-2.0 in both source repositories, none on the card | 1,000 | free, 542 different | 4% | proof |
| `story-questions` | answer a question on a tiny story | `Muennighoff/babi`, `6561ff77` | CC-BY-3.0 on `facebook/babi_qa`, none on this copy | 900 | free, 22 different | 11% | proof |
| `relation-of-marked-nouns` | how two marked nouns relate, and which way | `SemEvalWorkshop/sem_eval_2010_task_8`, `d5832590` | CC-BY-3.0 in the task's own release, none on the card | 1,000 | 18 | 16% | proof |
| `clinic-talk-note-section` | which section of the note a doctor's talk belongs to | `Serj/mts-dialog-course`, `14993e35` | CC-BY-4.0 | 807 | 20 | 15% | proof |
| `kind-of-text-edit` | what an edit of a sentence was for | `wanyu/IteraTeR_human_sent`, `e22e0371` | Apache-2.0 | 896 | 3 | 34% | proof |
| `purpose-of-a-citation` | why a paper cites another | `tasksource/scicite`, `6b569c1b` | Apache-2.0 in the authors' repository, unknown on the card | 750 | 3 | 33% | proof |
| `kind-of-work-accident` | which of 24 kinds of accident happened | `Gydeai/oiics-3.0-injury-coding-bench`, `342b409e` | CC0-1.0 | 914 | 24 | 4% | proof |
| `food-class-of-a-description` | which of 25 food classes a description belongs to | `disi-unibo-nlp/feast-foodex2`, `7e4e938c` | CC-BY-4.0; the card asks to check the terms of the EU portal before reuse | 875 | 25 | 4% | proof |

## Left out

Each was a member and is not usable as a seat:

- `clause-type` (`coastalcph/lex_glue`): a plain prompt already answers 87 of 100.
- `finance-topic` (`zeroshot/twitter-financial-news-topic`): its labels are bare numbers nobody can guess, 2 of 100.
- `policy-answer` (`nguha/legalbench`) and `study-answer` (`qiaojin/PubMedQA`): the start stands at what the commonest
  answer alone gives.

## Rows that count once

Compared by hub, config and split, no set here is another one, or a definition elsewhere in the repository, under a
second name. What lies close:

- **`hurt-body-part` and `kind-of-work-accident` count as one source.** They ask two questions of injury reports from one
  hub, out of its `test` and its `train` file, so a result on both is not two independent results.
- `defined-term` and [`legalbench-fods`](../legalbench-fods/) share the hub `nguha/legalbench` and no config. The latter
  has tuned, and `defined-term` keeps the side it had.
- `find-meeting-time` is the calendar task of Natural Plan. [The roster](../../../docs/research/benchmarks.md) holds an
  older reading of that benchmark, taken before this set was put aside; no definition of it is left in the tree.

## Departures from the sources

- Rows are shuffled with the bank seed and a repeated text counts once, so no number compares with a published one.
- A set with a `stratum` takes up to the same number of rows of each stratum, and only of the `strata` it names. So
  `answer-grade` keeps four of its source's five grades, `story-questions` three of the twenty bAbI tasks, `table-sum` the
  TAT-QA part of BizBench and `tender-division` the tenders in English.
- `split` and `data_files` say which part of a source is read; most read what the source calls `train`.
- `wiki-class` asks for the middle of three class levels. `bill-area` shows the title alone, never the bill.
- `question-type` is read from the hub's own table copy, since the repository itself holds a loading script.
- The solver is shown the labels where `fixed_answers: true`, so a start prompt does not list them. `tender-division` and
  `report-criterion` answer with a code, and their start prompts say what each code stands for.
- All are graded by `em_match` but `table-sum`, whose answers are compared as numbers.
