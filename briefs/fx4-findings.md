Findings of fresh readers of the last nine chains, each tried again by a second agent that set out to refute it. Numbers are theirs. "The change", "base" and "before" mean the chain they read and what it stood on; all nine are joined in your base. Here: what the lists, the round's tables and the forms say.

## 18. [blocks_release] Whoever deletes one campaign with "Keep its results" can afterwards run no comparison and get no held-out grade in that account, on any dataset, until that campaign is deleted whole from a terminal.

Rebuilt offline on my own homes a script

Comparison (f1.py): I deleted a campaign over REST with keep_results on, then ran potter + capo. Both roots end `crashed` with 0 rounds closed and 24 cells filed each; 13 cells were really sent. The error is "it holds no bank partition, which its mint appends". The campaign's answer then offers two more paid starts. Control, with the campaign deleted whole: both roots end rounds_budget and a verdict is served.

Held-out (f1b.py): a default run finishes. Its first held-out press sends 10 cells and answers 409 ledger_unreadable; presses 2 and 3 answer 409 and send nothing more.

Other readers: evidence by dataset answers 409 (f1c.py). `refuse_origin_as_resolved` raises where the kept campaign is the account's only one (f1d.py).

Way out: a second delete without keep_results, filed over REST, answers 202, and the next press grades 10 of 10. So any door that files that command works, not only a terminal. The web app has none: only sidebar rows mount CampaignMenu, and they never list a kept campaign (read, not driven).

"On any dataset" rests on the lines: bench/line.py::_pair_origins asks `drawn_partition` of every campaign of the account before it compares instrument or rows. I ran it on one dataset.

Origin: not wk1. Its diff leaves line.py alone, and the base tree crashes the same way (f1_kept_two.py). It is new since the release: the same script on the v0.9.2 tree ends rounds_budget with 2 rounds closed. 19f1e3acf moved the draw read ahead of `line_passes`. v0.9.2 was not whole either: its listing already answered 409 beside a kept campaign.

The switch is off by default. I still keep blocks_release: one documented press stops the account's comparisons after cells are paid, with no way out in the web app.

**Root:** `promptpotter/infrastructure/store/campaign_store.py::CampaignStore.list_campaigns` ("the campaigns a reader folds over") hands out no `deleted` campaign: its ledger is gone, so nothing can fold it. `_pair_origins`, `campaigns_on_dataset`, `refuse_origin_as_resolved` and `optimizer_round_price` then need no change, and the filter inside `CampaignStore.roots` goes. `storage_report.py::workspace_storage`, which counts the kept bytes, reads `walk_campaigns` instead.

Two places this does not reach. `earned_blocks.py::CampaignSurvey` walks `walk_campaigns(lifecycle="all")` itself and should drop deleted ones too (by the lines; I saw no symptom). And the listing still names kept campaigns, so the catch wk1 widened in `hierarchy_listing.py::campaign_entry` does not simply go, as the report says: it stays unless the listing asks no bench of a deleted campaign.

## 19. [important] Whoever opens a round's step table or a round's file is shown cells that other rounds measured, under that round's name and in its mean.

f2_make.py and f2_read.py in a script: one potter run of three rounds, the same home read by both trees over REST, beside the ledger's own `sample_scored` rows per round.

Round 2 filed 50 cells: C2.1 6, C2.2 12, C2.3 12, and leader C1.1 read again on 20.
- Step table, base: 30 cells at 27 %. wk1: 70 cells at 61 %, with a C1.1 group of 40, of which 20 were measured by other rounds. No tab of the step names C1.1.
- Round 1 goes from 66 cells at 83 % to 100 at 63 %; round 3 from 26 at 65 % to 66 at 79 %.
- Round 2's file: the header says n 20 at 85 %, the table under it holds 40 graded cells at 88 %. The base showed 0 samples there, the fault the brief asked about.

CAPO run: round 2 filed 55 cells. The base showed 15 at 27 %, wk1 shows 110 at 82 %.

