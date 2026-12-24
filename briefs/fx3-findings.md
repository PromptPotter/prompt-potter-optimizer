Findings of fresh readers of the last nine chains, each tried again by a second agent that set out to refute it. Numbers are theirs. "The change", "base" and "before" mean the chain they read and what it stood on; all nine are joined in your base. Here: a campaign's answer, a start and its ask, the terminal.

## 20. [important] Whoever presses "Grade on held-out rows" in a campaign's answer while the backend fails reads "Graded on held-out rows", though nothing was graded, and the button is gone.

Served half: a script on the jw1 tree, a two-root comparison whose second root's held-out selection pass meets a dead backend. The answer is `needs_bench` and offers `held-out`. Pressed over REST while the backend still refuses, it answers HTTP 200 with state pass_stopped, scored 0 of 10, can_run true, and stop "HTTP 500 SERVER :: offline: the backend is down". The answer read again is still `needs_bench` and offers the identical press. A second press does the same.

Drawn half: I rendered the real CampaignAnswerSaid on those served bodies ( a script). Under "Not comparable yet: capo has no bench reading" stands "Graded on held-out rows", with no button. `useCommand.run` calls its third argument on any 2xx, and the React key does not change.

Two limits. The missing button is older: the base renders "Started grading on held-out rows" and no button either, so only the false word is jw1's. And the sentence directly above contradicts it, while the Leader's own button (`BenchGradeAction`) claims nothing.

Once the backend answers again, the same press grades 10 of 10, the answer turns to its verdict and the act is gone. No data or money is lost. I keep important because the change itself adds a false claim of success on the product's main answer.

**Root:** `webapp/components/searchpoint/HeadToHeadVerdict.tsx::GradeAct` should keep no outcome of its own: drop the `graded` flag. After a real grade the re-read answer no longer offers the press and the act unmounts, so once the answer is read again the flag shows only where it is false. Say "Grading on held-out rows…" while the command is pending, then show the button again wherever the answer still offers it.

Why the pass read nothing already has served words, `domain/bench.py::bench_said`: the terminal's `held-out` prints them and each comparison row carries them.

Refusing an unread pass in `application/commands/measuring.py::grade_line_bench`, as `verify` does, would not be enough alone: a paused pass also answers unread with a 2xx.

## 33. [minor] Whoever sets a target prompt at `new FILE --set` the way the last release required (as a JSON string) now pays for a run on another prompt, quotes and a literal \n included, without a word.

Rebuilt on v0.9.2, on the state before the change and on the change (a script, f1a92.py, f1b.py, f1c.py). The two older trees refuse the bare prompt text and unquote the JSON string; the change takes the bare text and keeps a quoted one whole: the run exits 0 and the archived origin prompt opens with a quote and holds a backslash-n. `config.evaluator.fitness="..."`, taken before the change, is refused with "the text part(s) ['fitness'] are no role's part". Minor: the change is the repo's one rule for typed text (`layer_fold.py::wire_value`, a text field keeps the word; raw_task_description and column_query kept their quotes in all three trees), no document, help or printed line of v0.9.2 spells `--set origin_prompts...`, and config.evaluator did not exist there. The proposed unquoting would be a second reading of one shape.

**Root:** `CHANGELOG.md`: a breaking line saying that a prompt field and an evaluator part at `--set` are typed bare, as every text field is, and that a JSON string now keeps its quotes. `path_patch.py::_laid` stays.

## 34. [important] Whoever verifies a candidate of a finished comparison loses its verdict, which says that the graded root is "Ungraded".

a script and f2c.py on both trees. While a verify of a potter candidate runs, while graded potter is resumed, and while a fork of gepa runs, the change answers verdict null, "No verdict yet: a root of this campaign has no bench headline ... Ungraded: potter" (gepa for the fork), with both rows still graded; before the change the verdict stays true in all three. `waited` adds `roots.in_flight`: every standing root any run or pass holds. No rule asks a graded root to wait, and the brief rules that a verdict stands over the roots that were graded. The sentence is false for as long as that run lasts.

**Root:** `evidence/head_to_head.py::head_to_head`: a verdict waits for each root with no bench headline (`pending`, the opening ones, a running one never graded), never for one whose row is graded. Not `pending` and `opening` alone, as proposed: a read of two roots beside a third still running would then give a verdict, which the change rightly withholds (levi in f3.py). Tried on my copy (work/v/askfix): f2.py, f2c.py and f3.py read right.

