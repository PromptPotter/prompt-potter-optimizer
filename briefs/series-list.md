# The clean series, v0.9.2 to 77e996455: 49 commits

**The last tree is 77e996455's, byte for byte**, generated files included; the last commit after it holds the two manual pages alone.
Files and lines leave out generated files; the totals at the end give both. "Inside only" means nobody using v0.9.2 notices.

| # | Subject | Files | Added | Deleted | What a user of v0.9.2 notices |
|---:|---|---:|---:|---:|---|
| 1 | refactor(landing): no release migrates run data any more | 107 | +268 | −14,774 | an update never rewrites your old runs: every stored file loads, or the update stops and names it |
| 2 | feat(landing): one command drops run data, and says first what goes | 42 | +728 | −588 | `land-data --reset` replaces `reset` and says first what goes; on a server, an update copies the data folder before changing it |
| 3 | refactor(l4): a candidate is judged once, by the optimizer that will run it | 45 | +348 | −250 | in self-optimization, a candidate you wrote that cannot run is named as yours |
| 4 | refactor(scoring): a formula calls one table of functions | 27 | +557 | −392 | a formula can also average, take lists and read a JSON answer's fields; matcher plugins register under a new name |
| 5 | feat(bench): a dataset split can hold rows back for validation | 13 | +49 | −29 | a dataset can set validation rows aside, which nothing reads yet; with a demo pool, its held-out and demo rows change once |
| 6 | feat(datasets): an upload keeps a fifth of its rows for the final check | 10 | +85 | −21 | an uploaded file of 100 or more different rows keeps a fifth of them for the final check; the start form shows the number and lets you change it |
| 7 | feat(landing): a stored file goes stale only when what its reader reads of it moves | 77 | +624 | −482 | a sampling setting outside the range your own model catalogue states is refused before the call, by name |
| 8 | refactor(scoring): every name a formula reads is a row of one table | 44 | +466 | −864 | inside only, but for plugins and API users: `cell_terms` is now `cell_bindings` |
| 9 | refactor(store): a run waiting on another is woken by its write or its end | 44 | +496 | −342 | a run waiting on another starts the moment that one ends, and a slow provider no longer lowers how many runs are admitted |
| 10 | feat(scoring): a campaign's grading is one map of named parts | 233 | +3,886 | −3,275 | grading is one `evaluator:` map the page's sliders can write; a dataset saying `scoring:` is edited once; wrong answers no longer earn part credit |
| 11 | refactor(api): every read answers in one envelope, and a refusal's code names its kind | 24 | +165 | −233 | for API users: every answer has one outer shape, and a refusal carries a code; over MCP a host lists tools only, no resources; an export names the optimizer that ran; a run that adopted nothing counts as its origin |
| 12 | feat(optimizers): what an optimizer picks winners by is a named part of the evaluator | 77 | +1,315 | −851 | you name what CAPO, GEPA and LEVI pick their winners by; `length_penalty`, `bar`, `thresholds` and `descriptors` must be rewritten |
| 13 | feat(scoring): an LLM judge is a model call inside an evaluator part | 84 | +1,600 | −1,238 | a model can grade as a part of your formula, with your own prompt; `judges:` blocks and judge plugins must be rewritten |
| 14 | feat(l4): an outer run varies the settings its manifest row lists | 42 | +365 | −286 | a self-optimization run can vary settings, not only prompts |
| 15 | feat(spend): a count not taken or a price not known shows as unknown, never 0 | 56 | +950 | −727 | a cost or count nobody measured shows as unknown, never 0 |
| 16 | feat(api): a cycle is named by one address | 131 | +1,102 | −1,472 | for API users: every run's route is `/cycles/<campaign>::<cycle>/…` and the old routes are gone; `evidence` and `verify` take that address |
| 17 | feat(potter): what potter crowns by and what stops its race are formulas | 47 | +1,017 | −628 | what potter picks winners by, and when it stops a candidate early, are formulas you can edit |
| 18 | feat(potter): how many rounds of transcripts the optimizer reads is a setting | 22 | +231 | −160 | potter no longer throws out a candidate for a wrong quotation, and you set how many rounds of transcripts it reads |
| 19 | feat(spend): the cost shown beside a cap is the count it stops on | 49 | +291 | −440 | a campaign keeps the defaults it started with, and potter's optimizer reads the spend its limit really stops on |
| 20 | feat(reads): a file is folded once for every reader, and a page updates when it is written | 107 | +1,656 | −1,219 | `promptpotter read` answers whatever a page can, and a page shows a change at once, not up to two seconds later |
| 21 | feat(campaign): a campaign holds roots, and a comparison is a start with several | 116 | +4,041 | −2,348 | a comparison is one start with several roots, which you can join, move, rename or remove later; `head-to-head` is now `new --root` |
| 22 | feat(webapp): a chat host draws a run's live views | 30 | +682 | −112 | a chat app that can draw pages shows a run live |
| 23 | refactor(store): what a process keeps of its files is capped by size | 41 | +825 | −619 | a start no longer re-reads every old campaign, a long-running server stays small, and requests right after its start no longer fail |
| 24 | feat(traces): a run reaches Langfuse and MLflow | 25 | +1,075 | −38 | your runs can appear in Langfuse and MLflow once you name the viewer; nothing is sent before |
| 25 | feat(research): eight harder datasets for the 8B solver | 35 | +2,095 | −23 | in the repository only: eight harder datasets to try |
| 26 | feat(l4): an inner run is graded as its own dataset is, and reads nothing of its siblings | 43 | +488 | −321 | a self-optimization run grades each inner run as that run's own dataset does |
| 27 | feat(scoring): a dataset may state that its answers are a fixed set of labels | 63 | +574 | −242 | a dataset with fixed answers asks for one of them, and reads only a clear choice |
| 28 | feat(scoring): two reply forms ask for the answer in a sentence, with no example | 2 | +4 | −4 | prompts for fixed labels and for `####` numbers no longer show an example answer a model could copy |
| 29 | feat(potter): candidates race in step, and one the race stopped cannot win | 51 | +608 | −494 | candidates are compared on the same samples, and one stopped early cannot win |
| 30 | feat(optimizers): potter and GEPA see the reply form the solver is sent | 39 | +521 | −547 | potter and GEPA see the answer format your model is asked for, and no candidate is refused for its wording |
| 31 | feat(potter): a failing row shows up to 1,200 characters, as many rows as fit | 4 | +50 | −47 | potter reads up to 1,200 characters of a failing sample's question, where it read 100 |
| 32 | feat(potter): memory keeps the candidates a fork left behind | 11 | +77 | −23 | after a fork, potter remembers what it already paid for on the branch it left |
| 33 | feat(commands): a draft is shown whole, and refused at once where it cannot run | 59 | +545 | −289 | a draft shows each changed setting's old and new value, and one that cannot run is refused at once |
| 34 | feat(backend): an inner start waits out an outage, and only a candidate's own error breaks it | 31 | +513 | −126 | an outage no longer counts against a candidate, one empty reply no longer stops a start, and a wrong key is named |
| 35 | test(offline): a recorded answer is found by what its request says | 18 | +903 | −332 | inside only |
| 36 | feat(launch): a task text given at launch frames that campaign only | 32 | +315 | −313 | a task text typed at a start frames that campaign only, not the dataset |
| 37 | refactor(store): a dataset is read by its roots, not through the whole store | 57 | +317 | −368 | inside only |
| 38 | feat(spend): a call reserves its own size, and waits for the calls already out | 60 | +1,197 | −754 | a call reserves what its own prompt can cost, so a small cap runs more samples at once; self-optimization no longer stops with budget left |
| 39 | feat(preview): a self-optimization start says what its inner runs come to, beside its cap | 15 | +196 | −92 | the preview of a self-optimization start says what its inner runs come to, not only its cap |
| 40 | feat(l4): self-optimization comes in three sizes, picked by the question | 203 | +7,048 | −463 | from a source checkout, self-optimization starts as `debug`, `screen` or `confirm`, on small tasks of its own; the nine earlier members are gone |
| 41 | feat(terminal): a run's lines print what was served, in the page's own words | 78 | +1,202 | −1,046 | the terminal prints the page's words and numbers, and a run's lead line gives the lift measured against the original, not its steps added up |
| 42 | fix(webapp): a field, a scope and a pin show what the page really holds | 198 | +2,298 | −2,025 | forms send exactly what they show and name a field they refuse; one unreadable campaign hides no other; a scoring lens matches its fork |
| 43 | fix(account): a coupon keeps its new amount, and a sign-in opens the link it came from | 40 | +270 | −318 | a shared link still opens after you sign in; an older campaign you resume and then delete no longer counts as a new one |
| 44 | fix(runs): a stop, a skip and a limit reach what they name, a run's own fork too | 61 | +1,077 | −603 | a judge that stops answering stops the run, stopping a comparison stops all its runs, and limits follow a run onto its fork |
| 45 | fix(evidence): two sides count as apart only where the corrected p says so | 15 | +121 | −84 | two sides are called different only where the corrected p-value says so |
| 46 | fix(dspy): a compile runs as the page prints it, and says why one ended early | 7 | +67 | −18 | the DSPy optimizer works again: every compile failed in v0.9.2; one that ends early now says why |
| 47 | docs: every printed example runs as the page shows it | 36 | +100 | −118 | the examples in the docs run as printed, and an installed package holds the patches the DB-LLM-Bench image is built with |
| 48 | test(gate): a check that left part of what it owns says `part` | 35 | +1,142 | −745 | inside only |
| 49 | docs(manual): what controls the cost, and where the prompts live | 2 | +17 | −1 | two manual pages say what controls the cost and where the prompts live |