`MeasurementsPane` prints the count and the mean in its visible summary line.

What speaks against it: the base was wrong too. It left the re-read leader out, and round 1's table already held 6 foreign cells. The foreign group's header does carry its own round (C1.1, round 1), and wk1 reworded `DatasetCellsInput.round` on purpose. The count and mean still stand under a round that did not measure them, on ordinary runs. It is a read surface: nothing is decided or paid on it.

**Root:** `promptpotter/application/views/measurement_log.py::_cycle_cells`. It fills each column from `LineCells.sheet(individual)`, that individual's cells over the whole line, so no later filter can know which round measured a cell. Asked for a round, it should take that round's own filed rows. The closed round already holds them (`domain/round.py::Round.rows`, off `closed_rounds`, which `_leaderboard_page` already reads); an open round's stand on its standing arms.

The table then matches the header's n by construction, `rounds_of` and the page's `rounds` field go, and `DatasetCellsInput.round` says "Keep only this round's cells" again. Tagging every cell with a set of rounds would record the same fact twice. That `Round.rows` holds the re-read leader is by the lines (`reference_rows` reads it there), not run.

## 21. [minor] Whoever reads the never / partly / always hit counts gets every candidate's cells pooled again, against a rule v0.9.2 shipped and the offline world and its document still state.

f4_make.py in a script, with the shipped `sp_budget_origin: 40`, one home read by both trees.

- `spread_reads_the_selection` finds 20 and 13 rows only C0 measured at the first two elections it reads. Counted as never hit: base 0 and 0, wk1 15 and 10.
- The finished run's never / partly / always counts go from 7 / 0 / 53 to 2 / 49 / 9, with 60 of 80 rows measured in both trees.

The rule came with 9cfa780fa, which is in v0.9.2 and closed a debt row naming exactly this pooling as the fault. `scripts/offline_run.py:1636` and `docs/developer/offline-run.md:72` still state it. wk1's commit says the counts read the leader's column alone, but not that this was a shipped rule it undoes. No test asserts the rule; none did on the base or in v0.9.2 either.

On wk1's side: the rows drawn beside the counts in HardSamplesPreview carry pooled means, and `domain/cell_rows.py` words `partly` as a sample some candidates hit and others missed. So pooling is defensible. The fault is two rules standing at once.

Not reproduced: the report's 52 against 80 measured rows; my homes give the same measured count in both trees. The lines do allow it, since `measured_samples` is counted off the spread.

**Root:** One rule, owned by `promptpotter/application/views/measurement_log.py::measurement_log`.

I would keep pooling, since it matches the means beside it and the wording of `HitSpread`. Then delete `scripts/offline_run.py::spread_reads_the_selection`, the `spread` field it writes into read.json (no test reads it), and the clause in `docs/developer/offline-run.md`.

If the selection's rule is to stand instead, `measured_samples` must stop being `len(samples)` less the spread's `unmeasured` count. That coupling is why each rule broke the other's number.

## 22. [minor] An account whose only campaign was deleted with its results kept is told that every campaign is archived, and the Archived filter then says there is none.

f5.py and web/tests/sidebar.test.tsx in a script I deleted the account's one campaign over REST with its results kept, took the listing the wk1 server then answered (200, one entry, lifecycle `deleted`), and drew it with the real SidebarContent.
- Active says "No active campaign here. Every campaign is archived. Pick Archived in the filter above to see them."
- Archived says "No archived campaigns".

One sub-claim is false: the base did not show "No campaigns yet" to this account. On the same home its listing answers 409 ledger_unreadable, and the sidebar prints that fault. So wk1 made this account readable and then words it wrongly.

It needs an account with nothing but kept or archived campaigns, at least one of them kept, and it costs nothing but a wrong pointer.

**Root:** The condition in `webapp/components/shell/sidebar/SidebarContent.tsx` takes any listed entry for an archived one (`entries.length > 0`). It should ask the rule the Archived filter itself lists by, `listed-filter.ts::listedUnder("archived", entry)`: the archived sentence only where some entry passes it, otherwise "No campaigns yet". The two texts then cannot contradict each other.

