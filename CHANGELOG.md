# Changelog

All notable changes to this project will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Upgrading

From v0.9.2, with `promptpotter land-data --reset` or `update.sh <tag> --reset`. `land-data --dry-run --reset` prints, writing nothing, all that follows for your data. From v0.9.1, upgrade to v0.9.2 first, which carries your bills over; a later release refuses them, changing nothing.

- **Dropped**: every campaign, cycle, draft and command log, and the log of jobs with the queue and today's launch counts, so each account's daily quota starts again.
- **Dropped, and paid for**: the banked answers and cached model replies v0.9.2 wrote, which this release cannot read. Each is bought again when next needed. The dry run's first lines count them, with the dollars they state, and no server start or other verb drops one: it refuses and names `land-data`.
- **Kept**, byte for byte: users, accepted terms, API keys, tokens, grants, coupons, bills, uploads and your own datasets.
- **Moved, never deleted**: a file this release has no use for, such as an account's `groups/` and `judge_reuse/`, goes into that account's own `.unnamed/`, and one of no account into `<data root>.unnamed/` beside the data root. One inside a campaign's folder goes with its run. Without `--reset` it refuses the upgrade.
- **A dataset of yours that still says `scoring:` is kept and starts nothing until you edit its `dataset.yaml`**, after the upgrade, never while v0.9.2 still serves it. The dataset list names it. Under `campaign:`, replace the whole `scoring:` block:
  - a formula, `scoring: X` or `per_sample: X`, becomes `evaluator: {fitness: "X"}`;
  - a matcher, `matcher: em_match`, becomes `evaluator: {fitness: "em_match(predicted, ground_truth)"}`, and the same for any other but `fields_match`, which becomes `evaluator: {fitness: "average(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))", fields: "(same(field(predicted, k), field(ground_truth, k)) for k in keys(ground_truth))"}`. Its second part, `fields`, names the fields each missed row got wrong and gives a candidate's share per field; `fitness` alone gives the score and neither;
  - weight dials, or a `per_cell`, become a second part, `objective`, with one factor a dial inside one `clamp(...)`: `tokens: 0.08` is `objective: "clamp(fitness * (0.92 + 0.08 * 500 / max(500, tokens)))"`, where 500 stands for the tokens a usual answer takes, and `errored: 0.1` is the factor `(1 - 0.1 * errored)`.
- **A bill book that does not load refuses the upgrade, naming `projects/<account>/money_book.jsonl`**, and `--reset` never clears it. Two kinds of line need your hand, with the server stopped and a copy of the file kept: delete each line with `"on":"group"` (a hold of an old head-to-head) and the line that releases the same `hold_id`, neither of which states a charge; and in each `refund` line whose `refunded` lacks it, add `"unpriced_parts"`, the number of bills on your server's own keys, for the campaign its `unit` names and dated before it, that came back without a price (`0` where all had one).
- **An `export.json` that v0.9.2 wrote is refused by this release's reader**, naming both versions. Its prompts still stand in the file under `prompts`, by field name.
- **`update.sh` copies the data root to `<data root>.before-update-<release>` before a landing that changes it**, so it needs that much room, and refuses with nothing stopped where there is none. The copy stands until the next healthy one. The way back is that copy in the root's place, then the release it names, both together: the script prints the command when an upgrade ends badly. What was written since is lost to it.

### Added