| Kind | All commits added up | From v0.9.2 to the end |
|---|---:|---:|
| package | +25,089 −22,530 | +22,738 −20,179 |
| web app | +3,753 −3,061 | +3,498 −2,806 |
| tests | +2,186 −11,760 | +2,020 −11,594 |
| scripts | +2,680 −1,239 | +2,572 −1,131 |
| docs | +1,593 −1,461 | +1,430 −1,298 |
| datasets | +9,266 −733 | +9,156 −623 |
| **without generated files** | **+44,567 −40,784** | **+41,414 −37,631** |
| generated | known once laid | +7,249 −16,145 |
| **with generated files** | known once laid | **+48,663 −53,776** |

Size of a commit (added plus deleted, without generated files): **mean 1,742, median 949**; main's own over the past two months are 1,070 and 384.
Without the two that are one thing only (number 1, a deletion, and number 40, data files) the mean is 1,336.

The biggest four:

- number 1, 15,042 lines: one deletion, the code that translated old run data
- number 40, 7,511 lines: 39 small sets of made-up rows for the cheap self-optimization runs, all one script's output
- number 10, 7,161 lines: the grading map; half of it would leave a grade two owners
- number 21, 6,389 lines: one feature, from the store to the page

Also above 3,000 lines: number 42 (4,323): some sixty small corrections of the page and of the lists, tables and counts it shows; no half of them is a subject of its own.

How files are sorted: *docs* are all Markdown pages, `docs/`, `paper/`, `examples/` and the skills; *datasets* are the shipped and the research datasets; *scripts* are `scripts/`, the deploy scripts, the CI file and the settings files; *generated* is what a script writes (API specs, types, keys, lock files).
"All commits added up" counts a line again each time a later commit rewrites it; "from v0.9.2 to the end" counts what is different at the end.