Nothing upstream is wrong here: the registry holds every lifecycle on purpose, "so an address resolves whatever the filter lists" (`lib/hooks/useRegistry.ts`). The fix for the first finding does not close this one.

## 23. [minor] A signed-out reader who opens the account page's About address is told it opens to a signed-in account, where version, licence, data handling and "Copy diagnostics" stood before.

web/tests/about.test.tsx in a script renders the real shell signed out at #/account=about (`/health` 200, every other read 401). The base draws the page with its version and Copy diagnostics. wk1 draws only "This opens to a signed-in account. Sign in".

web/tests/outage.test.tsx adds a case the report left out. With the server unreachable when the page loads, wk1 says only "Loading…" at that address, where the base drew the page. Copy diagnostics is then missing just when it is useful, and About is the only place that offers it (`formatDiagnostics` has no other caller).

Why only minor: nothing leads there signed out. In my signed-out render the sidebar's account button was not drawn, no code opens About by name, and no failure notice points to it. On the other tabs the new line is better than the base, where Usage was blank and Preferences drew half a page of controls.

**Root:** `webapp/components/account/AccountView.tsx` wraps every tab in `Unasked`, whose own comment gives its reason: signed out, no read is asked. That is not true of About, whose read is the public `/health`.

The guard belongs where a read is drawn: `webapp/components/ui/states.tsx::ReadState`, whose `idle` defaults to null, so a tab whose read waits for a sign-in draws nothing. Default it to `<Unasked />`, which draws nothing for a signed-in reader, and take the wrapper out of `AccountView`. Usage then says it by itself, and About stays open. Profile and Preferences ask regardless and already word their 401. This is by reading; I did not build it.

## 24. [important] On a phone, pressing a candidate's dot in a long run's lineage opens the candidate beside it.

Ran the tree's page over an offline run of 34 candidates, in Chromium at 390 px with a finger's touch. The dots stand 9.4 px apart and each press circle has radius 12, so 33 of 34 dot centres answer for the next candidate: C2.1 opened C2.2, C4.1 opened C4.2, C7.2 opened C7.3. With the old radius 8 every centre opened its own candidate, and at 1280 px (13.4 px apart) none was wrong. No guard exists: circles are drawn in order, so a later one covers its left neighbour's centre once dots are under 12 px apart, from about 27 candidates at 390 px. The bars lane right above picks the right candidate in the same column. `webapp/app/CLAUDE.md` says a tap never lands on a neighbour, and the brief asked for 24 by 24 px targets at 390 px. Limits: shorter runs are fine, the opened pane names the neighbour, and nothing is spent.

**Root:** `CandidatesPane.tsx`, the `lineage` lane: give it `onPick` as the fitness lane above has, so `Plot.tsx::nearest` (`slotAt`) is the one hit test, and let `DendrogramStrip`'s dots take no pointer. That is the repo's own rule: every row on the bars' axis is a lane of `ui/Plot` (`webapp/components/CLAUDE.md`). Tried in a copy with six finger presses, on and 4 px beside two dots: 1 of 6 right as shipped, 6 of 6 this way. Going back to radius 8 is not the fix: near the dots it reaches the nearest one at 64% of positions (23% at radius 12), because the later circle always wins.

## 25. [important] Who types a spend cap the browser cannot read as a number, such as 0,01 in Firefox, starts a run without that cap, and nothing on the form says so.

Ran the launch form, typing 0.01 first each time. In Firefox `0,01`, `$0.01`, `0.01 USD` and `ten`, and in Chromium `0.01-` and `1e`, stay on screen while the field hands over an empty value (`badInput` true, no `aria-invalid`). Start stays open and posts `"budget":{}`, so the 0.01 taken before is gone too. In the fork panel `-3` holds Confirm, but `1-2` goes out as no limit and the fork inherits the parent's remaining rounds. Nothing in webapp reads `badInput`. The title's last words are too strong: the field is unmarked, but the Run bounds heading goes back to "Left blank, the campaign's $0.0250 ceiling binds this launch" and the line above Start to "It costs at most $0.0250". The spend is then bounded by the campaign's own ceiling or, where none is declared, only by the account's allowance. The field code did the same before the change (read at its base); the brief asked that a start ask what the form shows.