- **Your runs in Langfuse or MLflow.** Name `langfuse`, `mlflow` or both in `TRACE_VIEWERS`, give each its address and keys (`LANGFUSE_HOST`, `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`; `MLFLOW_TRACKING_URI`), and install `promptpotter[observability]`: every round arrives as a trace with its candidates, calls, tokens, costs and scores. Off until named, whatever keys are set, out only, the host account's runs alone, and a viewer that is down never fails a run. `promptpotter send-traces` sends finished runs.
- **An L4 run can vary an optimizer's settings, not only its prompts**: a manifest row lists the settings an outer run may write, and where it lists the values too, an outer run is offered those and any other is refused. Which candidate potter crowns is one of them, with three rules to choose from.
- **A self-optimization panel may hold out up to 400 rows per seat** (`inner_campaign.dataset_split.bench`), so each inner run's final check reads its lift more finely. Every other pass still scores at most 150 rows.
- **Claude can draw a run's live views in the chat**, where the app shows a server's pages: ask for a run, or for its leader, candidates, spend, heatmap, samples or optimizer. Each call draws a new box, which refreshes while you look at it and only reads.
- **Start a campaign from a dataset, an earlier campaign or one of its candidates**, with several roots at once, from the browser too.
- **Join, move, remove or rename a campaign's roots at any time** (`edit-campaign`, which replaces `rename-campaign`), and read a verdict or the one command that would give it.
- **A scoring formula can hold a list of constants, pass text to any function, and run one generator** of at most 256 items inside `average`, `min` or `max`. New functions `field`, `keys` and `same` read a JSON reply's and gold's fields, and `average` averages numbers; a field the reply lacks, read as a number, leaves the sample unscorable, never a 0. `fields_match` is gone: what replaces it is under Upgrading, above.
- **A dataset split can hold rows back for validation**: `dataset_split.validation` sets aside that many distinct samples beside the bench set and the demo pool, and no optimizer draws from them. Default 0, where nothing changes; a campaign that states only some of the split's keys takes the rest from the defaults.
- **Validation rows come from the search side only**, so the bench set and demo pool of the same dataset and seed stay as they were. Nothing reads them yet: a campaign that sets the key gives up those search rows, and its partition record names them.
- **A model's entry in your model catalogue can state the range a sampling setting takes** (`temperature`, `top_p`). Where it does, a value outside it is refused before any call, naming the model and the range: your own settings when you launch, an optimizer's mid-run change by stopping the run (fork before that round to go on), a candidate's at the arms gate. If a range you state is broken by a shipped optimizer's defaults, the server refuses to start and says which; a campaign launched before you stated it refuses its reads until the entry or the campaign's settings change. No shipped model states a range, so nothing changes until you add one.
- **A dataset states that its answers are a fixed set of labels**: `fixed_answers: true` in its `dataset.yaml`, beside `source:`. When you upload rows whose answers repeat, the check-in proposes it and you confirm or clear it. Before, it was guessed from how often answers repeat, so a large set of numbers could read as labels and a small labelled one not; a dataset of yours with fixed labels needs the line now.
- **The check-in proposes how to grade your answers**: it offers the `fitness` formula that fits the rows, and each formula it offers is one that runs.
- **`promptpotter read ADDRESS` answers any read by the address the browser asks it at**, such as `read /machine-status` or `read '/hierarchy?depth=0'`: as its verb prints it where it has one, else as JSON.
- **`trail` and `archive-inventory` are reads at every door** (the API, a host's tools, an embedded run and the terminal), each answering the caller's own account; a trail shows someone you delegated to only what they did themselves. The box's notices on a trail and the inventory of an archive the install owns are for whoever runs the box; a trail by email is asked at its terminal or its admin bot alone.

### Changed

- **"It costs at most" counts the fresh checks a run can really send.** Before, it counted one for every round, where a cycle sends one every fifth round at most, so a long comparison read several times what it could bill.
- **A raised campaign ceiling reaches every running cycle in the proportion it started with.** Before, a raise went by what each had left, so the one about to stop got next to nothing. A run that moved onto its own fork keeps its proportion, and cycles that started under no ceiling share the first one set evenly. Lowering a ceiling and raising it back leaves every cycle where it was, below what is already spent too.
- **A skip names the candidate it skips** (`skip-searchpoint CANDIDATE_ID`), and the browser's button says which one. Before, a skip cut whichever candidate was being read when it arrived, so with several running side by side it could end another's. One whose candidate has finished is refused, saying so.
- **The lead line of a run states the lift measured against the origin**, on the rows both were read on, and says why where none was read. It printed the sum of each round's step as "vs origin", which could read as a gain where the measured lift was a loss. Its rates per dollar, candidate and time follow.
- **Signing in from a shared link opens that link**, where it opened the front page.
- **A held-out grade of the origin alone says so**, on the run's head and in the leader's figures, where it read as a pair with itself or as no selection.
- **Two pinned candidates of different campaigns are named with their campaigns** where both were "C1.1".
- **A larger bench keeps your demo pool.** A dataset's example rows are set aside first and its held-out rows after them, so a prompt that quotes examples can be graded on more held-out rows. Every dataset with a demo pool holds out other rows than before, once; the rows a search draws from stay the same.
- **A comparison that needs more held-out rows offers only a command that starts.** It keeps the examples your prompts quote out of the held-out rows, and "start again" runs on the budget your searches ran on. Where a start would be refused, the answer says why instead of printing it, and once the searches have started again it names the command that reads them instead of offering that start twice.
- **A start states its seed as it states its split**: `--set config.run_seed=N` on a dataset's name, and `run_seed` at every other door. The command a comparison offers names the seed its searches drew on.
- **What a comparison is expected to cost counts every pass its settings send**, repeated scorings of the original among them, so it reads higher where you set them. It starts with `≥` and names what only the run can price, such as a judge model's calls.
- **A call reserves what it can cost, not the longest prompt its backend takes.** A cell whose prompt PromptPotter writes whole is reserved at that prompt's size, and an optimizer call pinned to a host at that host's price, so a small cap runs more cells side by side, a first comparison asks for far less before it starts, and a start's "costs at most" reads lower. Cells that answer in JSON still reserve the backend's own limit, since a repair may quote the failed reply.
- **A host pinned under another spelling than its price list's is refused by name before anything is sent**: `route_order: [DeepInfra]` answers with `deepinfra`, for the optimizer's own calls too. Before, the answer was that no rate prices the model, or nothing at all.
- **A self-optimization run no longer stops with its budget unspent.** Where the calls of the inner runs side by side fill the cap between them, the next one waits for theirs to come back, as a single run's already did, and each inner run sends as many calls side by side as its caps leave room for, where it counted its own calls twice before. The run stops once what it has billed leaves no room, naming the cap.
- **The preview of a self-optimization start says what its inner runs come to, not only its cap**: how many there are and their cost over all rounds, read from the archive where it holds such runs or their cells. Where nothing measured prices them, it gives the count of runs and cells and no price. It says so when the optimizer's own calls or a judge model's are left out.
- **Self-optimization comes in three sizes, picked by the question**: `promptpotter-self/debug` (does the machinery work, at most $0.25), `screen` (is an idea promising, at most $2.50) and `confirm` (is it really better, at most $5). They replace the thirteen members before them, `run`, `dev` and `families` among them, and a second run pays nothing for the inner runs of an optimizer you did not change.
- **A run stopped at its dollar or token cap names the cap that runs another example**, with the part of it set aside again for the held-out reading. Where that cannot be known, as when the stop fell while candidates were being written or your scoring calls a model, it says so. Its next step is the one start that works, `resume --max-usd` or `--max-tokens`: a cap raised by itself goes to the campaign's cycles still running.
- **The origin panel is set once, by the original's own round**, and every later round reads the same examples. Before, a run over several benchmarks could add examples to it after a winner was picked, so an earlier winner's reading fell short of it. A benchmark the original was not scored on in that round is on no panel.
- **An arm you submit that cannot run is refused on the spot**, at every door: the answer names the arm, what broke, what is allowed there and, where a setting sat one level too deep, how to write it. None of that submission is taken, the round keeps holding, and you correct the arm and send again, in a host's form too. Before, it was accepted and the arm was never measured.
- **A candidate that cannot run is named as its round is proposed**, with what broke and what is allowed there, instead of when its turn comes; the round's MEASURE line counts only those it will run.
- **A self-optimization candidate whose prompt edit its inner runs would refuse is refused as it is proposed**, an unknown slot or a reply layout out of order among them, and sent back to its author. Before, it cost a cell on every seat.
- **A candidate pairing two optimizer settings that cannot run together is refused as that candidate.** Before, it stopped the whole self-optimization run as if you had written it. Yours is refused with the code `optimizer_overlay`; `coupling_refused` is gone.
- **A held-out reading not taken yet says who takes it**: a pass is running, it comes at the end of the run, or nobody has asked, with the command that does. Before, it read "pending" with no pass on its way. The command a campaign's answer prints for it now runs as typed.
- **Each draft a round holds for you shows its whole title and what it edits**, each setting it moves with its old and new value, and whether it could run, in the readout, the chat and a host's form; `submit-arms` with no arm lists them. A candidate's own heading shows both too.
- **A candidate's description names every setting it changes.** A reply from potter's generator that moves a setting its description does not name is sent back with that setting's name, and a setting proposed at the value already in use is dropped as no change. An arm you write yourself keeps your own title, whatever it names: its edits are shown beside it.
- **A candidate refused before it was measured no longer reads as an idea already tried**, so potter may propose it again in a form that runs.
- **An inner run of a self-optimization campaign waits for its backend to come back before it starts**, up to ten minutes, as a sample already in flight does. A campaign you start yourself still fails at once and says why.
- **A read asked again answers "unchanged" at every door's row**, so a page left open re-downloads only what moved.
- **A page re-asks only what a write moved**, and a launch's reading names the address of the cycle it started.
- **`compact-archive inventory` is `archive-inventory`**, and `trail --json` names each line's `campaign`, `dataset` and `by`, with `by` blank where the account acted itself.
- **A comparison's campaigns keep their own names when you relabel them**, and a deleted one's draw is never handed out again.
- **A comparison says why it is not controlled, and still gives its verdict**: another budget, defaults, optimizer model or an operator's steer is named beside the result instead of silencing it. Only campaigns graded on different terms get no verdict.
- **A read verb's `--help` says what the API and a host's tool say of that read.**
- **A campaign's grading is one map of named parts, `evaluator:`.** Each part is a formula over the run's record, and a model call is a function inside it. `graded_parts` names the part behind `fitness`, `composite` and `hit`, and the webapp heads a campaign's figures with that part's name. A part's id is what its formula says. A dataset of yours that still says `scoring:` starts nothing until you edit it (Upgrading, above).
- **The webapp's matcher picker and weight dials are gone**: you edit the evaluator's text, and a weight is a factor in the composite's formula. A lens names a part as `evaluator:<name>=<expression>`.
- **Where a dataset's answers are a fixed set of labels, `label_match` and `em_match` read the one label a reply commits**: the label alone, or first and closed by `)`, `.` or `:` (`d) Cedar` commits `d`). Such a reply is in form, bold or not; one committing no label is out of form. A later change of evaluator grades banked answers again and buys none, except a self-optimization run's inner cells.
- **`label_match` and `gsm8k_match` ask for the answer's form without an example answer**: models copied the example (`TRUE`, `42`) as their answer. A campaign graded by `gsm8k_match`, or by `label_match` where the answers are no fixed set, sends the new sentence, so its cells are measured again.
- **A part's unit follows the values it can take**: a 0/1 fitness, or a composite equal to one, reads as a rate.
- **The round's latency, cost and token means are `mean_latency`, `mean_cost` and `mean_tokens`**, and they count an errored cell that was billed.
- **Per-node recall and cache hits are parts keyed by node**, `node_recall[<node>]` and `cache_hit_rate[<node>]`.
- **Two campaigns graded by different judge models never share a ruler.**
- **Self-optimization cells banked before this release are measured again**, because every part's id changed.
- **A self-optimization dataset lists its inner runs with no `kind:` line.** A self-optimization campaign started before this version does not resume: start a fresh one. A resume whose panel no longer holds a task it drew is refused before anything is sent.
- **Every built-in optimizer's behaviour key changes once with this release**; no stored self-optimization result is voided by that. From here, renaming a function, constant, table, local or module, or rewording a docstring, leaves the key as it was, and so does editing a method of an engine class that no unreached branch names; an edit to code an unreached branch reads now moves it.
- **A candidate you write at a self-optimization run's arms gate stops the run if an inner optimizer later refuses it** (its settings changed since you wrote it), and says so, as any problem in your own settings does. It was recorded as a failed candidate before.
- **`f(**x)` in a scoring formula is refused.**
- **A `fitness` whose formula can leave 0 to 1 is refused**, such as a grader's 1 to 5 read as it stands: write `clamp(...)` around it, or rescale it.
- **Comparing optimizers or origins is one start with several roots** (`new <dataset> --root a --root b:config_overrides.optimizer=capo --into NAME`), the same from the browser, the API, an MCP host and Python; the separate `head-to-head` and `price-head-to-head` commands are gone, and `new ... --preview` prices the roots.
- **A page shows a change as it is written**, and an idle page asks for nothing.
- **Leader says what a point changed from its origin under any metric**, one that cannot score a side included; the pair then reads "unscoreable". Before, the change itself read "not read".
- **An upgrade refuses, by name, while a run of the version before still writes the data**: let the run end or pause it, then upgrade.
- **A campaign keeps the defaults it was declared over**: an edit to `defaults.yaml` moves the campaigns started after it, and a resume runs the settings its campaign started with.
- **The run-wide temperature setting no longer refuses values above 2 for every model**; a range your catalogue states bounds it.
- **A dataset's `origin.yaml` must give every starting prompt as text**, on every node it names, including a node the pipeline does not run.
- **A `dataset.yaml` holds only `pipeline`, `campaign`, `source`, `panel`, `card` and `fixed_answers`**, the first five each a mapping or left out, and a `card` gives both a title and a summary. Leave a section out instead of writing `card: {}` or `pipeline: []`.
- **No release migrates data any more.** A release starts on what an earlier one wrote where every file of it loads; where run data does not, it refuses to start and names `promptpotter land-data --reset`, which takes the place of `promptpotter reset`. What goes and what stays from v0.9.2 is under Upgrading, above.
- **A campaign that narrows a node its pipeline does not have is refused at launch**, naming the node; the narrowing was ignored before.
- **A self-optimization candidate that would draw more rows than its inner dataset's search side holds is refused** before any cell is bought.
- **A self-optimization run reads what each inner optimizer did**: every round, each edit and refusal, each rebase, and a closing count, where it read the inner critic's remarks about the task before.
- **A connector declares every key its cells bind in one table**: reported keys, pipeline fields and judge names share it, so a draft that names a judge the same as one of the connector's keys is refused (422), naming the clash.
- **An LLM judge is a model call inside an evaluator part**, so the `judges:` block is gone. Adding or changing a grader reads the stored answers again and buys only the grader's own calls.
- **`evidence --subject` and `verify` take a run's address**, as every other read and command does: `<campaign>` for its origin, `<campaign>::<cycle>`, or `<campaign>::<cycle>/r<round>/<candidate>`. `campaign:`, `cycle:`, `candidate:` and `;in=` are refused, and run data whose command log spells them is refused until `land-data --reset`.
- **The host door lists no resources; every value is read by its tool.** `promptpotter mcp` and the API's MCP door no longer serve campaigns and cycles as `promptpotter://hierarchy/` resources; a host reads a subtree with its tool.
- **An optimizer's selector elects on a part of your evaluator, by name**: `elects_on` is a knob of CAPO's `population`, GEPA's `pareto` and LEVI's `map_elites`, shipped as `fitness`, `objective` and `objective`.
- **CAPO's race and GEPA's gate read texts of your evaluator** (`beaten_on`, `stages`), so CAPO's `length_penalty` and GEPA's `bar` and `thresholds` are gone.
- **Potter's crown is a text of your evaluator.** `crown: paired_point` is now `lift(fitness, over=adopted) > 0 and wins(fitness, over=adopted) > losses(fitness, over=adopted)`, `sign_test` is `sign_test(fitness, over=rivals)` and `e_process` is `e_process(fitness, over=rivals)`; you can write your own.
- **Potter names the part it elects on**: `elects_on`, shipped as `fitness`. A potter campaign that grades fitness or its composite under another part's name states its texts over that part, and one that does not is refused with the lines to change.
- **`pool_parent` needs a crown that reads `e_process`** and is refused beside any other.
- **The race's two stops are texts of your evaluator**: `cuts_on`, shipped as `p_best(objective, over=entrants)`, and `bound_on`, shipped as `e_process(fitness, over=racing)`. `stops_on` still picks between them.
- **An all-right prompt whose composite charges for length is no longer marked as having no θ**; its note follows what the composite can tell apart.
- **A round files the admission it crowned at** (`crowned_at`) where it filed the statistic's name (`crowned_on`).
- **A proposed prompt edit is no longer dropped because the reason it quoted could not be found**: the run measures it, and the round reports where the quote was found.
- **LEVI's descriptors are texts of your evaluator**, shipped as `average(target_prompt_chars)` and `objective`.
- **The webapp marks the column whose part the round elected on**, and none where no column holds it.
- **A grade's unit and band follow the values its formula can take**: a 0/1 grade reads as a rate with a hit rate's band even when the formula turns it around (`1 - label_match(...)`), and a rank grade (`rr`, `list_rr`) reads as a score.
- **The head-to-head's token column shows `?`** where a model never reported reasoning or cache tokens, instead of 0.
- **A dollar spend cap now stops a run with a clear reason** when some of what it has counted has no known dollar figure, instead of counting that part as free.
- **When a dataset is graded field by field, Potter sees which fields a wrong answer missed**, where its evaluator holds the `fields` part (Upgrading, above).
- **Potter's `earlier_runs` is now `transcript_rounds`, a count of rounds** (`0` as shipped, `unbounded` for all), and `transcript_chars: unbounded` shows a failing row whole.
- **A dataset with a fixed set of labels asks for a label**; its prompts no longer show the example of a text span.
- **In a self-optimization run, each seat is now graded as its own dataset is.** A panel that names an `evaluator` or `graded_parts` for its seats is refused, naming the line.
- **Potter races its candidates in step**: every one answers the same samples before any is cut, the prompt they must beat races beside them, and one is still dropped below a 5% chance of being the best. Replayed on 57 recorded draws at the shipped size, the best candidate was wrongly cut half as often (2.3% against 4.6%) for about the same number of samples, and a 2% threshold bought no lift for about 8 points more samples. The earlier order stays available as `pobb`'s `shape: per_round`, `dispatch: rolling`, and `epsilon`.
- **Earlier CAPO, GEPA and Potter results in a self-optimization panel are measured again**, because the race's code changed.
- **Runs scoring many samples at once spend less time on bookkeeping between answers.**
- **A self-optimization run no longer pauses longer at each inner run as finished ones pile up.** An inner run no longer compares its origin with every other inner run's, so `evidence` over two inner runs shows their origins as `unread`.
- **Potter now sees which kinds of answer a prompt gets right, not only its mistakes**: where a dataset has a fixed set of labels, it reads one line per label for the current prompt, and which labels each tried candidate won and lost.
- **Potter remembers how a candidate lost**: on how many samples it was read and how many of its replies were out of form.
- **Potter no longer refuses a candidate for sharing its words with one that lost.** The rule fired on 3 of 1,224 candidates; potter still reads what lost before it writes the next ones, and a candidate that changes nothing or copies another of its round is still refused.
- **Potter reads each failing sample whole**, as many as fit, instead of up to 20 cut near 100 characters.
- **The terminal names a score by the part of your evaluator it shows**, with its unit and on how many samples it was read, in the scoreboard, the comparison and the readout alike.
- **A candidate CAPO's or GEPA's gate cut prints what the gate read**: each sample's composite and the numbers its formula uses, above its parent's. A stop's reason prints whole.
- **A comparison that is not controlled shows its lift without a corrected p-value**, and no longer weakens the controlled ones beside it.
- **Somebody following a run you show is no longer told who forked, steered, paused or cancelled it.**
- **An edit in a draft can widen a list its dataset narrowed**, such as the reasoning efforts on offer.
- **A setting closed to the search says it cannot be reopened on a fork.** The page used to offer that.
- **An optimizer call asked to think that did not is marked in the run's log**, with the effort it was asked for, and one whose provider reports no thinking says so. Before, both read as an ordinary call.

### Changed if you call the API, write a plugin or script the terminal

- **API: a cycle is named by one `address`** in every route and command body; `campaign_id`, `cycle_id` and `?descend=` are gone. The active session's `hop` is `address` too.
- **API: a comparison's arms are its roots.** `POST /commands/head-to-head` and `POST /head-to-head/price` are gone: the start-checkin body takes `roots` and `into` where it took `head_to_head`, and `POST /start-preview` prices them. A launched job's `arm` is its `label`.
- **API: the refusal codes follow.** `arm_taken` is `root_label_taken`, `arm_off_bench_set` is `root_off_bench_set`, `arm_unpriced` is `root_unpriced`, `arm_bench_unsplit` is `roots_hold_out_none` and `head_to_head_busy` is `campaign_busy`.
- **API: `scorer_id` is `evaluator_id`** in every answer about a grading: the bench, noise-floor and verify readings, and the evidence.
- **API: the dashboard's `composite_fitness_formula` is `composite_formula`**; its `composite_fitness_weights` and `composite_fitness_anchors` are gone, and `graded_parts` names the parts behind each score.
- **API: three answer fields are renamed**: a candidate's reading (dashboard, round and hierarchy) names `criterion_reads` for `fitness_terms`, a dataset's cells `unit` for `fitness_unit`, and the evidence's comparison `refused_roots` for `refused_arms`.
- **API: three answer fields are gone**: a campaign's or a draft's pipeline no longer carries `cell_terms`, nor the evidence's variance `cell_effect_sd` and `subject_effect_sd`, whose texts stay.
- **API: a comparison no longer answers `verdict`**, whose words stay (`verdict_line`), **nor a price `rounds_basis` and `serial_s`**. v0.9.2 served those two on `POST /head-to-head/price`, whose roots `POST /start-preview` prices now, where a null `usd` says a root is unmeasured.
- **API: the name a campaign's roots are filed under is `campaign_name`**: the comparison guard's field (`head_to_head_id` in v0.9.2) and the kind of a campaign list's tag (`arm`). `campaign_id` stays the address of one root's tree.
- **API: `machine-status` no longer answers `capacity`, `bound`, `unloadable` and `unswept`**: `ceiling` is what the machine admits, and `faults` lists what the last two did. A `refused` row's `what`, `job_id` and `reason` are its `value`, `sub` and `detail`.
- **API: a cycle's events no longer hold the kind `scoring_locked`; `evaluator_bound` is new**: the values an evaluator's formula read off its rows once, which every later read uses.
- **API: the refusal code `search_split_holds_no_round` is gone**: a start whose search rows cannot fill one round answers `search_split_below_round`.
- **API: a check-in draft answers what you uploaded and typed under `held`** (`slug`, `headers`, `origin_prompts` and the rest), where those stood at its top level.
- **API: a cycle's event stream resumes on `since` alone**; a frame names no `landing`, and the read takes none.
- **Python: `run_head_to_head` is `run_roots`.**
- **Terminal: `measurement-log` takes `--address`**; `--campaign-id`, `--cycle-id` and `--inside` are gone.
- **A plugin that adds a scoring matcher registers under `promptpotter.functions`** (was `promptpotter.matchers`), and its object is a `Function` whose `call` scores (was a `Matcher` with `score`).
- **The `promptpotter.judges` plugin group is gone**: a judge is a model call you write inside an evaluator part.
- **PromptPotter does not start while a plugin on a `promptpotter.*` group it does not read is installed**, `promptpotter.matchers` and `promptpotter.judges` among them: it names the package and where its entry goes now. Before, such a plugin was skipped in silence.
- **More names belong to the formula language or to the parts every campaign's evaluator ships with**, and a backend that reports a key by one of them is refused until the key is renamed: `answer`, `average`, `cache_hit`, `cache_hit_rate`, `clamp`, `degraded_rate`, `e_process`, `error_rate`, `field`, `in_ranking`, `keep`, `keys`, `lift`, `losses`, `mean_cost`, `mean_latency`, `mean_retrieval_shortfall`, `mean_tokens`, `median`, `model`, `node_rankings`, `node_recall`, `outscored_p`, `p_best`, `rank_within`, `recall_at`, `render`, `same`, `score_of`, `sign_test`, `tail`, `trace` and `wins`.
- **An outside optimizer's `Selector.elects_on(selected, graded)` returns the name of a part**, a method given the campaign's `graded_parts`, where it was a `"fitness"` or `"composite"` constant.

### Fixed

- **A run graded by a model stops when that model stops answering**, in its provider's own words: a refused key, no credit, a route that is gone. Before, it read as healthy and went on buying rounds nothing graded. Resuming asks for the missing grades alone.
- **Stopping a start of several roots stops every one of them**, by Ctrl+C or by its `cancel`. Before, a root that had not opened its cycle yet was passed over and ran on; it now ends cancelled, having spent nothing.
- **A pause pressed as a run forks its own line stops it on the fork**, and Max speed stays on there. Before, the pause was dropped and the run went on spending, and Max speed was lost at the fork.
- **A limit or Max speed set on a cycle whose run has moved on to a fork is refused, naming the fork.** Before, it was accepted on the cycle the run had left, and the run never read it.
- **A DSPy compile, or a host's run on its own dataset, that is refused leaves no dataset behind.** Before, one whose `scoring` could not grade a cell was refused only after its dataset was written.
- **A ceiling moved on a campaign with several cycles running moves what the host's allowance holds for each of them.** Before, only the cycle you set it on followed: another could stop early at its old hold, and a raise could be cut short by what the campaign itself held.
- **A limit changed mid-run (`set-limits`) still holds after the run forks its own line**, and so do `--rounds` and a step's round count. Before, the fork went back to what its launch named, counted from the fork on, so a run could walk more rounds than its cap and a stepped one might never pause; allowed overshoot was dropped.
- **The rounds a scoring lens says a fork keeps are the rounds the fork keeps.** The lens now asks what the fork's start asks: whether each recorded decision, a candidate stopped early included, still lands the same under the formula. Before, it compared the winners alone, and the fork it offered could stop at its start.
- **A cell you open reads the verdict its row shows.** A cell of a self-optimization's inner run opened as "Unscored" under a row that said Hit or Miss, since the page never said which run it was reading.
- **A fork started under another scoring formula shows its own scores.** Its cells were graded under the formula of the campaign it was cut from. They now read the fork's, and the page and the readout say from which round the line is graded under it, since a number before that round does not compare with one after.
- **A scoring lens names only a candidate that could have led its round.** A candidate its race had stopped early could be named the round's other winner on the few examples it ran, with a fork offered there and every later round dimmed.
- **The DSPy optimizer runs as the README prints it.** `PromptPotterOpt` failed on every compile, and on its import where `dspy` was imported first. A compile refused for one of its settings leaves no dataset behind. Name models with their provider (`openrouter/openai/gpt-oss-120b`), and where your metric scores past 1, state its scale: `scoring="clamp(dspy_score / 10)"`.
- **A task description given at launch (`--task-text`, `--task-file`) frames that campaign only.** It used to become the dataset's own, so every other campaign on the dataset refused its next resume with `config_drift`. A campaign keeps the framing it started with, and one started from another campaign starts on that one's.
- **A task description whose framing runs too long is refused by name** (`framing_over_budget`), with each field's length and the limit, at launch and as the server starts. Before, it read as an internal error.
- **An empty reply counts under a grading model too.** The shipped `simpleqa`, `sealqa` and `answer_grounding` graders now read it as the empty answer it is. Before, the example left the candidate's score, so a prompt that stayed silent on hard examples looked better than one that answered them wrongly.
- **`gsm8k_match` reads an amount with its currency sign**, `#### €12` and `#### -$5` alike. Before, such a line was read as no answer line, and the minus was lost.
- **An answer spelled `ERROR` is graded as that answer.** Before, it was filed as a failed call.
- **A resume grades under the yes/no reading its campaign drew its rows with**, even where the connector declares another since.
- **A race on partial scores stops a losing candidate at the scores' real spread.** Partial scores, as a ranking's or a self-optimization's are, were read as if each were a coin toss, so a candidate 0.20 behind ran on for about 24 examples; it now stops within about twelve. Right-or-wrong scores read as before.
- **An evaluator part over a round may combine several folds**, such as `1 - average(errored)` or `average(tokens) / average(latency)`. Before, only one `average` or `median` of one name was taken.
- **A score that comes out as no number on one example leaves that example unscored, with its reason**, instead of stopping the run. The composite's breakdown at a round's end shows again what it was read against.
- **A comparison calls two arms apart only where its corrected p does.** With several pairs compared at once, a pair could show green on its own p while the correction across the pairs left it open.
- **A host connected over stdio learns when a newer release or a security fix is out**: its first `me` starts the check, and a later one reads the answer. Before, it read "No answer from PyPI yet" for as long as it ran.
- **A coupon raised as the server went down keeps its new amount.** Before, the account could go on with the old one.
- **An older campaign resumed or forked, then deleted the same day, no longer counts as a new one** toward the day's limit.
- **Potter can propose a fork or a stop as its whole answer.** Before, the model had to write its steer too, and on some hosts such a call ran on in blank text to its token limit, billed whole. A strategy layer that only forks or stops keeps the plan that stands.
- **A sample nobody could measure no longer counts as a 0 against the candidate.** When a backend could not be reached as an inner run started, or a sample failed on an error nothing names, the candidate was graded 0 on it and the round went on. Now the run stops, names the error, and a resume measures that sample alone. If the same error comes back on a resume, fix what it names, or turn the panel gate off to go on without that sample. Samples an earlier version graded 0 this way are measured again when a run next needs them. A DSPy reply your program cannot parse still counts against the prompt.
- **A rejected key stops the run and says whose it is** (`key_rejected`), with every backend, the secret an n8n workflow asks for and the optimizer's own calls among them. Before, each sample answered 401 counted as a miss against the candidate. Replace the key and resume: the refused samples are measured then.
- **A Harbor task runs to its context limit.** It was stopped at about a quarter of it and scored a miss, because the request was measured in bytes against a limit in tokens. It now reads what the provider counted of the last call, plus what was added since.
- **A Harbor candidate whose setting its provider refuses is recorded as refused, naming the setting**, as with every other backend. Before, the task read "produced no reward" and the run stopped.
- **An n8n workflow that answers with a blank text scores a miss on a labelled row**, and one that answers with a number, a list or a yes/no is graded on it as text. Before, each stopped the run as no answer at all.
- **An errored cell files what it cost**: every node's tokens, dollars and seconds its reply reported. Before, a failed reply filed its last node's tokens or none, so a candidate's mean cost read lower than its bill.
- **A DSPy program that asks through `dspy.Parallel` reaches its model.** Before, every such call failed unsent, and the program was scored on empty answers.
- **A DSPy program that raises on its model's reply no longer ends the compile.** The example counts as a miss, as under DSPy's own `Evaluate`, and its row names the error. A metric that raises, or its judge's reply that does not parse, is never charged to the prompt. A compile that ends early now says why; it used to return your program unchanged without a word.
- **A budget that runs out while a round's last comparison is read no longer discards the round.** With every candidate already measured, the round now closes on what was read, and a raised budget resumes at the next round. Before, the resume went through the round again.
- **A candidate is no longer called broken because your backend stopped answering.** Three such failures in a row used to end the candidate as broken, tell the optimizer its edit was at fault, and let the round close without it. Now the run stops and names the error, and a resume measures the samples that are missing. With the panel gate off, the round goes on with the samples it has.
- **In a self-optimization run, a candidate whose prompt or reply layout the inner optimizer refuses is recorded as refused**, naming the settings it wrote. It used to leave a missing sample that every resume met again.
- **A candidate CAPO's Potter-race variant (`capo-pobb`) stopped early no longer leads a round**: it was ranked on its few samples beside candidates that answered them all.
- **CAPO no longer crowns a candidate you wrote over a better current prompt** (seen on `capo-pobb` with `arm_gate: author`, or with only your own candidates kept). From round 2 the current prompt stands in every election, so a worse candidate leaves the round held.
- **GEPA no longer drops the origin when one of its Pareto samples has no grade.** The first candidate was crowned without a comparison. Now the round holds, says how many samples are missing, and the next one reads them again.
- **A candidate stopped early no longer leads a round**: potter neither crowns it nor moves on to it, so a lift read on a few samples never beats a sibling's on the whole draw. A fork is refused where only such candidates remain, and says so.
- **The optimizer's prompt now shows every field it may edit**, an empty one included.
- **Potter and GEPA are now told the reply form your model is asked for**, marked as fixed. They could not see it, so many of their candidates asked for a form of their own and lost on it.
- **After a fork or a rewind, Potter still knows the candidates it already paid for** on the branch it left, and no longer proposes them as new.
- **Potter's critique is no longer cut mid-sentence**: it is asked for a length in words that fits.
- **A rewound or forked potter campaign tests on samples its line has not read yet**, the replaced rounds' included, while the dataset has any.
- **Resuming, or replaying with `ab`, after an upgrade that revised a scoring function no longer reads a crowned round as held.**
- **`new --config FILE` refuses a file with no `campaign` section**, naming it; it ran on the defaults and said nothing.
- **`new FILE` and `new --draft` take `--task-text`, `--task-file` and `--config`**, laid on the check-in before its turn is asked. They were dropped without a word, so the campaign ran on the turn's guess and the default budget. What a check-in cannot hold is refused before the file is read.
- **Ctrl+C on `new` before its campaign exists says that nothing was started**, and names the check-in kept; it said "Paused" and to `resume`, which had nothing to resume.
- **A bare `promptpotter` continues your last run again**; it ended in a traceback once you had one.
- **`new` names the check-in it keeps, what it cost and the whole line to go on with**, after a `--preview` too. The line it printed had lost the roots, the campaign and the caps that were typed.
- **A server that stays up no longer keeps every ledger and answer it has read.**
- **The spend an optimizer is shown now matches what its cap has counted.**
- **In a self-optimization run, a seat's token count no longer depends on which seat asked first**, its reasoning tokens included.
- **A self-optimization seat decides on its own answers alone**, so the same run on a used machine and a fresh one starts each round from the same lines.
- **A campaign's share of a spend cap counts a call that came back without a price at that call's limit**, as the cap does, and so does the amount set aside for held-out passes.
- **A campaign ceiling moved while several of its cycles run is shared out once.** Before, each running cycle could be given the whole amount of a raise, so together they could spend past the ceiling, and lowering it and raising it back left other shares than it began with.
- **The amount set aside for the held-out pass is the same whether the origin's own pass was bought or reused**: before, a second campaign on the same data set aside no tokens, so its last pass could be cut short by a token cap.
- **A run whose scoring stopped on two failed samples no longer crashes** with "scoring phase stalled" when later answers were already back.
- **A Harbor task that fails on a retry now reports what every attempt cost**, not only the last.
- **A provider reply that states a negative or impossible cost now counts as unreported everywhere**, like any send whose bill never came back, and never as a negative cost.
- **A run no longer stops when one answer came back without a token count**; that answer is left out of the measures that need it.
- **A run capped while a call with no cost limit is still out now stops (`no_rate`) at its next call** instead of sending past a count it cannot read; resume it once that call has ended.
- **A resumed self-optimization run now measures its new candidates on the same footing as its origin.**
- **A dataset with more than 40 fixed labels is now asked for a label too.**
- **A cell that fails after a dropped request now records how many of its sends went unbilled.**
- **Replaying a cell that searched the web now counts the search's cost against a dollar cap.** A search that reports an impossible cost counts as unreported. A backend that bills a web search on a pipeline that declares none now stops the run, naming the breach; the cost is still booked.
- **Replaying a cached answer now counts each attempt at its own price or its own limit**, instead of treating the whole answer as unpriced when one attempt was.
- **In a self-optimization run, an inner campaign no longer sees or inherits** what was left of the outer run's budget when it started. The outer cap still bounds every call.
- **A spend total no longer changes in its last digits** depending on whether the run was read fresh or from a saved checkpoint.
- **A campaign paused inside a round resumes after an upgrade instead of forking**, and an export names the optimizer that ran the round its prompt was measured in.
- **A self-optimization seat runs the same whether its outer run optimizes or compares.**
- **A run that fails while it forks its own line says what failed**, on the cycle it left and on the fork. Before, it named a problem of its own bookkeeping, and the cycle it left could look as if it had never ended.
- **Verify runs only with the count you typed.** After a count it could not read, closing the menu brought back the last good one, and Verify measured that many.
- **A changed sample whose answer is still loading, or could not be read, shows `—`**, not the mark of an empty answer.
- **Machine status shows one ceiling**: a throttled scoring pass, check-in or exiting run no longer holds a launch back; each sender still slows its own sends.
- **A run that ends without closing a round reads its held-out bench for its origin**, so campaigns run at zero rounds can be compared.
- **A parity check shows which optimizer call wrote an arm** and names a moved dataset, instrument or arm configuration, and a stuck leg fails by name instead of hanging the gate.
- **A self-optimization candidate an inner optimizer refuses while reading its settings** is recorded as that candidate's failure and names the inner task it was set up for.
- **A self-optimization cell still waiting for its turn to send** no longer names a previous inner run in its progress.
- **A check of a data root** (the upgrade's dry run, or a tool handed a data root) reads that root's own model catalogue and price lists, never those of the one its process started in.
- **An origin scored under dials shows its locked level from its first line**, instead of a level that changed once its scoring locked.
- **A candidate's setting of the wrong type refuses that candidate** instead of ending the run, and a setting its node does not offer is refused once, before it is applied.
- **Crossover trades only settings a search may move**: a model's route no longer passes to a candidate on another model.
- **Two runs on the same dataset no longer stall each other** on Linux, where each could wait for an example the other was measuring and never be handed it.
- **A run waiting on another wakes at once**, whichever service or user the other runs as, and every run waiting on one that died gets its turn.
- **A request still running when its account is deleted is refused** and leaves nothing behind.
- **A queued launch starts as soon as a refused deploy ends.**
- **A killed run is recorded as ended when it dies**, so the next run in line or in a head-to-head starts then, not at the next 15-minute check.
- **Forking with a steer you did not touch narrows nothing.** The page used to send every ticked value as if you had chosen it.
- **Only a value you added yourself is marked as yours** in a setting's menu; a model left out for its price or tier was marked so too.
- **A candidate's prompt edits show as prompt edits in the browser**, not as settings.
- **The terminal shows a check-in's paid calls as they run**, where it stayed silent until the campaign started.
- **A command whose terminal was killed no longer waits forever**, and a cancelled one gives its reason.
- **A candidate its run's cap or pause cut short says "halted"** instead of nothing.
- **A round that measures only the origin or the parent says so**, not "0 candidates".
- **A self-optimization run no longer stalls at a round's end to add up what its inner runs spent.**
- **Clearing "Halt at fitness" in a check-in now holds where the dataset states one.** Before, the dataset's own came back and the campaign still stopped on it. A config layer says it as `halt_at_fitness: unbounded`.
- **The host's first web sign-in while a terminal run is going is refused, saying to pause it or let it end**, as it is on Windows while a file under the terminal's folder is open, and signing in afterwards takes over the terminal's campaigns. Before, it opened an empty account beside them that no later sign-in could join to them.
- **A start's preview that is refused is asked once**, and the account's trail no longer lists refusals of previews nobody pressed.
- **An account with many old campaigns starts a run and opens its pages as fast as a new one**, where each start and the first page after an upgrade read every old campaign again.
- **One empty reply no longer stops a campaign at its origin.** It counts as a wrong answer, as it does in every later round. An origin that mostly gets empty replies still stops.
- **A round's measured cells include those of the prompt it carried over.** A held round's page showed "0 samples" under a filled scoreboard, and round 0 listed samples a later round added.
- **`held-out` fails when its pass scored nothing**, saying what stopped it; it printed the reason and exited 0. One you paused exits 130.
- **An inner run of a self-optimization campaign waits its turn on a busy machine.** Before, one that waited five seconds to be admitted stopped the whole run until you resumed it.

## [0.9.2] — 2026-12-18

> **0.9.1 → 0.9.2.** Mostly cleanup: code debt was worked down so each fact is computed in one place and worded once by the server, and the webapp loads what a page shows, so it opens faster. New on top: scorers are registered members a plugin can add, NeMo Gym environments run as panels, a launch past its account's run limit waits in line instead of being refused, every winner is measured on the whole origin panel, and a box deploy builds the new release beside the running one. Upgrading resets run data; accounts, money and datasets are kept. Needs Python 3.14. 144 commits since `v0.9.1`; the commits carry the detail.

### Added

- **NeMo Gym environments**: a dataset definition naming an environment's server runs it as a Harbor panel, graded by the environment's own verifier. (2c1eebe15)
- **A scorer is a registered member, like an optimizer**: each states which answers it can grade, a dataset whose answers it cannot grade is refused at the start, and a plugin can ship its own. (4ee6f5610, d41789b00)
- **The box states one health verdict over its probes** (held, broken or unverified), and the admin bot sends that verdict to Telegram. (92d60fa95)
- **You hear when a security fix is out**: once a day the app checks pypi.org and shows the host a banner. `RELEASE_CHECK=false` turns it off. (fc1234616)
- **`context_limit` for agent tasks**: a Harbor agent node caps its context, and the run reserves money for only that much. (942f55478)

### Changed

- **Pages open faster**: a restarted server reads only what a page shows, an outer run's tree opens its inner runs on demand, and the live event stream resumes where it left off. (1e46cb27b, 4a1ade2a0, 32a49b5d0)
- **Every rate, price, token count, duration and fitness is worded once by the server**, so the webapp, the terminal and the API say the same thing. (8f9d2cef8)
- **A launch past its account's run limit waits in line** and starts by itself when a slot frees. (ded477040)
- **Every winner is measured on the whole origin panel**: the run buys the origin-panel examples a winner was never scored on, so winners compare with the original on the same examples. `origin_panel_cells: 0` turns it off. (fdd563d3f)
- **A box deploy builds each release in its own directory** and switches `current` at the stop, keeping the last release for rollback. Once per box: set `DATA_DIR` in `deploy.config`, run `install-service.sh` from the new release's `deploy-linux/`, and re-run `install-admin-bot.sh` if you use the bot. A new `.env` key, `PUBLIC_ORIGIN`, names the install's address. (7e402e150, f07a2ac18)
- **Upgrading from 0.9.1 resets run data** (`promptpotter land-data --reset`); accounts, money and datasets are kept. An update now walks your data through each change it needs, and refuses, naming the file, what it cannot translate. (dc90a8e29, e8d20dad5)
- **API clients**: `turn_owed` (was `resolution_pending`), `search_parts_unpriced` (was `unpriced_tokens`), `export.json` version 10, `GET /api/v1/auth/api-tokens` (was the `list-api-tokens` command). (af06e03d9, a481ddd52)
- **Python 3.14** is required. (c11ddf36f)

### Removed

- **`set-concurrent-cycles`** and the account tab's run-limit control. (ded477040)

### Fixed

- **Spend adds up bills unrounded**, and a spend cap stops at zero. (ecd437eec)
- **Each stratum of a stratified dataset draws its own rows**; such datasets are cut anew. (55750f9ab)
- **A forked self-optimization run pays for its own inner runs**, and storage counts them. (2fdf6f25f, 123661052)
- **A run whose process died at the arms gate resumes at that round.** (45033ebb4)
- **On a phone**, hover cards span the screen and long table cells show whole. (e8c3ab968, da345fb18)

## [0.9.1] — 2026-12-03

> **0.9.0 → 0.9.1.** A run now spends what its providers bill, kept in one book, and each session acts only as the account that holds it. A stop, a refusal or a number nobody measured now says what it is, on every screen and in the terminal. Upgrading wipes run data. 37 commits since `v0.9.0`; the commits carry the detail.

### Added

- **A head-to-head shows its price before Start**, each arm at its own configuration; an arm nothing has measured reads "unpriced". (3a8cf8823, 1d31b4450, a1d745546)
- **Each sample says how its answer was read**: in the form the prompt asked for, by a fallback, or not at all; the prompt asks for the form its scorer reads. (6eac663ba, 882efc640)
- **Terminal reads take the API's flags** (`cycles --dataset --depth`, `dashboard --series --samples`), and `evidence` prints every number it serves, a missing one as `unknown`. (b65e4343e, 456d6985c)

### Changed

- **A run spends what its providers bill**: it stops on billed spend, not on what its open calls might cost, waits for them before it ends, and a run that died frees its allowance at once. (7d7db809c, 311773f07)
- **A session acts only as who holds it**: an MCP session is keyed by the account acting in it, a delegated token dies with its grant, an unsigned API request is refused while sign-in is on, and a follower reads only the campaign shared with it. (311773f07, 2a207aec6)
- **A campaign named alone answers its live line**: its page, `dashboard`, `set-limits` and `resume --campaign` follow its forks. (e76cfdbec)
- **A candidate is read at the samples it was decided on**, and reads short only of the samples it was itself asked. (6316fc9f3, 2ea33a954)
- **API shapes moved**: config knobs are the pipeline's own param rows, the campaign tree's deeper facts sit under `facts.deep`, warnings carry `timestamp` (was `ts`), `ab --json` serves the report's own fields, `evidence --top` is gone, and a malformed draft id is a 422. (a1d745546, 456d6985c, b65e4343e)
- **No migration ships**: upgrading wipes run data. (311773f07)

### Fixed

- **A stop says what stopped it**, counted on its own axis, tokens included; a run that kept nothing says so, and a failed run files the round it failed in. (aed9284b6, 7d64181f9)
- **A start that gets no sample right halts and says why**, pointing at the answer format or the matcher. (c2895fbe2)
- **What the run doesn't know reads as unknown**: a send no provider billed, a provider cache that reported nothing, the rows a comparison left out. (3a8cf8823, 311773f07)
- **A launch that cannot run is refused before it spends**: a model id no provider lists (with the nearest listed id), a refused effort level, a walk wider than its split. (43c484413)
- **A refusal names the act it bars and keeps its next steps.** (50d282f5a)
- **A reply cut at its token limit or stopped by a provider error is asked again**, never patched into an answer. (e76cfdbec, 1d31b4450)
- **Dataset text cannot break out of its fence**, and an edit that adds a role tag is refused. (2a207aec6)
- **dbllmbench cells run**, paid by the key that sends them. (db6024c6f)
- **A queued Run or Resume starts when its turn comes.** (2ea33a954)
- **On a phone, the masthead's figures hold one row**, so the account menu no longer opens over them. (456d6985c)

## [0.9.0] — 2026-11-30

> **0.8 → 0.9.** Six months and 14 releases after 0.8, PromptPotter grew from one prompt tuner into one framework that any optimizer and any system plug into. potter, CAPO, GEPA and LEVI are configurations of it, a new optimizer reuses every existing part, and an optimizer is a pipeline that PromptPotter can tune itself. A connector reaches any system, every optimizer is benchmarked the same way, and PromptPotter runs hosted for many accounts or on your own machine. This release rebuilds the engine underneath so that each fact is kept in one place. Upgrading wipes run data. 113 commits since `v0.8.21`; the commits carry the detail.

### Added

- **Bulletins**: the host posts a notice every account sees, and can withdraw it (`post-bulletin`, `withdraw-bulletin`). (bdd80dd66, a331377e8)
- **A queued launch waits on the box**, so the terminal that asked can close. (fb0ca83de)
- **Provider keys rest sealed** under a box key, and `delete-account` removes an account whole. (9934ffae3, 2ac02a80e)
- **The model list is a file** a host overrides at `<data root>/model_catalogue.yaml`. (76cb08af0)

### Changed

- **The engine underneath was rebuilt**: each fact is kept in one place, and every door reads the same answer. (d7e32144c, 4a04f471b, 49335c8a8, 17aa10e78, 505820180)
- **The optimizers share one race**, which differs only in the test that decides it. (471118aa6)
- **One `.env`**: a host merges `/etc/promptpotter.env` into `<install>/.env`, drops `ENV_FILE=` from `deploy.config`, and re-runs `install-service.sh` and `install-admin-bot.sh`. (2a0137ebc)
- **One n8n secret**: `N8N_WEBHOOK_SECRET` replaces `N8N_HARNESS_TOKEN` and `N8N_TRAIL_WEBHOOK_SECRET`. (7e77a32a2)
- **The box key**: `install-service.sh` makes it, `update.sh` refuses a box without it, and a host backs it up off the box. (2ac02a80e, 5dac30548)
- **No migration ships**: on an install still on 0.8.21's files, remove the files the landing names and re-add the provider keys.

### Fixed

- **On a phone**: eleven fixes at 390 px, from sign-in to the run masthead. (ffb8a9740)
- **An ended run frees its campaign's budget at once**, so a fork pressed right then is admitted. (53bbfd785, 945193491)
- **The admin bot's feed no longer stops** on a command filed before an upgrade. (7e77a32a2)
- **A failed send with no bill costs nothing**, so a spend cap no longer halts a run early on a server error. (29d889162)
- **A halted run says why on every screen**, with the step that continues it, not only in a button's hover text. (29d889162)
- **A stalled run's strategy step no longer ends it**: when potter escalates after rounds without progress and moves its own evidence panels, the run continues on the new layout. (baa195323)
- **A candidate measured short names what it fell short of**: one stopped behind a fuller rival reads "36 of 38 samples", never "36 of 34". (cbb7c76ca)

## [0.8.21] — 2026-11-26

> Rounds ask only the questions that can still change the winner, and every refusal says what to do next. Underneath, the tests were rebuilt on one offline world and a layer of indirection came out. Upgrading wipes run data and saved answers and renames two `.env` keys; accounts, API keys and the install's settings survive. 203 commits since `v0.8.20`; the commits carry the detail.

### Added

- **potter asks only the questions that can still change who wins**: it learns how hard each example is, sends each call to the candidate and example that say most about who is ahead, and decides as each answer comes back. (1356c77d6, 24372157f)
- **A refusal names what to do next**, at every door in its own words: the terminal's command and flag, the webapp's button, the MCP tool. (dcc98fd75, 2d053c7db)
- **API tokens and MCP over HTTP**: a script or an MCP client (`/mcp/`) acts as its account with a token minted in the webapp. (30af50704, 5273b6adb)
- **Speed controls**: `--lookahead N|max` and `--abreast N|all` set how many calls run at once, and every cap shows what it holds. (b27f4550e, e8d97499f, 3bb3f52f6)
- **The host's exhibit**: `EXHIBIT_CAMPAIGN` names a campaign every account with "Try & learn" on follows read-only. (23d82b69d, dcbb0f66e)
- **Charts read on hover and by keyboard**, and the lineage tree hangs each child from the arm that measured its parent. (8301ff49e, ee7a7a426, 5d150ac13)

### Changed

- **L1 edits a prompt instead of rewriting it**, each edit quoting the failing example it answers. (31c61ec5b, 69ada2b13)
- **Potter crowns as soon as a gain shows** (the paired point lift over its parent, `theta_election.crown: paired_point`), steps onto a round's leader that did not lose (`next_parent: not_lost`), and counts a crown inside the noise toward the stall (`not_separated_stall: counts`), the one stall L1, L2 and L3 escalate on; each baseline crowns by its own rule, and every level and lift is one `Estimate`. (61ef07161, a32639135, e08141a5d)
- **Every campaign default lives in `defaults.yaml`**, a run's declaration is a patch over it, and the headline column is θ (`display_metric: ability`). (1f7b1b8c7, da08f4717)
- **Spend counts every cycle** of a campaign against its cap, and a stale price list is said in `machine-status`. (534793fb9, ee8f1e4d1)
- **L4 (research tier)**: the outer reads each inner run and grades held-out seats on its own panels. (3d8e0f0c3, edf1f02cf, ccfe28b72)
- **The embedded door is async** (`await enter()`). (621586119)
- **Renamed**: `grade-bench` is `held-out` at every door, and `resume --on-divergence halt|accept|fork` replaces `--no-check` and `--fork-on-divergence`. (bb20cdcc2, de4c0cc47)
- **A connector reaches named endpoints**: in `.env`, `TERMNORM_URL=<url>` becomes `TERMNORM_ENDPOINTS={"local": "<url>"}` and `N8N_HARNESS_URL=<url>` becomes `N8N_HARNESS_ENDPOINTS={"<name>": "<url>"}`; a dataset names its connector `pipeline.connector` (was `pipeline.backend_type`), and `DBLLMBENCH_DB_URL` has no default. (a3312e3e1, 917861717)
- **An older release refuses a data root this one landed**, so a roll-back restores the backup. (6c944f6fb)
- **The tests run on one offline world**: each fact drives the real doors against a world that answers offline, at no spend. (06d541184, 99e918aad, c7c867197)

### Removed

- The knobs `pobb.lock_in`, `origin_gate.critical_only` and `convergence_patience`, and the `jupyter` extra. (61ef07161, 75428b66b)

### Fixed

- **On a phone** every pane fits its column, a touch control owns its 44 px box, and an open overlay sits at its trigger. (c16af40fb, d7dc22eb2, 78b0ca9e0)
- **A press moves the bill, never the record**: how fast a round sends changes what it costs, never what it decides. (ad166940b)
- **Robustness**: the server's event loop never waits on a lock, a deleted campaign is never re-made by a late write, and a rate limit worded as quota stays a throttle. (621586119, f2b8b1f8f, ea020d03f)

## [0.8.20] — 2026-11-13

> Every command is filed on its account's log, where it is read and cancelled by its id. A budget is a hard ceiling, diagnostics are campaign settings, and the webapp updates live and fits a phone. Upgrading wipes run data; accounts and the install's settings survive. 169 commits since `v0.8.19`.

### Added

- **Follow or stop anything you started.** `command <id>` reads where a command stands and `cancel <id>` stops it; Ctrl+C on a pass and the webapp's Stop send it. (8d0af99a5)
- **A budget is a hard ceiling.** Every send is held at its worst-case cost before it goes; `set-limits --overshoot on` holds its node's mean cost instead, for more sends in flight. (247d19d91)
- **Diagnostics are campaign settings**: the noise floor is the knob `origin_replicates`, round health serves the constant-answer floor, and an arm whose endpoint refuses a sent parameter is cut `refused`. (8f1cc69ef)
- **The webapp updates live and fits a phone**: reads follow a change feed, never a timer; at 390 px every pane fits and a card's extra actions fold into ⋯; panes load on first use, and `/stage/` is the full-screen view. (fcd23ba63, 5ec8e6382)

### Changed

- **One refusal at every door** (`code`, `message`, `details`), and every command is named by its verb on the CLI, REST and MCP.
- **Fitness is served in its scorer's unit**, everywhere `accuracy` was. (4a2dccf20)
- **A recipe is a field mapping** (`columns`, `rows`, `table`, `harbor_tasks`, `repo_file`); the benchmark-named recipes are gone. (26c5a3209)
- **One layering rule for every config document**, typed where it enters, so a wrong node, param or type is refused with its path. (6f376b982)
- **The climb leads with the selection's lift over the origin and over its parent**, each naming the cells it was read on. (29c641f87)
- **PoBB's stops are two switches** (`epsilon_stop`, `lock_in`), and `halt_at_fitness` is the one ceiling stop. (475b2e8e7)
- **Every connector declares who pays for its cells**, so a budget it cannot enforce is refused at launch. (6ab180547)
- **Only accounts and the install's settings survive an upgrade**, every process lands the data root at its entry, and the data root is held 0700. (63e64d48b, 2ab8e4d9c)
- **L4 (research tier)**: an outer cell scores its inner run's held-out lift over its round budget, one level deep. (dd47b4750)
- **`reindex` plans unless `--apply`**, as `compact-archive` does.
- **`TERMNORM_URL` has no default**: an install that reaches TermNorm names it in its env file (`http://127.0.0.1:8000` beside it). (67fd0fb24)

### Removed

- The diagnostic verbs (`noise-floor`, `seed-screen`, `probe-reasoning`), `origin-gate`, `step-cycle`, the `anthropic` provider (use `openrouter`) and the Langfuse and MLflow sinks.
- `/site-records/{table}` and `SITE_RECORDS_TOKEN`: a website keeps its own records. Move `site_records/` out of the data root before upgrading, or the landing refuses it. (2b82aa95a)

### Fixed

- **Robustness**: a pause stands only for the run it was filed against, a queued launch an interrupt ends reads `withdrawn`, a dead filer's command reads `cancelled`, account files survive a power loss and concurrent edits, a cell is bought once, TermNorm survives a reload under load, resends and judges bill correctly, and an all-error CAPO arm no longer flattens the ranking.
- **An upload starts on any backend**: a model is priced on the provider its node runs on, and a node no walk reaches (TermNorm's `direct_prompt`) is never priced or tuned; a node the graph fires off every walk declares `fired_on`.
- **A tap is the control's it lands on**: a phone's ⋯ fold shuts in the tap that picks from it, and a tap on a sidebar row's menu no longer opens the row's card. (a107b81ec)
- **soupsieve 4.1** closes two advisories (reached only through `nbconvert`), and **opentelemetry-api 1.45.2** closes CVE-2026-126360 (reached only through `mcp`).

## [0.8.19] — 2026-11-06

> An n8n workflow is a backend, every command and read is a host tool over MCP, and a node can grade several fields in one call. An account's bill is its own charges, a landing migrates what must survive and proves every file before it writes, and the webapp builds with Vite. Breaking on disk: run data is wiped. 61 commits since `v0.8.18`.

### Added

- **The `n8n` connector.** Each cell posts the candidate prompt to an n8n eval-harness webhook (`N8N_HARNESS_URL`, secret `N8N_HARNESS_TOKEN` in `N8N_HARNESS_AUTH_HEADER`) and grades the `answer` it returns; the model is the n8n node's, and no usage is reported, so a ceiling refuses its cells. A remote connector now declares its wire: `cell_path`, `read_reply`, `round_trip_is_latency`, `auth_scheme`, and a `pipeline_declaration` in place of `GET /pipeline`. (ba968afa8)
- **Several graded fields, one item per call.** `fields_match(predicted, ground_truth)` grades a node's JSON reply field by field against an object gold (`{field: [accepted, …]}`, `null` ungraded); a cell's fitness is the share right, and `field_accuracy` reaches the readout per arm and per round. (187d1f251)
- **One host registry, in-process and over MCP.** Every pressable command kind and once-answered read kind is a host tool, served by `HostSession` and over stdio by `promptpotter mcp`, admitted at its answer; a task is claimed only on a call that declares the Tasks extension. (fca59552b, 57edb3337)
- **The read catalogue.** Each read is a `ReadKind` naming its answer and mounted from its row; `ingest-upload`, `open-dataset-draft`, `open-origin-draft`, `set-user-settings`, `accept-terms`, `set-api-key` and `remove-api-key` are command kinds, and a draft-open retry under its key answers the draft it opened. (d16fdafb8, 676a186f8)
- **A landing migrates survivors and proves every file first.** `data_root.py::KINDS` names every file under the data root, its fate and its shape (`docs/specs/data-root.generated.json`); `land-data` stages each migration, proves every file as it would then stand and writes only when none refuses; `--reset` drops run data first; `update.sh` dry-runs the landing before it stops services. Two migrations ship: consent into `consent.jsonl`, and released jobs into `jobs/ended/`. (e065f7fec, fca59552b)
- **Tool calls on `ChatRequest`**, with multi-turn `ChatMessage`, wired and parsed by both clients; Harbor's terminus-2 agent sends on PromptPotter's own client. (079d752dc)
- **L2/L3 re-elect an arm** through `fork_proposal.stand_on`; `Election.reelection` renders in the webapp and the readout. (61e2d0f05)
- **A stage view.** `RunStanding.climb` reaches REST, CLI, readout and chat, and a Preferences toggle draws it large; one served `UNIT_FORMATS` prints every level, lift, band and token count. (0b728c9ba)
- **The operator channel**: one bot per listener, each notice declaring whether it rings; `health` gains `channel:telegram`; outside visits and their daily digest, which never count the host admin's browser. (2920cf83a, c132f13bc, e3b376a27)

### Changed

- **BREAKING — a node's `answer_field` is `answer_fields: list[str]`** (node config, `NodeOutputEdit`, the TermNorm wire); a node naming several is pinned to `response_format: json`. A measurement filed under `answer_field` matches no config. (187d1f251)
- **BREAKING — start clean: run data is wiped at landing** (`update.sh <tag> --reset`). Reshaped: `draft.json`, now one partial `CampaignConfig` laid over its basis (73b501cec); `ResolvedRunRecord` and `CycleSeedRecord` (aa372229f); `RoundClosedRecord`, whose standing counts `worked_s` (0b728c9ba); `Arm.replicate` (4b84f8237); `Election.reelection` (61e2d0f05); `.runtime/streams` is gone (113111440). Survivors are migrated, never wiped.
- **BREAKING — `promptpotter-self` moves to the research tier** (`research/datasets/`): a checkout runs it and no deployment offers it, so a `DATASET_OFFER` naming it refuses the landing. (c187dde37)
- **An account's bill is its own `charges.jsonl`**, never a fold of its campaigns' ledgers: a held charge before each send, a billed charge per priced part; the bill, the coupon and the Activity pane read the charges. (2fc5062bb)
- **A course names its connector once**: `CampaignPipelineResponse.connector` is the id `GET /backends` lists, and `backend_type` and the `backend_name` overlay are gone from the responses and `defaults.yaml`; `Connector.credential_header` builds the credential's header; an unregistered `backend_type` is refused naming the registered connectors. (57edb3337)
- **A dropped link is resent**: a wait no read clock bounds runs on TCP keepalive, so a connection lost mid-cell surfaces in about 30 s and `send_failure` resends it. `OptimizationOverrides.budget` states no default: only the fields sent move anything. (57edb3337)
- **The webapp builds with Vite**; Next.js is gone. `NEXT_PUBLIC_*` is `VITE_*`, static assets serve under `/assets/`, and the CSP's `script-src` drops `'unsafe-inline'`. (06b2b4150)
- **One optimizer selection door and a typed `NodeConfig`**: a mistyped manifest refuses its landing. (389653b95)
- **A store read refuses what it cannot parse.** (113111440)
- **One `Said` row and one `Tone` carry every composed line**; the screen is a subject plus open views, laid out as snapping columns. Grade on bench moves to the Leader card and the masthead is read-only; Trend, Score Frequency and the canvas tooltip are gone. (40a0b511a, 70e860660, d36f9af7e)
- A refused command or launch exits 1, and under `--json` prints its error's code, message and details. (5c5d69669)
- Fewer rebuilds per poll: a warm family-tree build 38.0 → 12.2 ms. (965c5d32f)

### Fixed

- **The upload check-in works again**: an upload whose headers are not `query` / `ground_truth` opens its draft; a paid turn that came back empty is served with its cause; a blank task is refused, and a blank cell in a chosen column names its row. (eadded181, 1cfd00b01)
- The campaign pipeline read no longer answers 500 when a course names no `backend_name`. (57edb3337)
- The Files walk and the empty-directory prune reach past `MAX_PATH`. (0440be98b)

## [0.8.18] — 2026-10-31

> One shape end to end: an individual is its prompts, a dataset is its content, one `Budget` bounds a run, every run input is a record, and a head-to-head is minted in one act. The optimizer climbs: L1 holds `answer_format`, PoBB stops a clear leader at the election's bar, and the climb is served per minute, candidate and $. Breaking on disk: run data is wiped. 134 commits since `v0.8.17`.

### Added

- **Pools.** One `Pool` slice (`BlockPool`, `DemoPool`) any manifest seeds and reads under `off | open | closed`, banked whole; `EarnedLibrary` / `EarnedBlocks` go. (83d049d60, c4a803b3a)
- `discard-draft` verb. (8f1a0e13e)
- `export --tier chat|report|notebook|deploy|package`: five served readings of a cycle, the same at `GET …/cycles/{id}/export` and on the candidates card; `export.json` carries a PROV-O `lineage`.
- **The climb is served**: Δ per minute, per candidate and per $ on the activity channel and in `readout.log` (`climb_line`). (26d36ebec)
- **A landing waits on live producers of older code**: `update.sh` asks `close-admission <target>` from the current checkout before it moves anything and holds admission closed until the new API starts; a run records its code revision. (9b664d2f1)

### Changed

- **BREAKING — an individual is `{prompts: {node: NodePrompt}, pipeline_params, lineage}`**; each prompt node declares its fields, shots are sample keys; `PromptTemplate` is deleted. (f0625b8b8)
- **BREAKING — a dataset is its content.** `dataset_hash` hashes the banked rows, the archive keys on `sample_key`, served `sample_id` is `position`; `replace-dataset` is deleted; `StopReason.max_rounds` is `rounds_budget`. (86fe03da0)
- **BREAKING — `RunDeclaration.purpose`** (`Optimize | Compare(arm)`) replaces `arm`. (2d17020ad)
- **BREAKING — one act mints a head-to-head.** `head-to-head <dataset> --head-to-head <id> --arm <key>=<optimizer>[,<knob>=<v>…]` (REST `mint-head-to-head`, the embedded `run_head_to_head`, a check-in's Start with `head_to_head`) plans, prices and admits every arm before any takes a key, all or none; each arm runs the one budget on its own book, and a retry under the act's key answers its arms. `new --arm` and `mint-campaign`'s `purpose` are gone.
- **BREAKING — arms are keyed by content `ArmKey`**; `Candidate*Record`, `ScoredCandidate`, `CandidateProposal` and `CycleResult`'s level lists are deleted, `RoundClosedRecord` carries the `level_series`. (609b060d6)
- **BREAKING — one tenant δ ruler**: the `RulerRecord` ledger record is deleted. (6a6901b40)
- **BREAKING — the control-plane specs are generated** (`docs/specs/openapi.generated.json`, `events-asyncapi.generated.json`): the hand-written `api-openapi.yaml` / `events-asyncapi.yaml` are deleted; an invalid payload answers `422 request_invalid`; CLI `step-cycle --step-rounds`, `submit-arms --arms`. (731e31328)
- **BREAKING — removed routes and flags**: `GET /campaigns/{id}` (2a6adac46); `bench --cycle`, the bench grading the campaign (9b2108d55); `GET /cycles` and `GET /campaigns`, both answered by `GET /hierarchy`, whose `HierarchyResponse{entries}` the `cycles` verb's `--json` now prints (ac7512882).

- **BREAKING — start clean. One `Budget` bounds a run** (`domain/spend.py`: `usd`, `tokens`, `rounds`, `wall_clock_s`) as it is asked, admitted and standing. It replaces `LaunchLimits`, `HeldLimits`, `RoundsCap`, `SpendCeilings`, `ArmBudget` and the `optimization.ceiling` / `max_rounds` knobs, now `optimization.budget`; `halt_at_accuracy` is a stopping knob, refused on an arm (`arm_halt_refused`). The ledger's `run_limits` record is `standing_budget`; `mint-campaign`, `start-run`, `start-checkin` and `change-run-limits` carry `budget`, `start-run` also `step_rounds`.
- **The ceiling is the campaign's**: one book its live cycles share, seeded off every cycle's ledger; admission refuses `campaign_ceiling_held` / `campaign_ceiling_unshared`.
- **Wall clock is a budget axis** (`--max-wall-clock`): a remote cell is bounded by its connector's `cell_envelope_s` and the launch's clock left, cut `HALTED`, the run stopping `wall_clock`. `Connector.cell_wait_s` is gone.
- `ArmSpend`, `ArmCost`, `CloseSpend` and `RunStanding.spent` are gone, each a fold of the spend facts read at its scope.
- **Every optimizer runs on one model by default, `qwen/qwen3.7-flash` with reasoning off** (was `openai/gpt-6-luna`; GEPA and LEVI on `qwen/qwen3-8b`, retired on OpenRouter).
- **The `openai` and `anthropic` SDKs are gone**: both clients post over httpx; the `anthropic` extra is deleted.
- **No core install carries LiteLLM**: it arrives only with the `dspy` or `harbor` extra, and its send meter lives in the `harbor` connector.
- The gate runs two serial lanes, py and web, each tool owning its own parallelism; the learned admission scheduler and its weights cache are gone. pytest's rss ceiling is read by `tests_owning.py --record` off its own peak. (2e0cd33a7)
- `offer-extras`, and the server's boot, refuse a `DATASET_OFFER` naming no dataset; `update.sh` stops before any extra is dropped. (2e0cd33a7)
- One `columns` recipe replaces `aime`, `bbh`, `mgsm`, `gsm_hard` and `bbeh_mini`.
- **Every paid pass scores at most 150 rows and stops on the one pause** — round, origin, bench, verify, noise-floor; a definition or request asking for more is refused (ADR-0010).
- **An election pools the round's draw with each arm's origin-panel cells**, promotes only where PoBB would cut the parent, and a round draws blind of the leader's θ.
- **BREAKING — block libraries are packs the operator installs** under `block_packs/`; core ships none and `config/prompt_variants.json` is deleted.
- **BREAKING — a ledger line no model accepts refuses its cycle** to every reader of its kind.
- **BREAKING — no migration: a shape change wipes run data.** The `restamp` verb is deleted and `update.sh` no longer runs it or fails a deploy on an unreadable campaign; a released job's file is deleted by the job registry once its day ends; hard samples, prompt exports and ledger `llm_call` usage read strictly.
- **BREAKING — every run input is a record**: every act on a head-to-head arm is admitted and leaves the comparison (a fork off an arm leaves it for the campaign); the campaign ceiling is a record on its root ledger; record fields no longer default; `reset` banks across a reshape and takes every draft claim first; a Harbor trial whose logs moved is refused. (9b664d2f1)
- **BREAKING — a round banks the reference it read against** (`RoundOutcome.reference`), so CAPO's and GEPA's elections crown against the line's parent; `RoundPlan`'s fields are the round roles; one restatement seam; a line stands on its origin until an election crowns another; a cladogram extent is the served `main_line`, forks and inner runs included. (52b76f719)
- **L1 never writes `answer_format`**, and a held leader ahead of its parent re-reads the next panel. (1c9288f9b)
- **PoBB stops a clear leader at the election's own admission bar** (`Selector.admission`); `lock_in`, `lock_in_n_min`, `epsilon_elimination` and `leader_lock_in` fold into `early_stop`; `decision_grade` is gone. (24a05c2bf)
- The pre-push hook proves only a push to main. (37d229a12)
- **BREAKING — removed on-disk shapes**, each now a ledger record or a fold of one: `campaigns/{id}/result.json` (the line's `launch_clock` records, bench passes and spend), `pipeline.resolved.yaml` and `experiment.resolved.yaml` (`resolved_run`), `bank_partition.json` (`bank_partition`), the `round_standing` record (carried by `round_closed`), and the `optimizer_state` record (a `round_restated` statement, which a repair's re-bank writes too).

## [0.8.17] — 2026-10-15

> The first people from the internet ran on app.promptpotter.com; what they hit is closed at the root. The arm gate, any table, critique clusters, verify as a banked pass, scoring dials, the trail, MLflow, an L4 environment pool; underneath, typed records end to end and a browser that computes nothing. 81 commits since `v0.8.16`.

### Added

- **Arm gate.** `optimization.arm_gate: off | review | author`; `submit-arms --file arms.yaml` from every entry point; one `operator_hold` with the origin gate. (83d018110)
- **Any table.** `tabular_ingest` reads CSV, XLS, ODS, JSONL off the bytes; every upload kept at `projects/{tenant}/uploads/` and ledgered; `DATASET_OFFER`, `offer-extras`. (c5a797904)
- **Critique clusters.** `FailureCluster` (`sample_ids`, mechanism, claim); `failing_samples` one row per miss; `targets_rows`. (6e67223ff)
- **L4 environment pool.** `promptpotter-self-pool`; `information_per_price` draws banked as `priced_draw`. (f2df668be)
- **Verify as a banked pass.** `verify:enter / graded / exit` on the ledger; reading on fresh cells, lift over C0 paired per cell; `--strategy random|hard`. (c80995e79)
- **Scoring dials.** `dials:` in a scoring block, `lock_criterion` at the origin, one `Criterion` at three rungs. (49960194a)
- **The trail.** `AccountEventRecord` on the workspace ledger; `account_trail`; `trail` verb and `/trail <email>`; briefing webhook; `/site-records/{table}`. (e76e00e06, 7f7519c20, 3847d6b1c)
- **MLflow server.** `MLFLOW_TRACKING_URI`: a run per closed round, the winner a prompt version. (32bbbc124)
- **Prompt library with provenance.** `PromptBlock` carries source, paper, locator, the models and scores behind it. (c8d8d245e)
- **Third-party optimizer** from `examples/optimizer-plugin/` via `promptpotter.optimizer_nodes` / `optimizer_runtimes`; runs under every bench feature, cannot yet name another optimizer's members (roadmap C9). (a8b99b489)
- **`Connector.extra`**: launch refuses `422 extra_missing`; a dataset lists `missing_extra`. (a0731cbc8)
- **Auth closes by default.** `PROMPTPOTTER_AUTH`; login bound by cookie; `/machine-status` scoped to the account; CSP; redaction scrubs tracebacks; Harbor rosters pinned on disk; CI least-privilege, SHA-pinned actions. (351aba55c, 44bc0c0dd)
- `CITATION.cff`, `SECURITY.md`, `LicenseRef-MIT-RG`, `publish.yml` checks the tag against both. (this release)
- `pin-roster` verb; `update.sh [REF]` deploys a named tag and prints it. (7e3453636)
- `PROMPTPOTTER_ENV_FILE` names the configuration file, as `PROMPTPOTTER_HOME` names the data root. (71f2357c9)

### Changed

- **BREAKING — start clean.** Typed records end to end (63a03e6bf, de806381b, d06116e24, d5123b5fb); `AccountEventRecord.detail` → `subject` (2ccaaae7a); `ROUND_WINNER` keeps `parent_id` only, decisions lose `interval_method` (11a618f26).
- **Renames.** `csv_ingest` → `tabular_ingest` (c5a797904) · `MLFLOW_ENABLED` → `MLFLOW_TRACKING_URI`, `traces/mlruns/` gone (32bbbc124) · `targets_cluster` → `targets_rows` (6e67223ff) · `scoring_composite` → `scoring_matcher` (49960194a) · `ScoreEntry.invalid_reason` → `collapsed_by` (166597f9b).
- Backend host is operator config, `TERMNORM_URL` on `Connector.endpoint`. (351aba55c)
- One config read, one `DiagnosticError` (`diagnostic_refused`), one embedded `launch(...)`; `require_core`. (d995a935d)
- Self-fed read index, in-memory trace sink. (d6560d6d4)
- `gate.py` runs every CI check; `--staged`; LF everywhere; a `CLAUDE.md` per subpackage. (33e55ca34)
- The gate admits on each check's measured cores, seconds and rss, and runs every check without the desk's `.env` or workspace; `e2e/serve.mjs` takes `--auth=on|off`. (71f2357c9)
- The browser reads served facts and derives none. (0d8011635, 576dc9459, aa1d126c4, 6bff54f46, 4a43a48ee, 6e7e5a827)
- One launch carrier `JobSpec`; `set-limits` sends `ceiling {usd, tokens}`. (5e5805c88, 1366816cf, 9be2e7cda, b308db671, 755de5ef5)
- Surface ledger and offline parity run (38140fccd); `.python-version` (85a6aefc0); tests filed by the code they own (3f36d45dc, c5148ab6e); docs cut to obligation lines (ef305bb20, 3a8b3e211, 6c08a205f).
- Google sign-in asks `openid email` only (1fec24d63); `TERMS_VERSION` 2026-10-11 (6291955ef); login page mark and tagline (961c53ff8).

### Fixed

- A budget-cut round is a holed panel; a stop between election and close unwinds the round. (4b5bacb99)
- Collapsed proposals drop from the scoreboard, never rank at 0.0. (166597f9b)
- The ladder reads true stall depth under `l1_patience: 0`. (bf309c312)
- `extend_ruler` runs to a fixpoint; `_cap_runaway` off by one. (0d6ebe376)
- `spreadsheetbench-s10` model; `reset` keeps `.cache`; null token counts read as zero; `unmeasured_delta` notice. (ef305bb20)
- A clamped call keeps its own seed; the offline fake answers by node, seed and turn. (d5e92e5b0)
- OAuth flow cookie carries the server's provider name (CodeQL py/cookie-injection). (44bc0c0dd)
- Secret settings are `SecretStr`; the redactor keys on type, so webhook URLs are covered. (7e3453636)
- Chat pipeline hero (692f9a129); Playwright tiers never retry (a0731cbc8); MLflow rename landed whole (32bbbc124).

### Removed

- `ENVIRONMENT`; `register-backend`, tenant `backend_url`, the backend registry. (351aba55c)
- `load_campaign_config`, the startup checklist, the round-summary projection. (d995a935d)
- `GET /diagnostic-runs` and 35 unread served fields. (0d8011635)
- `resolve_root_config`, `draft_campaign_config`, `build_cycle_config`. (5a257ca72)
- The 17-card mask form; `useVerifyRuns`. (49960194a, c80995e79)

## [0.8.16] — 2026-10-06

> PromptPotter stops being one optimizer and becomes a **bench that optimizers run on**. Every optimizer, ours included, is a manifest the bench executes: it inherits measurement, the content-addressed archive, one spend ledger, persistence, all five entry points and the control plane. CAPO, LEVI and GEPA ship as presets at their paper configurations, and every result is graded the same way on a held-out bench set that no optimizer ever sees. A head-to-head now holds two optimizers to one instrument and one budget, and Compare puts them side by side. Around the bench, a run got lighter: it runs in its own process, a low spend ceiling no longer throttles how many cells are out, and the screens reading it answer in milliseconds. 78 commits since `v0.8.15`.

### Added

- **Pick the optimizer.** `optimizer: potter | capo | levi | gepa` is a campaign field. You can set it at check-in, with `new --set`, through the API or the embedded run, or with DSPy's teleprompter `Loop`. Each optimizer's knobs are node config in its own manifest, editable per campaign.
- **Three peers as presets, not wrappers.**
  - **CAPO:** population, crossover, few-shot mutation, block racing, paired-t elimination.
  - **LEVI:** proxy sampler, CVT-MAP-Elites archive, 90/10 small/large model routing.
  - **GEPA:** reflection on its own model, minibatch gate, Pareto-front pool.
  - Paper values and templates are cited in each manifest, and every deviation from the paper is listed.
- **A held-out bench score is the headline.** At run init the bank splits into a search pool, a bench set and a demo pool. An optimizer never sees the bench set. The bench grades each optimizer's pick with one evaluator, bills that pass under its own name, and serves a per-round series and a BEST line. A pass names the candidate it grades and leaves its reading on that candidate's row.
- **Head-to-heads.**
  - `new --arm <h2h>:<key>` mints a controlled arm of a declared head-to-head.
  - Every arm runs on one instrument (split, origin, scorer) and one budget.
  - A later arm adopts the declared split and budget, and is refused if its instrument differs.
  - `evidence` pairs the arms only when their instrument matches. Each arm is priced by spend, calls, worked clock and replay share.
- **Compare.** Campaigns side by side under a verdict the server computes, with spend read live from each arm's ledgers. One action opens any candidate against the origin, and each card shows what a cell of that point averaged: time, tokens, prompt length, and cost where the connector bills per cell.
- **Few-shot examples by demo-pool id.** L1 and CAPO both edit them, and they render inside the prompt structure.
- **A campaign's result has a home:** `campaigns/{id}/result.json`, holding the terminal cycle, the bench passes and the arm's cost.
- **Every optimizer has an offline run** (`scripts/offline_run.py`). It is how parity is proven: requests and decisions came out byte-equal across all four optimizers.
- **Node types beyond `llm` and `measurement`:** `sampler`, `eliminator`, `selector` and `algorithm`. The shared parser checks how they are wired.
- **The time ray shows how long the open cell has been out**, so one slow cell no longer reads as a stuck run.
- **TypeDB's own query benchmark as a backend.** The `dbllmbench` connector runs db-llm-bench's runner in a container built at a pinned upstream commit, keeps its retry loop and scorer, and optimizes the one skill file its template loads. `reactome-typeql-42` ships as its first dataset, with 14 of its 42 questions held out.
- **One measurement log.** Records → Measurements is one table of every measured cell for a cycle, a campaign or a whole dataset, ranked by sample, by candidate or in time order. A cell opens in a side panel at an address you can link.
- **`set-limits` moves a running cycle's spend, tokens and round cap**, from the CLI, the REST API and the webapp alike. The round loop picks up a new cap at the next clean round.
- **L2 and L3 check an agent skill against three tiers** before anything else: valid and safe, no repeated guidance, and lift. L2 names the tier that failed.
- **Every run writes its readout to `cycles/{id}/readout.log`**, whatever launched it: CLI, embedded run, API or webapp. `logs/latest-readout-path.txt` names the newest.
- **Campaign rows lead with the vendor's mark**, so a stack of campaigns reads by brand straight down, and the card carries every setting whole. A preference opens a campaign straight into its candidates. The webapp wears the new PromptPotter vessel mark.

### Changed

- **The round walks its optimizer's manifest.** Potter's L1/L2/L3 ladder, PoBB and θ election are now potter's own nodes and controller, not the loop's spine. The generic surfaces (dashboard, racing stream, review, webapp) speak no potter vocabulary.
- **θ surfaces only where a round's selector stamps it.** A peer's round is read on its own objective.
- **A mask lens is a cell scorer over each arm's rows.** A lens therefore reads exactly what a fresh run under that formula would report, on any subset.
- **L4 reads its outer graph and cells off the inner manifest**, so it tunes any optimizer, not only potter.
- **Default model:** `openai/gpt-6-luna`
- **A launched run executes in its own process**, so a running campaign no longer slows the screens reading it, and an API restart leaves a paid run alone. With one run measuring, the time ray's 95th-percentile read went from 663 ms to 37 ms.
- **Reads are fast, and a run stops re-reading what it holds.** A polled read folds only what a ledger appended since the last one, and responses answer "not modified" when nothing moved. The campaigns list went from 4.1 s to 50 ms, a two-round run's local time from 31 s to 11 s, and run init from 6.7 s to 2.8 s.
- **A low spend ceiling no longer throttles concurrency.** A send is held against the run's ceiling at the dearest bill its node has actually returned, and at its worst-case bound only against the account's reserve. On `justlogic-d234` at a $0.15 ceiling a run went from 662 s to 321 s.
- **Every paid send is admitted before it leaves**, litellm's included. A cell reserves the run it declares rather than every retry it could need, and a cell carried into a wider panel replays instead of being measured again.
- **L1 reads the failing problems.** The generator is shown whole transcripts of the parent's misses, and one variant per round rewrites instruction, thinking style and task intent together as one method. The critique names one highlight per failure cluster.
- **A round is separable when its pick clears the origin on the shared cells**, not on one round's interval against a moving parent.
- **The task framing is frozen after run init.** L2 and L3 no longer rewrite it.
- **One round verdict, printed once at round close:** the board with scored and expected cells, SELECTED or HELD, why, the lift interval and the overlap. The readout ends on the bench headline.
- **A run's ending is one `stop_reason` everywhere it is named**, from one table.

### Fixed

- **An OpenRouter "Insufficient credits" 402 stops the run** instead of being retried as a transient error.
- **A validation wound that is not fatal keeps its score.**
- **The scorer id is the one the run graded under.** `log.md` now reads the config the run actually executes.
- **A peer rewrites the whole prompt.** CAPO, LEVI and GEPA used to append to the origin's prompt and could never take a line back, and GEPA's first reflection saw an empty instruction. A peer's fan-out also lands every send before it stops, so a budget stop no longer strands part of LEVI's budget.
- **A retry that recovered is not a failed node.** A round whose every cell answered after one schema repair read as starved of evidence, and potter ended the run at half its budget. The degraded count reads the same rule.
- **An optimizer call cut at its token cap says so**, in the readout and in the round file.
- **The ruler links a cell it has not seen instead of failing the round**, and marks the arm's reading with an `unmeasured_delta` caveat.
- **A killed Harbor run no longer leaves containers behind.** The next run sweeps what a hard kill left and spares every live cell.
- **The held-out pass fits under the ceiling.** Its set-aside follows the selection's cell price, where the origin's price cut the pass short for a pick that writes more.
- **L2's layout listing has the shape of its edit.** Shown slot by slot, a model answered with slot names as keys and the edit was refused. L2 is offered only panels that render something.
- **Parallel runs share the machine.** A run armed to the slot pool's depth no longer keeps every slot until its round ends, and runs launched together on Windows no longer collide reading one archived run.

### Removed

- **The `stats` extra and scipy.** The seven calls it served are stdlib plus local routines now, which saves every process 69 MB.
- **`set-budget` and the `change-spend-budget` command**, replaced by `set-limits` and `change-run-limits` on every surface.
- **The `exact_match` scorer**, replaced by `label_match`.
- **`GET /datasets/{name}/preview` and `GET /datasets/{name}/measurement-series`**, replaced by `GET /datasets/{name}/cells`.
- **`index.json` `status`**, replaced by `finished_at` + `stop_reason`, and the unread `spend.loop.model`.

### Technical Details

- **78 commits since `v0.8.15`** (2026-09-21 → 2026-10-06): 30 features, 14 fixes, 14 refactors, 6 performance, 13 docs, 1 chore. 924 files changed.
- **BREAKING — start clean.** Wipe `campaigns/`, `measurements/` and the reuse caches. Content keys, the individual and the round document all changed shape.
  - Potter's treatment digest moved and L2/L3's prompts changed, so banked L4 outer origins re-measure. `justlogic-d234` has a new origin.
  - `application/optimization/` split into `application/bench/` and `application/optimizers/potter/`.
  - `assets/optimizer/` moved to `assets/optimizers/<name>/`.
  - Potter's knobs left `OptimizationConfig` for its manifest's node config.
  - Patiences, epsilon and the lives cap moved from `RunLimits` to `PotterLimits`.
  - `headline_metric` is renamed `display_metric`.
  - `index.json` `final.bench` is gone; read `result.json`.
  - `dataset_split` is now real, not display-only.
- **Identity:** a `Treatment` names which optimizer ran, and swapping the optimizer is a new treatment. The bench set is the `Instrument`. Each llm node has its own call digest, taken off the manifest.
- Connectors, judges and optimizer members load through one entry-point registry.
- The wheel carries the `dbllmbench` runner's Dockerfile.
- `pyproject.toml` → 0.8.16; `APP_VERSION` derives from it and `uv.lock` records it.

## [0.8.15] — 2026-09-18

> Campaigns run fast: a round measures all of its candidates at once, and still reads like a round that took them one at a time. Around that, a campaign says what it runs with and holds what it may spend, an agent's skill actually reaches the agent, and a round says which clock its verdict quotes. 42 commits since `v0.8.14`.

### Added

- **A round measures every candidate at once** — up to 16 cells in flight, or a depth it picks itself — and still decides them in order, so the record is the serial round's.
- **Set how many campaigns you run at once**, beside the account's spend and token meters.
- **Author a node's structured output in the check-in.** A field tree sets the schema, the answer field and the JSON format in one save, and each field can be locked against the optimizer on its own.
- **What an agent is, in one place.** Prompt, skill, tools and context are leaves of one tree, each declaring how it reaches the model — handed over, or left there to be opened. It lands in the backend connector, so every backend gains it.
- **`ab --campaign X` replays any banked campaign**, not only the one you are attached to.
- **A campaign is reproducible.** Seed, temperature and route order are one campaign-level clamp that every way in reaches.

### Changed

- **A spend cap is held before each paid call, not read after it.** A call whose worst case does not fit is never sent, and a call that never reports is charged its whole bound.
- **An agent's skill now reaches the agent.** On a Windows host its frontmatter was dropped in silence, so every arm ran the same episode with no skill at all: 0 of 4 opened it before the fix, 10 of 10 after.
- **Infrastructure failure is not a score.** A trial that died on a registry, a mirror, a provider throttle or a harness timeout used to bank as the agent's result. It is retried, then halts the walk.
- **A cell measured but ungraded is not a cell that failed** — it keeps its paid output as unscored, instead of scoring 0 and abandoning the candidate's whole walk.
- **`improved` is the promotion clock, not a result.** Time to the first separable round is served beside it, and the headline names which one it quotes.
- **A campaign row says what it runs with**, and reads in dollars.
- An optimizer call that hits its deadline ends the run.

### Fixed

- **A round that graded no cell used to take its readers down** — every arm errored, or the backend grades by verifier. An accuracy nobody measured is a gap end to end now.
- **A named campaign was paired with another's cycle** — `pause`, `set-budget`, `skip-searchpoint` and `step-cycle` under `--campaign` acted on whatever was active.

### Technical Details

- **42 commits since `v0.8.14`** (2026-09-10 → 2026-09-17): 18 features, 11 fixes, 11 refactors, 2 docs.
- **BREAKING — start clean.** `LaunchLimits` is the one carrier a launch asks, admits and holds, replacing `RunLimitsPayload`; `n_rounds` is `rounds_closed`; stored `param_keys` migrate to schema paths, so banked L4 origins re-measure; `new --sweep-batch` is gone, replaced by `axes:` in 0.8.14.
- **A TermNorm backend needs `03fc7cf` or later**, which serves each node's `spend_bound`; harbor and dspy cannot run under a cap yet.
- Eight dependency advisories cleared, the last two a `soupsieve` ReDoS (≥ 2.9.0).
- `pyproject.toml` → 0.8.15; `APP_VERSION` derives from it and `uv.lock` records it.

## [0.8.14] — 2026-09-10

> Until now PromptPotter tuned one prompt and read one answer. It can now optimize a **multi-turn conversation** and a **tool-calling agent**: the prompt goes into a container, the agent works the task, and the task's own checker scores it — with each step scored separately instead of one number for the whole run. The rest matters mostly when you are choosing *between* setups: `evidence` reads any two variables as a grid, so "which model is actually faster here" is one question instead of launching each point by hand, and the optimizer now only tries settings the model in that slot will accept. 82 commits since `v0.8.13`.

### Added

- **Optimize an agent, not just a prompt.** One trial is one measured cell: the candidate's prompt is written into the container as `SKILL.md`, the agent runs, and the task's own verifier writes the score. A cell can equally be a multi-turn conversation, with the connector declaring where the answer lives rather than core guessing it from a sentinel. Three benchmarks ship to run on — spreadsheets, terminal work, and long-document Q&A.
- **A conversation is graded step by step, and grading is bought once.** An LLM judge is a measurement banked beside the answer, not a term inside the scoring formula that every re-score pays for again. Each step banks its own number, so *did it find the evidence* and *did it answer* stop being one figure, and a step that crashed no longer scores better than an honest wrong answer.
- **A screening panel is an ordinary campaign.** `axes:` generates the full product as normal campaign cells, so every method that reads a campaign reads a screen too; `sweep_batch` is deprecated — it could not vary dataset and did not balance. `evidence --grid row,col` serves any two of those variables as a pooled grid, and across five banked campaigns it caught `agent.model` aliased exactly by `dataset`, so "the slow model" was really the slow dataset.
- **Lock and unlock what the optimizer may change, from the panel.** Each knob on a node shows its permitted values as ticks; ticking one pins the axis, and the padlock is drawn from that rather than from a separate flag claiming it. The same control appears everywhere it is needed, instead of two editors a screen apart contradicting each other about one axis. Which model runs, and whether a node sends its output schema at all, are both ordinary axes now.
- **Several campaigns at once.** One queue, tenant-fair, least-served next. A full machine puts you in line rather than refusing you.
- **`probe-reasoning <model>`** — ask an endpoint which reasoning levels it actually honours. Six cheap calls, writes nothing.
- **A phone layout.** Tabs become a bottom bar, the run controls dock, and the chat renders small, because on a phone the conversation is the subject.
- **A perfect round is checked.** A round that scores 100% re-tests its winner on cells it has never seen — the one round whose number nothing questioned.

### Changed

- **Judges stopped re-reading the haystack.** Every judge was sent the question *plus every document the model had to read*, three times per answer, for evidence no rubric consults. Over one benchmark's 254 rows: **35,370,387 characters of judge input where 93,114 would do**.
- **The optimizer only proposes settings the model will accept.** A node's options used to come from a config file written before anyone knew which model would run there, so the search held the wrong list. The model answers now, a refused value costs nothing instead of costing a candidate its whole panel, and a value space of one leaves the menu entirely (eleven dead axes across the shipped datasets).
- **The browser stopped computing what the server already knows.** Five numbers moved server-side. One of them mattered: a browser-side argmax cannot apply the election's eligibility rule, so a held round drew a lift interval for an arm the election had already refused.
- **The route is pinned so a provider's prefix cache can hold.** A throughput sort was re-ranking per call and putting most optimizer calls on an endpoint that never caches.
- **Every account re-accepts the terms** — the consent record pointed at legal pages that had not been published.

### Fixed

- **A score was flattering itself.** A cell re-measured inside one round reached the ability fit as two independent observations, so every error bar shrank and candidates were eliminated on confidence the run never earned. Silent, and always in the pleasing direction.
- **Absence was being written to disk in the shape of failure.** A cell nobody attempted, a cell with no label, a candidate that never got read — each was scored `0`, so one rate-limit hiccup could read as "98% of this round returned nothing, the pipeline may be broken". Absence now renders as a gap, never as a zero.
- **A campaign did not own what it ran.** Settings lived in one file every campaign on that dataset shared, so an edit rewrote runs that had already finished — one had its turn limit cut from 10 to 4 the day after a run at 10. A campaign now freezes its settings at start.
- **The quickstart could not reach a first result.** `pip install` then `new <file>.csv` preflights a backend the front page never told anyone to start, so a clean machine refused.
- Plus roughly twenty smaller corrections across scoring, display, resume and the dataset preview — each one a number that read wrong on screen or a surface that answered from stale state.

### Technical Details

- **82 commits since `v0.8.13`** (2026-09-02 → 2026-09-10): 36 features, 15 fixes, 13 refactors, 10 docs, 6 chore, 2 test.
- **BREAKING — start clean.** No shims: cycles written under the old keys stop loading. The three merging slots are renamed to say that they merge (`pipeline_overlay`, `prompt_fields_updates`, `task_context_updates`), `sp_budget_ttest` → `sp_budget_round`, `allowed_models` is gone, `accuracy` is nullable, `Sample.ground_truth` is `str | None`, and `inner_campaign_id` is now the cell's treatment. The content-addressed archive replays by `sample_id`, so nothing is re-paid.
- **`harbor` is its own extra**, out of `[all]`: Python ≥3.12 plus a container runtime, pinned `>=0.22,<0.23`. Harbor's provider key stays in Harbor's environment — no credential bridge.
- **CI now starts the app it ships.** The wheel smoke reached the API only through `app.openapi()`, so a 500 in a router or a dead static mount shipped green.
- **`mlflow` → `mlflow-skinny`, tornado 6.5.8.** Full mlflow's `cryptography<50` pin was the one thing holding us below the version that closes GHSA-g6cj-pr64-35w5. Both Dependabot highs clear.
- `pyproject.toml` → 0.8.14; `APP_VERSION` derives from it and `uv.lock` records it.

## [0.8.13] — 2026-09-02

> Compare is a surface you click: tick any campaigns, walk each genealogy, move a card onto any searchpoint on the way — one drill-in where there were four. Which cells a comparison rests on is yours to pick, and picking a set moves the `overlap` bars alone. Underneath, the δ ruler was being fit on absences read as zeros, so a θ means what it says again. 43 commits since `v0.8.12`.

### Added

- **Compare anything against anything.** Tick two campaigns and each gets a card on its own winner. Every card carries the dashboard's cladogram as a map: walk back through the rounds and click any searchpoint to move that card onto it, or add it beside the winner. Inner runs are channels too, at any depth.
- **What two searchpoints ARE, not just what they scored** — configurations lined up key by key, differing ones first, beside the parent chain that led to each.
- **A cell nobody measured is not a zero.** A coverage strip says which absence each blank is, and a channel on a different ruler or dataset is tagged rather than averaged in.
- **"What if we had scored it differently"** — put a branch on the chart twice, once as it ran and once under another formula or fewer samples, and read what changed: the winner, the round the two lineages part at, how much of the record survives.
- **`compact-archive {compact,restore,purge-cold}`** — what `/compact` does for a coding agent's context, this does for a finished run: it shrinks what the run left on disk, and shows you what it would touch before touching anything. What it keeps is what you would want back — every searchpoint's input, and everything that dataset's ruler re-grades from — so compacting rows another campaign replays from costs that campaign nothing. `restore` puts the rest back; `purge-cold` throws it away for good. Refused while any cycle can still append, and the same verb on all five ways in.

### Changed

- **An absent score was read as a wrong answer.** `objective` is a new field and it was read with a `0.0` default, so 63,808 of 68,526 live rows scored as misses. The δ ruler was fit on that matrix, which collapsed θ to logit-accuracy plus a constant. Absence raises now.
- **One δ scale per dataset, and no floor under the error.** Every L4 spawn used to fit its own scale from whatever the archive held when it started, so one cell re-run on byte-identical rows returned a θ spread of 0.760 — against a round-1 winning margin of 0.234. There is one scale per inner dataset now, pooled over every arm, anchored cold and extended warm. θ's standard error sat on a floor constant on top of that: dispersion computed to 0.006–0.052 across nine arms and clipped on 8 of 9, which left the exceedance probability a monotone map of the raw gap. The floor is gone.
- **No more winning by drawing well once.** A round's winner is the maximum over its arms, so it carries that round's largest noise draw, and replay serves its cached rows, so the inflation never washes out. Re-measured as the next round's parent, three winners of three fell −0.098, −0.095 and −0.365. The next round's bar subtracts that luck instead of inheriting it. The score itself is untouched, and elections that ran before the correction keep the bar they actually ran under.
- **A round is won on the cells every arm shares.** The headline reads `overlap_accuracy`. Raw accuracy rides whatever subset the acquisition bought and θ is the elected arm's own best draw, so neither one survives being compared across rounds.
- **A campaign starts when you say so.** A check-in that resolved cleanly used to mint and spawn the runner with no Start press, so the first sign of a launch was a round already scoring against real money. Every resolved draft now lands in review behind the button.
- **Picking a set of cells moves only the `overlap` bars.** Accuracy, θ and the composite stay on each candidate's own cells instead of vanishing, and a candidate that answered part of the set is blank rather than drawn short beside a full one.
- **The shared reading is `overlap` everywhere** — chart, terminal line, `log.md`, `review.md`, round document. It read "trajectory" on screen only, a word two other things already mean.

### Fixed

- **The terminal refused a backend it never talks to.** `new` and `resume` asked for `/status` unconditionally, but the `promptpotter` and `dspy` connectors run in-process with no wire, so `new promptpotter-self` worked only while an unrelated service happened to hold the port. All four ingresses run one preflight now. The origin gate gained an embedded channel in the same pass; a host program driving a run used to poll it until killed.
- **Every resume fell back to round 0.** The rebuild handed the derivation a flattened shape with no shared-cell key in it, so the lookup found nothing and gave up quietly. The projection both carriers go through now refuses a row that claims an `overlap` reading without the pair behind it.
- **Repair banked its work under an empty prompt.** It rebuilt the searchpoint from a field that strips the rendered prompt, so every hole it plugged reached the backend with no prompt and was filed under the hash of the empty string.

### Technical Details

- **43 commits since `v0.8.12`** (2026-08-24 → 2026-09-01): 14 refactors, 13 features, 9 fixes, 7 docs.
- **BREAKING — start clean.** `winner_trajectory` is `adopted_line`, `LineageNode.id` is `sp_hash` — the archive's own address, so a tree node names the rows it paid for. `sample_set_n` counts scoreable rows rather than rows held, and `ElectionRecord.parent_bias` is required, since a default would re-derive a bar the round never ran under. Round documents predating the fields are not read back; the content-addressed archive replays by `sample_id`, so nothing is re-paid.
- **The L4 instrument alarm moved to run time.** A hand-edited fingerprint held five values in six days and guarded nothing measurable: eight banked `promptpotter-self` campaigns carried eight distinct values, none ever replayed another's cells, and the pinned value matched none of them. `L4_FINGERPRINT_ROSTER` guards the opposite harm — a module dropping *out*, pooling two incomparable corpora under one id — and warns before the spend, with a count.
- `pyproject.toml` → 0.8.13; `APP_VERSION` derives from it and `uv.lock` records it.

## [0.8.12] — 2026-08-24

> Start and pause the optimizer from the chat itself, read what every account on the install spent beside what it produced, and compare any campaigns across datasets. 77 commits since `v0.8.11`.

### Added

- **Optimize while you use it, from the composer** — the chat's Tools row carries the run: one switch firing the same start/pause verb as the dashboard's play/pause. Pause finishes the sample in flight so its datapoint persists, and says so rather than looking hung.
- **A Compare tab** — pick any campaigns from any datasets and read them together as grouped bars, stacked bars, a line each, or a forest, over the cells every selected campaign measured. Roster, comparability, variance and power load with the tab; ranking is a press. Reachable from any campaign, not only from inside one member of the set.
- **Exact statistics on a small panel** — the Hodges-Lehmann shift, an exact Wilcoxon p and an exact interval, with the smallest p your cell count can reach and the cells a corrected verdict would need shown beside the verdict. A six-cell panel says what six cells can and cannot establish.
- **Every θ names the ruler it was read on.** A score is comparable to another only when both were read on the same scale. A cold ruler says so, and an unknown scale never renders as comparable.
- **Layered limits per account, not one counter.** A launch clears a rate limiter, a concurrent-cycles ceiling and a daily campaign count (UTC midnight reset) before it reaches money — then a spend ceiling metered in dollars **and** tokens, because a dollar cap goes blind on an unpriced model. It is admitted whole or refused rather than clamped into a run that halts halfway, holds that ceiling as a reservation so two launches cannot spend one remainder twice, and its spend is banked before any delete, so a ceiling cannot be re-earned by deleting what it was spent on. `set-budget` then `resume` continues a campaign halted on its ceiling.
- **What every account on the install spent, and what it produced** — costliest first, on the operator-admin channel ([ADR-0004](docs/decisions.md#0004--operator-admin-channels)). An account the report cannot read is named rather than dropped.
- **Prompt-cache reads are metered and priced** at the provider's cache tier, so a repeated prefix shows up as what it actually cost.
- **One address per view** — `#/c/<campaign>/<cycle>/<view>`. A reload, a shared link and the back button all land where you were, and `?at=` folds the whole page to one moment on the run's time ray.
- **A press that buys a group.** Where one round runs for hours, name how many campaigns launch together instead of arming a single round's worth; the arming is spent by exactly those.

### Changed

- **A round is won against the previous round's winner**, not the origin. Adoption is a strictly positive θ lift over that parent, and the elimination bar opens wide and tightens with depth, so a near-tie buys a few more cells before an arm is cut.
- **A sample id is re-derivable from the dataset's own name.** The row order that minted the ids is part of the dataset's identity, so an id points at the same question for the dataset's life, and a different ordering can exist only under a different name.

### Fixed

- **`reset` reaches the whole disk**, L4 sandboxes included. Each one banks its spend before its rows are taken, a sandbox that cannot be attributed to a tenant is kept and named, and `--dry-run` lists what it would take.
- **Absent is not zero**, from the sample tape to the heatmap: an errored row carries `ERR` and is withheld, never painted as a measured miss. `Best 0%` no longer stands in for a pass that has not scored yet.
- **Pause no longer takes the host down.** A shutdown announces itself on the admin channel and names any run it interrupted.
- **A check-in's own origin is measured** — an existing dataset no longer scores the first campaign's starting prompt under this campaign's identity.
- **Four findings from an audit of the published deployment** — the OIDC identity trust order and issuer pinning, stored XSS in the file viewer, a service that could rewrite its own checkout, and the admin bot sharing the app's secrets file.
- **The admin bot stops failing silently** — a gated message and a lost one no longer look the same, and a reply the transport refused leaves a trace.

### Technical Details

- **77 commits since `v0.8.11`** (2026-08-14 → 2026-08-24): 27 fixes, 19 features, 15 refactors, 9 docs, 5 chore, 2 perf.
- **BREAKING — start clean.** `composite_ci_*` is `mean_fitness_ci_*` and `matched_origin_*` is `matched_parent_*` across the served API, the generated TypeScript and the round document; existing round documents are not read back. The content-addressed measurement archive replays by `sample_id`, so nothing is re-paid.
- `pyproject.toml` → 0.8.12; `APP_VERSION` derives from it and `uv.lock` records it. **A release no longer voids a self-optimization corpus** — `APP_VERSION` left the L4 measurement identity, replaced by a digest over the four modules that actually decide a cell's number. All four changed this release, so banked `promptpotter-self` outer rows re-measure anyway; inner rows cache-serve.
- Backend unchanged since v0.8.10 — no new pairing.
- `python scripts/gate.py` runs every check CI runs in one invocation, on one declared parallelism budget, and names the slowest check in its verdict.

## [0.8.11] — 2026-08-14

> The release that makes `pip install promptpotter` real: the name is claimed, the wheel is less than half the size, a plain install is the engine rather than a web server, and publishing a GitHub Release is what puts it on the index. 42 commits since `v0.8.10`.

### Changed

- **The distribution is named `promptpotter`** — `promptpotter-optimizer` was never registered on any index. One word for the brand, the import, the CLI and the install.
- **The wheel is 1.6 MiB, not 3.5** — the dashboard's JavaScript source maps were 55% of every `pip install`, shipped because `stage_webapp` copied the deploy box's export wholesale. They exist so a live DevTools session on the deployed dashboard resolves a React error to a component and line, and a browser fetches one only when DevTools is open. The staging step strips them; the box reads `webapp/out` from a checkout and still has them.
- **The PyPI project page renders** — it is `README.md`, whose 2 logos and 50 doc links were relative and therefore 404 against `pypi.org`; they are absolute now. The sidebar gained Documentation / Changelog / Issues, and the classifiers say who this is for.
- **A telemetry event now has to reach a remote sink** — five mid-round events (candidate created / scored, round winner, L1 critique, layer applied) routed only to the local Langfuse-shape mirror, which nothing reads, restating what the ledger and `rounds/round_NNNN.json` already carried; each cost its writer a second emit at the same call site. They are gone, and the dispatch `match` they lived in is one routing table whose wholeness `ObservabilityBridge.__init__` now asserts — an `Event` with no row used to be dropped in silence.
- **`pip install promptpotter` is the engine, not a server** — the seven web/identity packages moved to a new `[api]` extra and `openpyxl` to `[excel]`, taking a plain install from 44 packages to 28. Reachability was measured, not argued: the CLI and `application/embedded_run.py` import to exactly the nine that remain. `[all]` folds both back in, so `.[all,dev]` and `deploy-linux/` are unchanged; serving the dashboard now means `promptpotter[api]`, and an `.xlsx` ingest without `[excel]` fails as an ingest error naming the extra.

### Added

- **PromptPotter is a DSPy optimizer** — `pip install promptpotter[dspy]`, then `PromptPotterOpt(...).compile(program, trainset=…)` returns a copy of the program with the winning prompt applied. An extra on the one distribution rather than a second package: after the Phase-A/B seams landed the adapter was ~300 lines, which does not carry its own CI and release matrix. Your metric is the scorer — its float rides an observation key the campaign formula reads, so no grading rule is restated on our side — and prompt *and* model settings evolve together, which is the half `with_instructions()` cannot reach. `acompile()` is the peer for a host that already has an event loop. [usage](docs/developer/dspy-optimizer.md) · [packaging boundary](docs/decisions.md#0006--embeddable-core-and-extras)
- **A campaign now emits an artifact, not just a report** (`cycles/{id}/export.json`) — the winning prompt by field name plus the provenance that makes its fitness readable: the formula the number was computed under, n, the lift and its interval, θ, the rows' own hash, the optimizer manifest, and an `artifact_version` a reader refuses on. `domain/export.py::parse_prompt_export` reads it back to a `PromptTemplate`. Reader contract: [`docs/developer/stable-api.md`](docs/developer/stable-api.md) § 5c.
- **Publishing a GitHub Release publishes to PyPI** (`.github/workflows/publish.yml`) — dashboard build, full `build_release.py`, a tag/version guard, then a wheel smoke outside any checkout that demands the dashboard CI's `--no-webapp` build cannot. Uploads over Trusted Publishing, so no credential is stored.

### Technical Details

- **42 commits since `v0.8.10`** (2026-08-08 → 2026-08-14): 18 fixes, 9 features, 8 refactors, 7 docs.
- `APP_VERSION` + `pyproject.toml` → 0.8.11. It rides the L4 measurement identity hash, so banked `promptpotter-self` outer rows re-measure; inner rows cache-serve.

## [0.8.10] — 2026-08-08

> Continued 0.8.x beta-hardening toward the 0.9.0 broad launch. 123 commits since `v0.8.8` <!-- 0.8.9 was an in-flight version bump with no release of its own; consolidated here -->. No paired backend release this cycle. Zero released-between and zero long-lived on-disk data, so contract and on-disk changes ship without compatibility shims — **start clean** (see BREAKING).

### The build, in order of completion

One shape dominates: a number, a verdict or a prompt **composed from more than one thing and published as one**. Each arc collapses another instance to a single owner.

- **One accuracy basis** *(Jul 27 – Aug 1)* — a published accuracy was a union of rows measured by *different* configurations: the sidebar read 57%→78% beside a best-candidate bar of 0.679. One basis now, and `hit`/`hits` are deleted — an unreachable ceiling made every surface hanging off them read zero on a graded scorer.
- **L4 gets one measurand** *(Jul 28 – Aug 1)* — outer fitness is what the inner search *kept*, not the arms it discarded. Four multiplicative factors over eight proxies were measured on the first complete 39-cell panel, disqualified, and replaced by **one linear term** whose effect *is* the mean logit lift. New `rank-optimizer-prompts` ranks optimizer-prompt edits against the unedited original at zero LLM calls.
- **The wheel is the product** *(Jul 30 – Aug 1)* — PromptPotter is a package, not a checkout: `REPO_ROOT` had resolved to `site-packages/` once installed. Three named roots replace it, a dataset's shipped definition splits from its fetched rows, and a third party registers a connector through an entry-point group without forking us.
- **Verdicts stop grading on holes** *(Aug 2 – 7)* — an unscoreable cell raised the denominator and never the numerator, so a hole flattered a candidate; the verdict's subject could be an arm the round had refused to crown. `replicate_survivors` is out and **`verify`** is in — more samples, never the same cell twice.
- **Resume, fork and repair grow a memory** *(Aug 3 – 8)* — a round fingerprints its optimizer packages and stamps the optimizer that ran it, resolved model included; a correction cuts at a candidate, not a round. The escalation fold was dead across 89 real L2 fires, so every resume had been re-spending a spent budget.
- **Metering** *(Aug 5 – 6)* — OpenRouter DeepSeek priced **1.6×** off DeepSeek's own first-party key; a silent deadline retry and a mis-ordered cache write each lost a paid call with every on-disk surface clean. Metering now precedes storing, and reasoning tokens are recorded on the success path.

- **The prompt budget — bounded where it is produced** *(Aug 6 – 7)* — our own design notes were shipping as prompt text: a Pydantic class docstring rides the response schema on every optimizer call, **2088 of `l1_generate`'s 3513 schema characters and 63% of `l2_context`'s**. Net **`l2_context` −31.5% of the call, `l1_generate` −10.4%**. Candidate prompts had been shipping the parent's fields twice on 26% of candidates. §0 now carries the general rule.
- **The dead air is at process start** *(Aug 6)* — a round is ~99% LLM latency, so the cost sits at process boundaries, which supervision pays over and over. The sample index persists its delta cursor instead of re-scoring the whole slice on every start: **7.15 s → 0.58 s**.
- **Two samples in flight, on a button** *(Aug 7)* — arm the scoring walk to hold two, **~1.4×**. Absorbed in walk order with the overshoot discarded, so a candidate's rows are identical at either depth and no campaign becomes babysat for using it. Browser-only, host-admin, one round per arming; no CLI verb, by design.
- **The self-optimization surface** *(Aug 7 – 8)* — a candidate bar says whether it was measured or replayed; ranking is served instead of rebuilt by two panes that disagreed about the same rows; the running node is served, so the canvas no longer goes dark for a whole optimizer call; the run is the last item in the chat thread.
- **One gate** *(Aug 8)* — `scripts/gate.py` runs every check CI runs in one invocation, re-execing into the locked environment. 80 s against 299 s serial; its first run caught a real red.

### Bug Fixes

- **A measurement is filed under the asker that paid for it** — three provenance bugs had been re-running measurements already banked, and none of them raised: the ids were merely wrong.
- Two dataset-name rules disagreed, so an upload that succeeded 400'd at mint; a bare `reset` addressed the pre-sign-in directory; the daily quota was keyed to the local day.
- CI: a 3.12 wheel venv against a `>=3.13` requirement, a stale OpenAPI snapshot, and four endpoints declared camelCase where the app serves snake_case.

### BREAKING Changes

- **Many, and none shimmed** — there is nothing released to be compatible with. The install layout, a dozen config keys, `hit`/`hits` and five verbs moved or went; `restamp --apply` migrates what can migrate.
- **Start clean.** Measurement identity now also hashes the response schemas, the renderers' own source and the inner benchmark's node configs, so banked self-optimization outer rows re-measure; inner rows cache-serve.
- **Same backend as 0.8.8** — runs against TermNorm v1.2.0; no new pairing.

### Technical Details

- **123 commits since `v0.8.8`** (2026-07-19 → 2026-08-08): 46 fixes, 28 refactors, 28 features, 14 docs, 3 chore, 2 perf, 1 test (+ one squashed sweep PR and merges).
- `APP_VERSION` + `pyproject.toml` → 0.8.10. 0.8.9 was an in-flight bump with no release of its own.
- See individual sections above for the full change set.

## [0.8.8] — 2026-07-19

> Continued 0.8.x beta-hardening toward the 0.9.0 broad launch. 292 commits since `v0.8.2` <!-- last published release was v0.8.2; 0.8.3–0.8.7 were internal version bumps with no separate notes, consolidated here -->. This is a **paired release** with the TermNorm backend (see BREAKING → Paired backend). Zero released-between and zero long-lived on-disk data, so on-disk and contract changes ship without compatibility shims — **start clean** (see BREAKING).

### The build, in order of completion

This release is a five-week arc, and the order the work landed *is* the story — each capability sat on the one before it. What follows walks that order rather than grouping by theme, so the shape of the release is legible: honest measurement first, then the loop that trusts it, then the recursion that optimizes the loop itself.

**Search hygiene + honest round verdicts** *(Jun 11–14)*
- **Search-space narrowing, per-node parameter locks, shape-aware prediction, origin identity** — the optimizer stops wandering dimensions a node can't move, holds a locked knob across resume/fork, and predicts in the shape the pipeline actually returns.
- **Round-health verdicts** — a source-stamped warning kind + context-aware round health; the webapp surfaces the **degraded-round verdict** and danger-tints the Stop button, so a round that got *worse* can't read as progress.

**Origin becomes a first-class halt-and-decide gate** *(Jun 16)*
- The **origin is a real baseline, gated.** Before round 1, the loop stops on the origin as a checkpoint: an interactive **rescore / proceed / abort** decision, offered identically across CLI, webapp, and chat. A broken floor **halts the run** instead of manufacturing illusory improvement off a bad reference. This is the change that made every later score trustworthy — you cannot compare candidates to an origin you never actually measured.
- **`candidate_library`** — the pipeline gains a node-typed *fourth* input alongside the prompt, params, and dataset; soft, so it informs the search without blocking a mint.

**Pluggable mechanisms + the evidence-starvation cascade** *(Jun 17–18)*
- **Pluggable campaign mechanism toggles** (sorting + early-abort), a `/lineage` conditional-`304` fast-path, a copy-to-clipboard icon on dashboard boxes.
- **Evidence-starvation detection (R-48).** A round that can't gather enough signal to decide anything is now *detected*, routed to L2 for a strategy change, and — if still starved — terminated with a backend-supplied reason rather than emitting a confident-looking non-result. Round-1 critique and `exploration_budget` are seeded so the very first round's escalation signals are real, not placeholders.

**The chat-first front door + one-source lineage** *(Jun 19–20)*
- **Chat is the front door.** The webapp root is now a live **activity stream** with in-thread loop control — skip a searchpoint, watch babysat provenance land, drive a remote run from the bar — fed by **cross-process SSE via a ledger tail** so a run launched in one process streams live into a browser attached to another, with a running composite updating in place.
- **Live lineage as one source, two slices** — the tree and the data view stop diverging; plus three M10 levers (trace link, ingest auto-skip, origin reuse).

**Durable check-in + security hardening** *(Jun 21)*
- **Disk-backed check-in survives restart.** The origin check-in is persisted, so a killed server resumes mid-resolution instead of re-asking. A clean check-in **auto-mints** — the review panel appears *only* when a real gap or resolver question remains — and resolver degradation is surfaced to the operator rather than swallowed. A consent gate plus path/session hardening closes the perimeter around it.

**Parameter locks, live focus, MECE storage** *(Jun 22–23)*
- **Per-node param locks persist across resume/fork**; a live **Focus chain** with comparable samples and mint timing; a slimmed per-cycle ledger writer.
- **MECE storage taxonomy.** Measurements relocate under a mutually-exclusive, collectively-exhaustive on-disk layout with a recycle-bin delete; the webapp renders storage as that one hierarchy with a Files-tab placement. *(The recycle bin was later dropped — an archived campaign stays in `campaigns/` behind `lifecycle_status`, so a campaign has one home; see `docs/operations/persistence-and-state.md` § Why this shape.)*

**The θ ruler — one comparable scoring axis** *(Jun 23–24)*
- **Every decision now reads Rasch ability θ, not subset accuracy.** This is the release's measurement backbone. A per-subset accuracy never compared across rounds — an easy sample set flattered a weak candidate. Round-winner election, promotion/elimination gates, and cross-cycle elevation all now compare on a **fixed-delta θ primitive**: the cross-round comparability ruler. Along the way: a **measurement-provenance grade** de-biases the archive (a cached score and a fresh one aren't weighed the same), θ is threaded onto the candidate read-models and shown **wherever a candidate is inspected**, a **θ-exact stall replay** unblocks `per_round_resubset`, and a fork seed can A/B a selection-policy knob, not just run limits. **Coherent θ measurement** ties it together — one δ ruler, resubset ON, an A/B engine — and the ruler **graduates 1PL→2PL where it wins on held-out data**. A config coupling/provenance map documents what each knob moves and what it clashes with.

**L4 — the recursion goes live** *(Jun 24 – Jul 1)*
- **PromptPotter optimizes its own optimizer prompts.** An **in-process execution seam** plus the **`llm_only` connector** let a cycle spawn inner cycles with no second server, so the outer loop runs PromptPotter *as its own target* and searches the L1/L2/L3 optimizer prompts that drive every campaign. **Inner-cycle recursion is live-validated end-to-end.** The outer optimizer prompts reach the inner cycle (slice 3b); a **read-only bridge** lets you follow inner loops from the webapp (with sidebar filter/resize); and a per-node prompt layout lets L4 **edit the inner nodes' information flow and rewards lean layouts** — the optimizer learns to hand its inner self a shorter, denser prompt.

**Outer-loop screening + the reaper** *(Jul 2–3)*
- Practical-equivalence elimination gate; an **evidence-driven outer loop** with measurement-identity coherence; screening geometry with a NO-OP noise-floor probe; an un-starved evidence channel + pre-mint baseline batch; a heartbeat-verified **staleness reaper** with one terminal-stamp seam; and an honest connector/pipeline/samples UI for L4 self-optimization.

**One paired-margin gate + the champion lifecycle** *(Jul 4)*
- **Selection collapses to one gate.** A single **paired-margin gate** replaces the PoBB dominance+equivalence pair, and **one deterministic shared round order** replaces the online CAT picker (deleted). On top of it: a **champion registry** (`champion refresh`) selects the winning optimizer prompt set, `champion apply` **graduates it into the distributable `_optimizer` config**, and a capability-gated **L4 Lab** (resource matrix, per-cell inner panel, Champion Console, blocked paired-outer verdict) lets a dev follow the recursion read-only. Outer fitness is **composed and delta-led** — an optimizer prompt is scored on the *lift* it produces on a fixed inner benchmark, not the inner run's raw accuracy.

**Bounded and cheap by default** *(Jul 5)*
- A `noise-floor` diagnostic verb with **composite-CI whiskers**, opt-in **successive-halving replication**, an opt-in **lives/hearts round budget**, and a deterministic inner optimizer with composite-CI on C0 — so a self-optimization run stays inside a small, predictable spend.

**The schema is the second prompt** *(Jul 8–9)*
- **A structured-output schema teaches the model as much as the prompt does.** The `llm_only` output schema is now treated as a *second prompt*: the field **description axis** is made reachable, honest, and taught, and both `schema_field_rename` and the output-schema description become **unlockable optimizer axes** on `l1_generate` (L2/L3 unlock them by forking; nested params became a declared mechanism). `evidence_grounding` is hoisted so a variant can't cite what it wasn't shown. The webapp serves `backend_type` so the sidebar stops guessing L4 from a name, hearts gain a denominator, and webapp commits are gated on `tsc` + `eslint`.

**Resolver proposals, archive perf, one candidates surface** *(Jul 10–13)*
- The resolver **hands the operator its proposals** instead of applying them silently; the measurement index **appends instead of rewriting itself** and the archive stops re-folding on every read (two perf passes); the MCTS loop is closed and the block library nothing was reading is reattached; the unusable fastest route is fixed by **changing the model, not the route**; and the what-if grid and lineage forest **fold into one candidates surface**.

**Three-tier access model + delegated capabilities (ADR-0005)** *(Jul 15)*
- **Team-ready access control.** A **three-tier access model** (host-admin kept first-class) with perimeter hardening; **ADR-0005 delegated principals + capability scoping** so a steer can be handed out narrowly and attenuated; an **origin allow-list** that gates who can fork the human model-steer, with an allow-list-aware steer warning and a canonical node-config render; the allow-list is authored from one source (setup checklist + live edit).

**One lineage tree + strict-by-default gates** *(Jul 16–17)*
- **Lineage is served as one tree** — `course → candidate → (course | sample)` — and a candidate is **named when it is minted**, not when its round closes (the separate `/lineage` route is retired; a fork is a candidate, not a course). New CI gates **ratchet `Any` params and guard NUL bytes**, and `StrictModel` is **`forbid`-by-default** with any lax model written down and counted.

**Final tuning for a distributable `promptpotter-self`** *(Jul 19)*
- **Dispatch shaping** feeds the outer generator inner-run narratives and earned reasoning blocks; a **model reasoning-token floor** is enforced at preflight; an **origin eval-budget** and a whole-inner-spec identity fingerprint land; the **`justlogic-d234`** inner instrument replaces the retired cuts. The θ-implied accuracy CI is served on the candidate bar, and the sidebar consolidates onto one hover-card primitive.

### Bug Fixes

- **`0` is a value, not an absence** — four read surfaces that silently dropped a real zero now carry it; symmetrically, an **absent** verdict/measurement is *excluded* (and bounds the run), never floored to `0`.
- **L1 grounding** — a variant could cite a panel it was never shown and still pass; the response schema never reached the provider. Both closed.
- **L4 inner instrument measured nothing while four surfaces reported it fine** — the instrument-degeneracy class is fixed; an optimizer prompt parse failure is now charged to the round, not to nobody.
- **The round document loses twelve fields** — the round file now carries a typed model; five operator-read numbers the server never actually said, and five engine decisions taken from the wrong field, corrected.
- **The dashboard stops overstating** — "best so far" no longer inflates past the evidence, and a single-source dashboard kills the two-state flicker between the live and persisted views.
- Web check-in crash; SSE shutdown + framing via `sse-starlette`; mint pipeline-config setup errors surface as `422`, not a raw `500`; connection loss stops impersonating a run phase and the navbar indicator stops vanishing; `dashboard.json` rewind parity.
- CI: deps pinned via `uv.lock`; `setup-uv` pinned to `v8.2.0`; prod installs the pinned lock graph.

### BREAKING Changes

- **Start clean — pre-0.8.8 measurements are not comparable.** Scoring decisions now read Rasch ability θ (not subset accuracy) and the on-disk cycle layout changed (session tier removed, `CycleLayout` owns layout, measurements relocated under the MECE taxonomy). By policy there are no compatibility shims: re-measure origins on a fresh workspace.
- **`CampaignConfig` field renames remain data migrations.** Both on-disk surfaces now persist the **delta from defaults** (a knob nobody set is absent, so renaming it is free); a knob the operator *did* set is still written down. `deploy-linux/update.sh` runs `promptpotter restamp --apply` on every deploy.
- **`CycleResult.n_rounds → n_l1_rounds`** (origin-exclusive count).
- **Elimination config** — PoBB `pobb_epsilon` + dominance/equivalence are replaced by one `margin_elimination` paired-gate knob. *(Never shipped under that name; `pobb_epsilon` is still the live knob, now beside `pobb_epsilon_floor`.)*
- **Paired backend.** 0.8.8 pairs with the TermNorm backend on the web-search `strategy` axis + the structured-output seam (`llm_only` returns `content=""` with a `content_empty:` advisory rather than substituting the reasoning trace). Paired with **TermNorm v1.2.0**.

### Technical Details

- **292 commits since `v0.8.2`** (2026-06-11 → 2026-07-19): 89 features, 82 fixes, 76 refactors, 23 docs, 5 chore, 2 perf, 1 build (+ merges).
- Sustained complexity-ledger reduction (`567`→`510`-range across the cycle): 34 re-export shims collapsed, four one-thing packages folded, a store `__init__` that manufactured import cycles removed, and repeated double-ownership sweeps (one owner per fact).
- `StrictModel` is `forbid`-by-default with `models_lax` counted; new CI gates ratchet `Any` params and guard NUL bytes; webapp commits gated on `tsc` + `eslint`.
- `APP_VERSION` + `pyproject.toml` → 0.8.8.
- See individual sections above for the full change set.

## [0.8.2] — 2026-06-11

> Continued 0.8.x beta-hardening toward the 0.9.0 broad launch. 24 commits since `v0.8.1`; no breaking changes. Deferred to later: BYO per-user keys, full state-sync, the Lane-C8 mask write-side, the live-gated `*_override → *_updates` rename, the cross-repo TermNorm `model` wire.

### Added

- **Scoring-divergence "mask" overlay (read-side).** A backend projection over stored measurements surfaces where an alternative scoring criterion would diverge — fold + verdict + serve + lineage-tree overlay, an abort verdict, What-If / fitness integration, and a row-derivable evaluators + "Lens" API. Read-side only; the write-side is deferred (Lane C8).
- **Campaign-from-origin.** Start a fresh campaign from a chosen prior origin: `origin_override` threads through the fresh-mint seam (`jobs/mint.py`), `OperatorForkOverride` collapsed into the one typed `CycleSeed`, and C0 lineage is data-driven from `origin_source`.
- **Machine-busy gate + capacity-1 run-admission seam** — atomic reserve, `409 machine_busy`, `/machine-status` banner.
- **New-Campaign origin reuse + a PoBB lock-in knob** in the webapp.
- **Sample-order trajectory ("Steps" view)** + per-candidate fixed-sample-set fitness recompute.
- **Two dev skills** — `potter-dev` (self-improving dev/investigation playbook) and `potter-debt-sweep` (daily five-lens code-hygiene sweep that ends in a PR; wired to a 05:30 CET cloud routine).

### Changed

- **Origin is a first-class round 0** — emitted through the standard `close_round` path like any round (label C0); the separate origin block is gone.
- **Optimizer LLM config is install-global, per-node** (`datasets/_optimizer/pipeline.json::nodes.*.config`), resolved through the normal overlay merge; the `OptimizerLLMConfig` / `campaign.json::optimizer_llm` knot is removed.
- **Webapp** — lineage made vertical + human-owned (view/data split); `LiveDashboardView` split; build modes split with pane code-splitting; emoji icon + card refresh.
- Model-selection knot gutted + dataset materialization unified; round/candidate payloads + resume-rewind errors typed.
- **List A polish** — state-sync, L3 deadline, login + value-prop copy.
- Docs — fixed `stable-api.md` Connector/SessionProtocol drift + stale CLAUDE.md line-cites + broken cross-refs; operator-facing `queries` → `samples` vocab.

### Fixed

- React #185 post-login render loop (de-referenced the unstable-dep cascade).

### Internal

- Code-hygiene sweep — removed dead code (`OptimizerAction` dup, `summarize_archive_runs`, `_refresh_identity`, `Sample` proxies, dead params) and hidden defaults (`sp_budget_ttest or 15`, `max_rounds or 999`, dead `or {}` guards); backlog reconciled.
- Test suites charter-named + import-time invariant guards.
- `APP_VERSION` + `pyproject.toml` → 0.8.2.

## [0.8.1] — 2026-06-06

> Beta-hardening release. `0.8.0` was an interim version bump with no changelog entry; this section covers everything since (29 commits: 8 feat, 14 refactor, 5 fix, docs).

### Highlights

- **Chat-first ingest, end to end.** Drop a file into chat → multi-format parse → dataset-bridge (name-collision UX + version-and-repoint Replace) → one-LLM-call origin check-in (provenance gate `unset|proposed|confirmed`, no hidden defaults, no literal-column requirement) → mint. CLI `new <file>` shares the same `ingest → commit` path.
- **Operator-steered fork (HITL).** Stop a run, pick a searchpoint, edit its full node config + prompt, reconcile spend/round limits, and fork-continue. Rides the existing `fork-cycle` verb (mint-then-launch); config-on-node consolidated the old ConfigMenu into `BackendNodeDetail`.
- **One error envelope, one mint seam.** Every API error serializes to the flat `{error, message, details?}` the OpenAPI spec declares (typed `PotterError` taxonomy; ~92 `raise HTTPException` removed; one `@app.exception_handler`). Fresh-mint logic collapsed to a single `application/jobs/mint.py` seam shared by CLI + web.
- **`ScoredCandidate` is the round-file shape.** A frozen Pydantic model whose `model_dump`/`model_validate` *are* the wire format (the hand-rolled `to_dict` is gone); `ci_lo`/`ci_hi` are computed fields, collapsing three Wilson-CI sites to one.

### Added

- Operator-steered fork: backend + read-side plumbing, webapp steer flow, live connection monitoring.
- Unified lineage cladogram — fork tree + intra-loop candidate tree in one expand/collapse view; a no-edit fork inherits the branch-point accuracy as C0 (skips a nondeterministic re-score).
- Connector `execution` mode declaration (`remote_http | in_process`) — the L4 self-recursion seam.
- Project-agnostic Linux deploy kit + one-command update (`deploy-linux/`).

### Changed

- Webapp reshaped to a claude.ai-style surface served at the domain root: RESTful API paths, de-underscored routers, 3-tier component layout (surfaces / chrome / dashboard regions), mobile polish, frontend-hardening alpha gate + auth-aware surface.
- Run-state is owned, typed live-state on `dashboard.json::run_phase`; quotas surface `429`.
- Clock + I/O writes routed through enforced seams; the typed-View persistence roundtrip collapsed (producer emits the view, Pydantic serializes it — nothing to reconstruct); backend + webapp de-duplicated.
- Docs: forward specs consolidated into one `roadmap.md` (per-milestone specs + the `archive/` dir removed — git log is the history); `code-debt-cleanup.md` trimmed to open items only.

### Fixed

- Security: CORS default closed, upload stream-cap, dependency CVE floors (serving path CVE-clean).
- Webapp: closed rounds route to the historical source (kills the in-flight 404 + degraded inspector); derived-origin drafts mint a canonical dataset instead of cloning per-slug.
- `llm_ranking` re-enabled now that the backend validates structured output.

### Internal

- `APP_VERSION` + `pyproject.toml` → 0.8.1.

## [0.7.0] — 2026-05-26

> Note: existing entries below predate M9. Headline M10 beta-hosting (OIDC + lifecycle + quotas + browser start surface), Stage-1 identity foundation, M12 control-plane (ADR-0001/0002/0003), webapp Next.js port, and the mypy-strict-default migration are not enumerated here — see the v0.7.0 GitHub release notes for the headline summary.

### Added — Routed Dispatch arc
- Typed `dispatch_hub.SIGNALS` (`dict[str, _Signal]` with `name`/`kind`/`render`/`doc`); load-time `validate_template` raises on unknown `{{slot}}` names. *(Now `INJECTIONS: dict[str, _Injection]`; the `doc` field is gone — five fields, per `dispatch/bundle.py`.)*
- New `axis_memory` signal — `cycle.axes.digest()` flows into L1, L2, L3 prompts.
- Cadence rules engine (`application/optimization/cadence/{rules,evaluator}.py`); `EscalationState.observe_round` delegates to `evaluate_round(SignalInputs)` over `DEFAULT_ROUND_RULES`. Opt-in `l2_axis_yield_drought` rule via `campaign.json::optimization.escalate_on_yield_drought`.
- `domain/decision_trace.py` — frozen Pydantic `DecisionTrace` (extra-forbid, JSON-roundtrip-stable). PoBB writes traces at promote/eliminate decision points → `RoundResult.decision_traces`; surfaced to `l1_critique` via the new `decision_trace_summary` signal.
- New `SignalsProjection` (`infrastructure/projections/signals.py`) appends `cadence/rule_fired` PhaseRecords to `.runtime/signals.jsonl`; `LiveDashboardProjection` mirrors firings into `dashboard.json::recent_rules` (rolling 8) + `current_signals` (latest per layer); webapp gains `SignalsPanel.tsx` (chronological readout) + `StuckDiagnosis.tsx` (per-layer verdict from latest `signal_inputs`). *(This whole surface was later retired — there is no `signals.jsonl`, `recent_rules` or `current_signals`. Escalation firings ride the ledger as `PhaseRecord(phase="escalation", event="rule_fired")`.)*

### Changed
- Replaced Wilcoxon+Holm sequential elimination with Bayesian Posterior-of-Being-Best (PoBB)
  population-aware stopping. New `OptimizationConfig.pobb_epsilon` (default 0.05) replaces
  `elimination_alpha`. PoBB uses joint Normal-CLT posterior over candidate accuracy means;
  per-query Monte Carlo argmax computes each candidate's `P(round-best)`; stop when below ε.
- Consolidated `ScoringSetConfig` + `HardSampleSorterConfig` into one `ExplorationConfig`.
- Trimmed redundant Rasch refit: `hard_sample_sorter` now reuses the round-end posterior
  cached on `Cycle.last_rasch_posterior` instead of refitting at finalize.
- Per-query P(best) snapshot stream: new `streams/round_NNNN_p_best.jsonl` (append-only),
  surfaced on `dashboard.json::current_round.candidates[].p_best` + `current_round.p_best_top`,
  in CLI/notebook live display, and as ASCII sparklines in `log.md` round digests.
- New `PoBBStreamProjection` (subscribes to the per-cycle ledger, writes JSONL).
- Modernized all type hints to PEP 604 (`X | None`, `list[str]`, `dict[K, V]`) across 12 files
- Replaced `print()` with `logger.warning()` in evaluators
- Fixed all 12 ruff lint errors (E501 line length, E402 import order)
- Added project metadata to `pyproject.toml` (license, authors, keywords, classifiers, URLs)
- Standardized `api/services/stores/` facade pattern in `ProjectStore`
- Refactored grid search and API router conventions

## Pre-0.7.0

0.6.0 and below described the pre-M9 architecture — `api/services/`, `ProjectStore`,
`PromptState`, `_campaign_lib.py` — none of which survives, and 0.7.0's note above already
sent readers past them. `git log v0.1.0..v0.7.0` has them; the GitHub release notes have the
headline summary.