## 35. [important] Whoever takes a still running root out of a campaign loses the verdict of the roots that stay, until that run ends.

a script on both trees: capo and gepa graded, levi running; `edit-campaign` takes levi out, ['capo','gepa'] stand, and the change still answers verdict null "Ungraded: levi" and "Not comparable yet: levi is starting" until levi's run ends. Before the change verdict and answer stand at once. `unminted_roots` files every job in flight as opening, one that holds a cycle too, and drops it only while its root still stands in the campaign.

**Root:** `command_reading.py::unminted_roots`: a job is opening only until its root's first membership line (`CampaignRootRecord`) is filed; from then on the root stands or has left. Not `job.hop is None` alone, as proposed: `mint.py::_minted` lands the job before it files that line, so for that moment the root would be read nowhere. On my copy the verdict and the answer are back at once.

## 36. [important] A Python host that adds one more root on its own rows to a comparison it graded on those rows is refused.

a script, on a host's own rows: potter and capo run in one act; gepa alone on the same rows into the same campaign ran before the change and is now refused, "root_off_bench_set: gepa is graded apart from potter ... on instrument_id, dataset_hash, bench_rows", 0 jobs. The reason is false: its job would have read the host's rows. Two more roots at once are refused the same way on both trees, so the hole is older and the change takes the one case that worked. It rides b9abf92bc, which is on wip/jh1 only, and `run_roots` is in no release (absent from v0.9.2).

**Root:** `commands/launching.py::mint_campaign`: its ask opens the source its act opens (`_mint_act`), the host's `program` and `rows` included, for one root and for several; they ride the call the host files, not `job_act` alone.

## 37. [important] One refused flag on `new FILE` drops the task typed beside it, and the line printed to go on with starts the paid turn without it.

a script: `new rows.csv --config camp.yaml (optimizer nosuch) --task-text ... --set config.run_seed=7 --max-rounds 2` is refused with "The refused edit is not on the check-in: state it again, corrected." and prints `new --draft d_... --max-rounds 2`; the draft holds neither the task nor the seed, and no word says so. Followed with the corrected file, the turn was paid, its request did not hold the typed task, and its guess was laid. `--set column_query=txt` beside `--task-text` does the same. Before the change --config and --task-text were dropped whole; this is what the brief's items 1 and 2 leave open. CHANGELOG 187 is untrue for the unknown optimizer, refused only after the ingest (an unknown header cannot be known sooner).

**Root:** `presentation/cli/commands/launch.py::_checkin`: the typed edits are laid whole or not at all, and the line to go on with (`_draft_kept`) spells every edit the check-in does not hold, not the start's flags alone.

## 38. [important] Whoever joins the two chains by taking jd1's speller makes `evidence` and `edit-campaign` crash beside a refused or paused root.

On a copy of jh1 with jd1's patch laid: 3 of its 4 hunks in head_to_head.py fail, so whoever joins must choose. With jd1's `return start_command(press)` (work/v/joined-jd1, f6.py) `evidence` and `edit-campaign` both raise: AssertionError "a definition file's block is spelled by its file alone" beside a root refused on a stated declaration, AttributeError "'StartRunPayload' object has no attribute 'roots'" beside a paused one. With jh1's body (work/v/joined) both read right, once the `JsonValue` import that jd1's first hunk removes is put back; but one press then has two spellings (f6b.py: `--set config.optimization.budget.usd=0.5` and `--max-usd 0.5`), and jd1's report of one speller is untrue. Neither tree is broken alone and the conflict is loud; it is important because jd1's report says its speller already serves the campaign's answer, so its side is the likely choice, and then every campaign holding a paused root fails to read.

**Root:** `application/path_patch.py::start_command` takes every start an answer offers (a mint on a stated declaration as `--config FILE`, a check-in, a resume); `head_to_head.py::_typed` keeps the held-out pass alone.

## 39. [important] Every evidence read of a comparison with one refused root plans that root's whole start again, so each read costs 3 to 10 times the CPU for as long as the refusal stands.

a script, CPU a read, change against before: 200 rows 0.83-0.91 s against 0.41-0.53 (twice), 3,000 rows 2.2-2.6 s against 0.5-0.6 (4 to 5 times), one `start_preview` a read holding the difference; 10,000 rows not rerun. The title is too wide: unmoved logs are answered unbuilt, and the browser asks again only while a measured cycle is live. It is important for what the same call also does. Each read now asks the backend's /pipeline (f7b.py: one a read, none before), yet the evidence read is validated by its logs alone, where `read_params.py` says a read the network moves too is framed `hashed`. f7c.py: backend dead, "Its start is refused: ... not reachable. Start the backend and try again", no button; backend back, the same reader is answered "unchanged" and keeps those words, while a fresh reader gets the command and its button under the same validator. Before the change only an answer short of held-out rows planned a start here; now every refused root does.