**Root:** `lib/run-limits.ts::capInput`: make it the one def of a number field, taking a schema field's bounds as well as a cap axis, and draw it as text with `inputMode`, so what is typed always reaches `parseCap`. `SchemaFields.tsx:132` (this field) and `LimitReconcile.tsx:128` then draw through it instead of spelling `type="number"`; `NodeConfigEditor` and `VerifyAction` already use text fields. Tried in a copy by switching the three places to text: `0,01`, `$0.01` and the fork's `1-2` are refused and hold Start and Confirm. Reading `badInput` in `useCommitted` would miss `LimitReconcile` and `RunLimitsControl`, whose inputs are their own.

## 26. [minor] The page of a run that a rebase superseded names a leader its own Candidates tab does not draw.

Laid an offline run of 4 rounds and rewound it at round 3, so its fork supersedes it; a rebase files the same record (`opening.py::supersede_parent`). Its page heads "Rounds 4 of 4, Candidates 7, Leader C3.1 (round 3)"; its Candidates tab ends at C2.3 in R2, while its Heatmap draws C3.1 to C4.3. The answer's `rounds` still hold rounds 3 and 4: only `line`, `line_count` and `line_replayed` are cut by `line_retired`. The cut dates from 2026-11-30. The walk's row 9 named this case ("a rebased parent heads ...") beside the heatmap's, and only the heatmap's was closed. Minor: each figure is true of the run, and a note on the page says its line runs on in the fork.

**Root:** `served_dashboard.py::_serve`: stop cutting the run's own line by `line_retired` (`kept`, `on_line`); Rounds, Leader and `cells_scope` already read the run's own arms. The strip under the bars then has to mark a retired arm from its node's `superseded` tag, which today only the freed tree does (`Forest.tsx`). Tried by script on seven runs: only the superseded parent moves, from 7 to 12 candidates, its line reaching C4.3. Not tried: an optimizer's own rebase, or a chain of forks.

## 27. [minor] A spend cap that was refused once stays refused after the allowance has grown to fit it, and now keeps Start shut.

Ran the launch form with the served maximum patched in the server's answer. At a maximum of 0.3, 0.5 is refused and Start shuts. Another edit then brings a maximum of 1. Enter, or typing 0.5 again, sends the cap: the heading says "Spend cap 0.5 USD" and the cost line "at most $0.500", yet the field stays marked and Start stays shut. 0.4 or 0.50 opens Start; 0.5 shuts it again. `useCommitted` sets `refused` and never clears it. Read, not run: the maximum is `admission.py::launch_bound`, the account's headroom less what its live runs hold, and every edit's answer serves it afresh, so it can rise under an open form. The latch is older, but before the change it only painted the field. Minor: it is rare, and another spelling gets past it.

**Root:** `CommitInput.tsx::useCommitted`: `commit` clears `refused` when it sends the text. Tried in a copy: the same steps then open Start. Deriving the mark from `validate` instead would unmark a text that was never sent, so Start could run without the cap on screen.

## 28. [minor] Who removes a formula on the launch form is told to 'clear it first' about an empty field, and Start stays shut.

Ran the launch form: `objective (composite)` opens blank with Start open. `clamp(fitness)` is taken; emptying the field marks it and shuts Start with "objective (composite): what is typed there is refused. Correct it or clear it first." An emptied Name says the same. A reload brings the formula back, so the form has no way back to blank. Holding Start is right, since the draft still holds the formula; before the change (read at its base) Start stayed open and would have run the formula the reader had removed. Two things are wrong: the advice, and that the part cannot be dropped. The API answers 422 to `config.evaluator.objective: null`, though the engine says this part need not be written (`compiler.py::_with_own_parts`).

