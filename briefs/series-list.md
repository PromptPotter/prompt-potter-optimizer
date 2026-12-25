# The clean series, v0.9.2 to e6aa9a9dc: 48 commits

**The last tree is e6aa9a9dc's, byte for byte**, generated files included; the last commit after it holds the two manual pages alone.
Files and lines leave out generated files; the totals at the end give both. "Inside only" means nobody using v0.9.2 notices.

| # | Subject | Files | Added | Deleted | What a user of v0.9.2 notices |
|---:|---|---:|---:|---:|---|
| 1 | refactor(landing): no release migrates run data any more | 106 | +256 | −14,612 | an update never rewrites your old runs: every stored file loads, or the update stops and names it |
| 2 | feat(landing): one command drops run data, and says first what goes | 38 | +737 | −617 | one command clears old run data, after saying what goes; an update copies the data folder before it changes it |
| 3 | refactor(l4): a candidate is judged once, by the optimizer that will run it | 46 | +353 | −257 | in self-optimization, a candidate you wrote that cannot run is named as yours |
| 4 | refactor(scoring): a formula calls one table of functions | 19 | +362 | −229 | a scoring formula can do arithmetic, matching and JSON fields in one language |
| 5 | feat(bench): a dataset split can hold rows back for validation | 16 | +168 | −48 | a dataset can keep rows back that no optimizer ever sees |
| 6 | feat(landing): a stored file goes stale only when what its reader reads of it moves | 79 | +631 | −483 | a sampling setting outside a model's stated range is refused before the call, by name |
| 7 | feat(scoring): a formula reads a sample's cost, speed and answer under one table of names | 60 | +939 | −1,201 | a scoring formula can read a sample's cost, speed and answer |
| 8 | refactor(store): a run waiting on another is woken by its write or its end | 33 | +470 | −309 | a run waiting on another starts the moment that one ends |
| 9 | feat(scoring): a campaign's grading is one map of named parts | 232 | +3,834 | −3,306 | grading is one `evaluator:` map, which the page's sliders can write; a dataset that still says `scoring:` has to be edited once |
| 10 | refactor(api): every read answers in one envelope, and a refusal's code names its kind | 24 | +164 | −231 | for API users: every answer has one outer shape, and a refusal carries a code |
| 11 | feat(optimizers): what an optimizer picks winners by is a named part of the evaluator | 78 | +1,318 | −850 | you name what CAPO, GEPA and LEVI pick their winners by |
| 12 | feat(scoring): an LLM judge is a model call inside an evaluator part | 83 | +1,500 | −1,234 | a model can grade as a part of your formula, with your own prompt |
| 13 | feat(l4): an outer run varies the settings its manifest row lists | 42 | +364 | −286 | a self-optimization run can vary settings, not only prompts |
| 14 | feat(spend): a count not taken or a price not known shows as unknown, never 0 | 57 | +957 | −731 | a cost or count nobody measured shows as unknown, never 0 |
| 15 | feat(api): a cycle is named by one address | 131 | +1,088 | −1,474 | for API and terminal users: one address names a run everywhere |
| 16 | feat(potter): what potter crowns by and what stops its race are formulas | 46 | +1,015 | −626 | what potter picks winners by, and when it stops a candidate early, are formulas you can edit |
| 17 | feat(potter): how many rounds of transcripts the optimizer reads is a setting | 22 | +231 | −160 | you set how many rounds of transcripts potter reads |
| 18 | feat(spend): the cost shown beside a cap is the count it stops on | 49 | +286 | −439 | the cost beside a limit is the number the limit really stops on |
| 19 | feat(reads): a file is folded once for every reader, and a page updates when it is written | 116 | +1,674 | −1,245 | a page shows a change as it is written, and `promptpotter read` answers whatever the page can |
| 20 | feat(campaign): a campaign holds roots, and a comparison is a start with several | 115 | +3,950 | −2,334 | one campaign can hold several starting points, joined, moved, renamed or removed at any time, and a comparison is one start with several |
| 21 | feat(webapp): a chat host draws a run's live views | 30 | +683 | −113 | a chat app that can draw pages shows a run live |
| 22 | refactor(store): what a process keeps of its files is capped by size | 41 | +812 | −619 | an account with many old campaigns opens as fast as a new one, a long-running server stays small, and requests right after its start no longer fail |
| 23 | feat(traces): a run reaches Langfuse and MLflow | 25 | +1,088 | −37 | your runs can appear in Langfuse and MLflow |
| 24 | feat(research): eight harder datasets for the 8B solver | 35 | +2,096 | −23 | in the repository only: eight harder datasets to try |
| 25 | feat(l4): an inner run is graded as its own dataset is, and reads nothing of its siblings | 43 | +485 | −319 | a self-optimization run grades each inner run as that run's own dataset does |
| 26 | feat(scoring): a dataset may state that its answers are a fixed set of labels | 63 | +581 | −246 | a dataset with fixed answers asks for one of them, and reads only a clear choice |
| 27 | feat(scoring): two reply forms ask for the answer in a sentence, with no example | 2 | +4 | −4 | models are not shown an example answer they could copy |
| 28 | feat(potter): candidates race in step, and one the race stopped cannot win | 53 | +622 | −507 | candidates are compared on the same samples, and one stopped early cannot win |
| 29 | feat(optimizers): potter and GEPA see the reply form the solver is sent | 39 | +506 | −533 | potter's critique arrives whole, and no idea is refused only for its wording |
| 30 | feat(potter): each failing row is shown whole, as many as fit | 4 | +50 | −47 | potter reads each failing sample whole, not cut near 100 characters |
| 31 | feat(potter): memory keeps the candidates a fork left behind | 11 | +77 | −22 | after a fork, potter remembers what it already paid for on the branch it left |
| 32 | feat(commands): a draft is shown whole, and refused at once where it cannot run | 58 | +544 | −288 | a draft shows each old and new value, and one that cannot run is refused at once |
| 33 | feat(backend): a start waits out an outage, and only a candidate's own error breaks it | 31 | +512 | −126 | an outage no longer counts against a candidate, one empty reply no longer stops a start, and a wrong key is named |
| 34 | test(offline): a recorded answer is found by what its request says | 18 | +900 | −334 | inside only |
| 35 | feat(launch): a task text given at launch frames that campaign only | 32 | +315 | −313 | a task text typed at a start frames that campaign only, not the dataset |
| 36 | refactor(store): a dataset is read by its roots, not through the whole store | 53 | +302 | −343 | inside only |
| 37 | feat(spend): a call reserves its own size, and waits for the calls already out | 69 | +1,233 | −938 | calls side by side wait for each other under a cap, so a run spends its budget instead of stopping early |
| 38 | feat(preview): a self-optimization start says what its inner runs come to, beside its cap | 15 | +196 | −92 | the preview of a self-optimization start says what its inner runs come to, not only its cap |
| 39 | feat(l4): self-optimization comes in three sizes, picked by the question | 203 | +7,048 | −463 | self-optimization comes in three sizes: does it work, is it promising, is it really better; its tasks are 39 small ones |
| 40 | feat(terminal): a run's lines print what was served, in the page's own words | 89 | +1,257 | −1,153 | the terminal prints the same words and numbers as the page, and what you type is kept or refused by name |
| 41 | fix(webapp): a field, a scope and a pin show what the page really holds | 198 | +2,287 | −2,028 | fields, pins, lenses and forks show what is really stored, on a phone too, and one broken campaign hides no other |
| 42 | fix(account): a coupon keeps its new amount, and a sign-in opens the link it came from | 40 | +270 | −317 | a shared link still opens after you sign in, and a raised coupon keeps its new amount |
| 43 | fix(runs): a stop, a skip and a limit reach what they name, a run's own fork too | 62 | +1,059 | −600 | stop, pause, skip and limits work on a run that has forked, and a start its limit refuses is not offered |
| 44 | fix(evidence): two sides count as apart only where the corrected p says so | 15 | +121 | −85 | two sides are called different only where the corrected p-value says so |
| 45 | fix(dspy): a compile runs as the page prints it, and says why one ended early | 7 | +67 | −18 | a DSPy compile runs as its page shows it, and says why it ended early |
| 46 | docs: every printed example runs as the page shows it | 36 | +95 | −101 | the examples in the docs run as printed |
| 47 | test(gate): a check that left part of what it owns says `part` | 35 | +1,151 | −748 | inside only |
| 48 | docs(manual): what controls the cost, and where the prompts live | 2 | +17 | −1 | two manual pages say what controls the cost and where the prompts live |