**Root:** `evidence/head_to_head.py::_priced` plans no start inside a read framed by its logs: the answer serves the press, and its price and refusal are the `start-preview` read's (framed `hashed`), asked where the press is shown. A plan held per store version, as proposed, would freeze the backend's word the same way.

## 40. [minor] A browser user who compares roots from an upload gets no command for the root that was refused, only "draft … not found".

a script, and f8b.py on a true upload: capo refused at its mint; gepa, the act's last root, minted and took the draft: "Its start is refused: draft 'd_...' not found.", no command and no button, at every door. Where the refused root is the last one asked, the draft stands and both work. Before the change the refused root was not named at all; the brief's item 2 asks for the command. Minor: the reason is said, nothing false or paid follows, and there is a way by hand, which I ran: the dataset the upload became opened as a check-in, capo named into the same campaign (a field of RootsEditor.tsx), gave a controlled verdict.

**Root:** `evidence/head_to_head.py::_asked_again`: a check-in's root whose draft a sibling's mint took is asked as a mint on the dataset that draft became, under that sibling's declaration.

## 41. [minor] A preview of several roots, or of a dataset by name, prices a start that its own Start refuses for want of a key.

a script, no key held, six forms typed at the real main(): a dataset by name with two roots, one or none, and a check-in with two roots or one, are priced ("It costs at most $12.85", "$5.00", exit 0) where the same line without --preview is refused `no_api_key`. Only the check-in naming no root is refused in its preview; before the change that one was priced too, so the change closed one form of six where the brief asks one path for both. Nothing is paid.

**Root:** `commands/launching.py`: one def turns a plan into its `LaunchAsk` and answers its money refusal, as `fork_refusal` does for a fork. `_together` builds that ask inline and `start_preview` never does; both take the def, and so does `_mint_ask` (finding 12).

## 42. [minor] While any root is queued the answer does not say that a sibling is paused, and over a lone root that never finished it only invites another one.

a script: capo paused while gepa and levi wait, then while gepa runs: the answer names only those two and offers nothing; once levi is withdrawn it says capo is paused and offers its resume. f10b.py: a campaign's one root, paused: "h2h: one root. Add another to compare.", no act, the same on both trees. `_standing_fold` returns on `roots.opening` before it reads a standing root, and on a lone root before `unended`. Minor: nothing said is false, the row beside it shows the pause, the first half ends with the queue, and before the change a paused root was never named.

**Root:** `evidence/head_to_head.py::_standing_fold`: the resume of each unended standing root is folded first and stands beside whatever state follows, the waiting and the lone-root ones included.

## 43. [minor] Whoever starts a file that is refused past its ask is not told which paid check-in was kept.

a script and f11b.py: 15 rows under levi, and a backend that dies after the ask. The start is refused in its job and the terminal prints the refusal alone, while the check-in stands on disk, its turn paid. The same line with --preview or --root a names the check-in, its cost and how to go on. The same before the change. `cmd_new` calls `_watch` outside `_checkin`'s try.

**Root:** `presentation/cli/commands/launch.py::interrupted_lines`, which already reads off the job that nothing was started and which check-in is kept, is reached by a refusal in `_watch` too, as `_watch_all` reaches it. Planning at the ask, as proposed, closes levi's case and not the dead backend's.

## 44. [minor] A lone root that no key pays for passes its ask, leaves a job, and marks its campaign as holding a root that was never minted.

a script, no key held: levi alone into a finished h2h is accepted at the ask, its job is refused `no_api_key` and stays on file, and the campaign reads "Never minted, so read in none of it: levi (no_api_key)". Two roots at once are refused at the ask. The same before the change, where it also took the verdict away; the brief asks that such a root be refused at the ask and leave no job and no mark. A start naming no root is accepted the same way. Minor: nothing is paid, the verdict stands and the reason is said.

**Root:** `commands/launching.py::_mint_ask` builds the `LaunchAsk` that `mint_campaign` and `start_preview` throw away (`served, _ =`); it puts it to `launch_refusal` itself. On my copy the lone root and the rootless start are then refused at the ask with 0 jobs. Sending the lone root through `_together`, as proposed, misses the rootless start.