**Root:** `domain/draft_edit.py::ConfigEdit`: let null drop one evaluator part, as `EditDraftPatch.config` says of every key; `fold_layers` already drops it. Two things follow from it. `draft_build.py::setup_schema` then requires only the parts the compiler does not write itself; loosened alone, it would turn the clear into that 422. And `refusedLine` still misadvises on an emptied Name, whose reason `SchemaFields.tsx::parse` knows and does not pass on.

## 29. [minor] Who reads the terminal or the log after a held-out pass stopped early still reads the raw code 'cells_unmeasured'.

Ran an offline held-out pass against a backend that fails every call. readout.log prints "bench: no reading — pass stopped: cells_unmeasured"; the next line words the stop but not its cause. The verb's own answer and `cycles` print no code, and no cause either. The words exist (`phases.py::WALK_END_WORDS`), but only `measuring.py` reads them. The line dates from 2026-10-11 and the change leaves it. "Though asked" is weak: the walk's row is about raw words in a page, and the brief let readout.log move by row 7's line alone.

**Root:** `domain/bench.py::PassStop`: let it say its cause in words, off `WALK_END_WORDS` or the run stop's label. `ansi.py::render_pass_graded` and `measuring.py` then read it there.

## 30. [minor] Who grades an origin-only campaign at the terminal still reads the origin compared with itself, while the web page says it stands alone.

Ran the `held-out` verb on an offline campaign that holds its origin alone. It answers "bench fitness 30% → 30% (lift —) — origin → C0, 10 of 10 held-out rows", and readout.log and the exported SKILL.md say the same. `cycles` and the web page say "origin's bench fitness 30% (no other prompt is selected to compare)". Before the change every surface used the one sentence; the change added `bench_figure` for the listing alone. Its reason, that a readout already prints the origin's pass above, holds for readout.log but not for the verb or SKILL.md. Minor: the numbers are right.

**Root:** `domain/bench.py::bench_said`, whose text says it is every surface's: let it say the origin stands alone, both where the selection is the origin and where there is none, and delete `bench_figure`. That moves a readout.log line, which the brief had fenced.

## 31. [minor] The debt ledger still says that a run's standing holds a ladder lift and that the origin panel prices nothing; the change reversed both.

Read. `docs/specs/code-debt-cleanup.md:428` says the standing holds the pick's ladder level (`RunStanding.lift`) and serves the origin panel's pair "as a monitor that prices nothing"; the heading at line 425 says it "prices and keys nothing". The change deleted `RunStanding.lift`, and `run_standing.py::_climb` now divides that pair's lift by dollars and candidates and times it. My runs print "+78.6 pts vs origin on the origin panel · +48500.9 pts per $". The diff does not touch the ledger and the report does not hand the row over. Minor: the root is marked DONE, so no one works from it.

**Root:** R22's own text in `docs/specs/code-debt-cleanup.md`: drop the `RunStanding.lift` clause, say that the panel's pair prices the climb, and keep only "keys nothing" in the heading.

## 32. [minor] Who sends a refused optimizer setting over the API gets the validator's raw text, with a regular expression or a link to its manual.

Ran it on my own server. `edit-draft-campaign` with `pobb.epsilon: 7` answers "optimization.nodes refused by optimizer 'potter': 1 validation error for PoBBKnobs ... Input should be less than 0.5 [type=less_than, input_value=7, input_type=int] For further information visit https://errors.pydantic.dev/2.13/v/less_than". `block_pool.packs: ["My Pack"]` prints the expression `^[a-z0-9][a-z0-9._-]*$`. No outer handler rewords it, while the same door words its other refusals. The line is the same before the change. Minor: the reader still learns the field and the bound.

**Root:** `optimizer_manifest.py::select_optimizer`: word a `ValidationError` through `shared/errors.py::validation_reason`, as the config and dataset doors do. That covers the knobs and the overlay's own values; a plain ValueError is already worded.