| Kind | All commits added up | From v0.9.2 to the end |
|---|---:|---:|
| package | +25,220 −22,822 | +22,547 −20,149 |
| web app | +3,732 −3,054 | +3,484 −2,806 |
| tests | +2,190 −11,780 | +2,004 −11,594 |
| scripts | +2,706 −1,267 | +2,569 −1,130 |
| docs | +1,562 −1,435 | +1,425 −1,298 |
| datasets | +9,265 −732 | +9,156 −623 |
| **without generated files** | **+44,675 −41,090** | **+41,185 −37,600** |
| generated | known once laid | +7,083 −15,997 |
| **with generated files** | known once laid | **+48,268 −53,597** |

Size of a commit (added plus deleted, without generated files): **mean 1,787, median 936**; main's own over the past two months are 1,070 and 384.
Without the two that are one thing only (number 1, a deletion, and number 39, data files) the mean is 1,378.

The biggest four:

- number 1, 14,868 lines: one deletion, the code that translated old run data
- number 39, 7,511 lines: 39 small sets of made-up rows for the cheap self-optimization runs, all one script's output
- number 9, 7,140 lines: the grading map; half of it would leave a grade two owners
- number 20, 6,284 lines: one feature, from the store to the page

Also above 3,000 lines: number 41 (4,315): some sixty small corrections of the page and of the lists, tables and counts it shows; no half of them is a subject of its own.

How files are sorted: *docs* are all Markdown pages, `docs/`, `paper/`, `examples/` and the skills; *datasets* are the shipped and the research datasets; *scripts* are `scripts/`, the deploy scripts, the CI file and the settings files; *generated* is what a script writes (API specs, types, keys, lock files).
"All commits added up" counts a line again each time a later commit rewrites it; "from v0.9.2 to the end" counts what is different at the end.