## 45. [minor] A root that ran elsewhere and joins under a refused root's name is called "never minted" beside its own graded lines.

a script: capo refused in h2h, then started elsewhere and joined as capo: "h2h: capo over gepa ..." beside "Root capo was never minted ... Its start is refused: capo of h2h is root justlogic.d234__... already", and the verdict line says "Never minted, so read in none of it: capo". The other way: gepa renamed, a new root asked as gepa and refused at its mint, is named nowhere. Before the change both were misread alike and it cost more: the verdict was withheld. Minor: the graded lines are right.

**Root:** `command_reading.py::unminted_roots`: a label a root bears in the campaign now is minted, and for a label none bears its newest ask's job decides; what older jobs under that label minted is not asked. On my copy both cases read right.

## 46. [minor] On a large upload the check-in page's Start stays grey several times longer after every edit, because its price now loads the file three times.

a script, CPU a preview naming no root, change against before: 500 rows 0.5 s against 0.1, 2,000 rows 1.3-1.5 against 0.3-0.5, 10,000 rows 5.0-5.7 against 1.3-1.7; the profile shows `loaders.py::load` three times against once. With one root named it cost as much before. That Start is grey meanwhile I read and did not see (IngestConversation.tsx: disabled while `press` is null). The brief's item 4 asked for this plan; reading one file three times is what it need not cost.

**Root:** `initialization/mint.py::open_source`: a check-in's source opens on the resolution and bank `_checkin_served` already read, handed on beside `served`, so a preview and a Start cut the bank once.

## 47. [minor] A refused root that was asked with a look-ahead is offered again without it, and nothing says so.

a script: gepa alone asked with a look-ahead of 4 cells, 2 abreast, and refused at its mint: neither the command nor the button's press holds it (look-ahead None), and no line says so. `_asked_again` drops it (`exclude={"lookahead"}`); an act of several roots can hold none, so the exclusion only ever changes a lone root's ask. New with the change, which offers the re-ask. Minor: it sets how many calls go out at once, and the run can still be pressed.

**Root:** `evidence/head_to_head.py::_asked_again` keeps the filed look-ahead; the one speller of finding 6 types it, as jd1's `start_command` already does.

## 48. [minor] A paused root's resume is priced at its campaign's whole cap, the part already spent included.

a script: two runs with a $0.20 cap each, joined and paused after $0.0704 and $0.1189: both resumes read "It costs at most $0.200.", then ended on spend_budget having bought $0.09 and $0.08. `_priced` hands `capped_cost` the campaign's whole budget (`next_launch_budget`). The bound holds, so it is loose and not false, and it meets only runs joined afterwards: a root started as a comparison reads "Unpriced". New with the change, which offers the resume.

**Root:** `evidence/head_to_head.py::_priced`: a resume is priced at its campaign's ceiling less what the ceiling's meter has counted, the measure its admission takes (`domain/money_admit.py::CampaignShare.spent`).

## 49. [minor] The changelog tells people who pressed Ctrl+C on `new` that `resume` had nothing to resume, where it went on with their earlier campaign and paid for it.

Read, not typed. In v0.9.2 a Ctrl+C on `new` prints "Paused ... Completed work is saved." and `resume`; `cmd_resume` with no name goes through `cycle_addressing.py::cycle_target` to `launched(stores)`, the newest launch that holds a cycle, so the campaign before, and starts it. Only an account with no earlier run is refused. The brief's item 5 says the same, that it "goes on with the campaign before, and pays for it". CHANGELOG 188 says `resume` "had nothing to resume".

**Root:** `CHANGELOG.md` line 188: `resume` went on with the campaign before, where there was one, and billed it.

## 50. [minor] A maintainer of `head_to_head.py` meets `campaign_read` and `_campaign_read` in one module, two readings of a campaign that answer different things.

head_to_head.py:11 imports `campaign_read` (answers `CampaignRoots`) and :479 defines `_campaign_read` (answers `ReadCampaign`, the record the graded rows are read under); the module calls both. `_campaign_read` stood before, the change brought its near twin. Root CLAUDE.md: "Names are distinct and self-describing. Grep for collisions". No user meets it.

**Root:** `command_reading.py::campaign_read` takes the name of what it reads, the campaign's roots (as `CampaignRoots` does), with its callers and its row in `evidence/CLAUDE.md` in the same commit.
