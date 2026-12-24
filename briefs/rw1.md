# rw1: the page says what the server answered, and sends what was typed

You are chain **rw1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`), then `webapp/CLAUDE.md`. This stub wins over all.

- **Model: Opus.** Your files: `webapp/`, and the one server def that finding 8 names (`_pairwise`).
- `ra1` closes the refused preview that asks itself again (at the server, `main.py::_bank_refusal`): not yours, leave `read-cache.ts` alone.
- One commit a finding. Findings 2, 4 and 7 share one thing, what the check-in's form holds and what it sends: look for one shape there before you write three.
- One symptom rides along, as its own commit: `components/measurements/OpenedCell.tsx:148`, the chip that runs past its cell when a grader's reason is long.
- After them, sweep once for the same three mistakes: a kept answer drawn as if it were the one asked for; a value typed and then dropped without a word;
  an instruction on the page that names a control the page does not have.
- No visual redesign, no new component beside one that exists, no CSS anchor positioning. Words in the interface stay plain English.

## 1. Scoring mask: a refused criterion is reported nowhere, and "Apply from round N" then forks on the previous one
`webapp/components/candidates/CandidatesPane.tsx:405` · important, worse

**What happens.** State: Candidates with the Scoring mask open and a valid lens A already read. The user edits the text to B, which the server refuses: a typo, an unclosed parenthesis, or just the `evaluator:<part>=` prefix left out.
Path: after 250 ms B goes into the address (:394-402). The tree read is re-keyed and answers 400, and the read cache hands the pane A's last tree, so the pane goes on drawing. LensCriterion renders <Criterion> without its `invalid` prop, so nothing says the read failed.
Outcome: the head and the field print B while the bars, the rank summary and the fork's lede are A's. "Apply from round N" (or "Stop & apply") posts A's served press and starts a paid branch scored on A under a page that shows B. With no earlier valid lens every value just reads "0.81→—" with no reason. The old press also stands while a valid B is still loading.
Base: the dials, the default way in, could only make legal lenses; the same silence sat only in the second-choice Expression mode. This diff makes typed text the only way in.

**What the second reader found.** Traced end to end. The typed text goes into the address unchanged (scoring-mask.ts::lensOf, CandidatesPane.tsx:394-402). I ran the server's real parser and compiler: a missing `evaluator:<part>=` prefix, a misspelled name and an unclosed parenthesis each refuse as bad_request, which FAILURE_KINDS maps to `invalid`. The tree read is keyed with `keep` (reads.ts::subtreeRead), so read-cache answers `failed` with criterion A's last tree as `kept`. CandidatesPane.tsx:81 draws the pane whenever a tree is held, so it bypasses ReadState, which would have said the failure. LensCriterion (:405-415) passes no `invalid`, though Criterion.tsx takes it and PinMask passes it. The head and field then print B while the bars, rank summary and `lens_fork` (:155) are A's. ApplyScenarioPanel posts A's served press under a lede that says only 'Under this criterion', and the press I printed carries A's formula. Two weak exceptions to 'nowhere': an incident is filed for Account > About, and a sidebar branch opened with the candidates preference on prints the failure. In the base the pane had the same silence, but its default editor was dials that only make legal lenses. The diff leaves typed text as the only way in.

**A fix it proposes.** In CandidatesPane, pass `treeRead`'s failure to Criterion as `invalid` when its kind is `invalid`, as useLeaderEvidence does for a pin. Take `lens_fork` and `lens_shift` only from a tree read that is `ready` under the viewed lens, never from a kept one.

**Ruled:** a fork is offered only from an answer that belongs to the criterion on the screen.

## 2. Check-in: clearing "Halt at fitness" changes nothing, so the run still stops at the old target
`webapp/components/ingest/SchemaFields.tsx:17` · important, pre_existing

**What happens.** State: a check-in whose "Halt at fitness" was typed once, say 0.8. The user clears the field.
Path: parse("") gives null (SchemaFields.tsx:40), setIn deletes a null key instead of sending it (:17), and IngestConversation.tsx:273 posts {config:{optimization:{}}}. The server drops a stored value only on an explicit null (domain/draft_edit.py:112-118), so the draft keeps 0.8.
Outcome: the field stays blank beside its hint that blank never stops on fitness, and the launched run halts at 0.8 (run_stop.py:176-179). The step's header line still says 0.8.
Second consequence: a Start with several roots is refused with "a compared root stops on its budget, never on a fitness: drop the halt fitness" (mint.py:571-575). Clearing the field cannot satisfy that; in the webapp only discarding the draft does.

**What the second reader found.** Traced and run. The field is a stored draft field, neither writeOnly nor required (draft_build.py:294-310), so a blank parses to null. `setIn` deletes null keys, and IngestConversation posts {config:{optimization:{}}}. I ran the real EditDraftPatch and fold_layers with setIn transcribed: the draft keeps 0.8, while an explicit null would have dropped it. CommitInput keeps the blank on screen because its `value` prop never moves, beside the text 'blank never stops on fitness'. The step's header line still prints 0.8. run_stop.py:176-179 then stops the run at TARGET_HIT. By reading, the kept value also refuses a Start of two or more roots with 'drop the halt fitness' (mint.py:571-575, and root_lay keeps the draft's value), which clearing the field cannot satisfy. SchemaFields.tsx is unchanged in the diff and the base serves the same field. No ledger row covers it.

**A fix it proposes.** Send the null for a stored field: build the draft patch in IngestConversation's `commit` with the null kept at its path. Leave the 'null deletes the key' rule to the write-only launch form.

**Ruled:** a cleared stored field is sent as null and the draft drops it, for every stored field the form shows, not for this one alone.

## 3. Chat box says "The run this box drew is gone" after Steer & fork, while the run still stands
`webapp/app/boxes/page.tsx:34` · important, introduced

**What happens.** State: a box drawn in a chat on run A, where A is the run the account follows (running, or simply its latest launch). The user or the chat's assistant forks A with Steer & fork, the default (`keep_rounds` false).
Path: the fork D becomes the active run. followPointer (workspace.tsx:186-193) sees another top-level cycle of the same campaign and asks lineMovedTo(A). That is null, because a steered fork is an offshoot and takes no line from its parent. The subject becomes null, useChosen turns false, and page.tsx:34 replaces the whole box.
Outcome: within a poll or two (10 s each) the box is an empty page stating that A is gone. A is only paused, its record is whole, and show-run on A draws it again. Resuming any other cycle of the same campaign does the same. A rewind fork moves the box correctly.
In the main webapp the same rule existed in the base and only switches the view to the new run. The false sentence and the lost view are new with the box.

**What the second reader found.** Traced, with the server half run. `fork-cycle` is a host tool, and `keep_rounds` false is its default and the webapp's Steer & fork. That files OPERATOR_STEERED, an offshoot: the real CycleIndex.supersedes and supersede_walk leave the parent's line_live on itself. The fork's launch becomes the followed run (cycle_addressing.py::followed_cycle). WorkspaceListener subscribes the box to the active and hierarchy reads, re-asked every HOST_BEAT_MS while it is on screen. followPointer (workspace.tsx:171-194) sees another top-level cycle of the same campaign, lineMovedTo returns null, and it sets `subject: null`. useChosen turns false, so page.tsx:34 replaces the whole box with a false sentence, and nothing in the box sets the subject again. Asking show-run again works and no data is lost. ShowRun's own docstring promises that earlier boxes stay and refresh themselves, and webapp rule I7 says existence is the address's own read. A rewind fork moves the box correctly, and another campaign starting leaves it alone. The box page does not exist in the base; there the same followPointer branch only switched the main view.

**A fix it proposes.** In followPointer, keep the screen where `lineMovedTo(root)` is null, as its own comment says a chosen cycle moves only where its line moved. Have the webapp's Steer & fork navigate to the started address that useLaunch already hands its `onStarted`.

## 4. A Start refused in its own job loses the typed run bounds and the compared roots
`webapp/components/ingest/IngestConversation.tsx:229` · minor, pre_existing

**What happens.** State: a check-in in review with run bounds typed and two roots added. Start is pressed and acknowledged. Then its job is refused in its own process, expires in the queue, or is cancelled from the jobs dock.
Path: the acknowledgement moves the stage to starting or queued, so ReadyBlock unmounts (:122) and its local state goes with it (launch :229, compared :237). When the job ends without a campaign, useIngestFlow.ts:242 returns to review, and a fresh ReadyBlock seeds the default bounds and no roots (:242-251).
Outcome: the refusal stands beside a button that now reads "Start campaign" instead of "Start 2 roots". Pressing it again launches one campaign on the default bounds instead of the comparison on the typed budget. A Start refused by the request itself keeps the form.

**What the second reader found.** Traced by reading; no snippet. ReadyBlock mounts only in stage `ready` (:122) and holds `launch` and `compared` as local state (:229, :237). The Start's ack moves the stage to starting or queued (useIngestFlow.ts:217, :520), which unmounts it. A job that ends without an address, whether refused in its own process, expired or withdrawn, runs `setPhase(review(served))`. The fresh ReadyBlock's useSeededOnce then seeds `roots: []` and the write-only defaults. This is reachable: a lone Start's backend check and money admission run again inside its job (launching.py::_checkin_act), and a queued launch can be withdrawn. A Start refused by the request itself keeps the form. The base has the same mount, local state and handler, with arms in place of roots. The empty form and the 'Start campaign' label are visible beside the refusal, so it is a loss of typed input rather than a silent wrong launch.

**A fix it proposes.** Hold the launch form and the roots in the ingest flow, keyed by the draft id, instead of in ReadyBlock's local state, so they survive the starting and queued stages.

## 5. The comparison answer's "Start ..." button re-arms, saying nothing, once its first run starts
`webapp/components/searchpoint/HeadToHeadVerdict.tsx:46` · minor, introduced

**What happens.** State: a campaign of two roots read in its dialog. The answer says it is not comparable and offers "Start a, b", a fresh campaign of both. The user presses it.
Path: `busy` (:33) covers sending and waiting only, and useLaunch's `waiting` ends when the first job starts. The dialog keeps the same static answer (ForestRows.tsx:166-178), so the button is live again and nothing on it says a set was started.
Outcome: a second press is a second command with a fresh idempotency key and names another fresh campaign, so the whole set is asked again on the widest budget.
Limit: with the default run limits (3 on the host account, 2 on others) the repeat is refused while both first runs hold their places (jobs/quota.py:113-121). It buys a second paid set where the limit is 4 or more, or once enough of the first set has ended with the dialog still open.

**What the second reader found.** Traced by reading; no snippet. `busy` (:33) covers only the send and `launch.waiting`, which ends when the first job has an address (useLaunch.ts). The dialog in ForestRows.tsx holds the static `answer` until Close, and navigate moves only the workspace behind the modal. The same button is therefore live again with no word that anything started. Each send mints a new idempotency key. The 'start again' ask names no `into`, and `copies` is false for two or more roots, so campaign_asked names a fresh campaign per command. A second press is a second full paid set wherever the account has room for it. While the account is full, check_launch_quotas refuses the set visibly. ApplyScenarioPanel, the sister surface, replaces its button by a 'Forked at round N' line. The base's HeadToHeadVerdict had no such button and its ForestRows no such dialog. It stays minor because the harm needs a second press.

**A fix it proposes.** In CampaignAnswerSaid, replace the act buttons with a started line once `launch.launch.stage` is `started`, or have the launch's `onStarted` close the dialog.

## 6. A pin's Document fills in settings from the viewed campaign's pipeline
`webapp/components/searchpoint/SearchpointDocument.tsx:119` · minor, pre_existing

**What happens.** State: Leader holds a pin from another campaign whose pipeline or laid params differ from the viewed one's, and the user opens the pin's Document.
Path: it draws <NodeSurface node={null} overlay={cfg.config} mode="values">. NodeSurface takes its rows from useConnector, which reads the VIEWED campaign's pipeline. `cfg.config` holds only the keys the pinned run laid, and for any other key the editor falls back to the row's own value.
Outcome: a param the pinned run never set is printed with the viewed campaign's value as if the pin had run it, and a node the viewed pipeline lacks is not drawn at all. The Document's "Cells" are headed by the viewed campaign's dataset name too. No effect where both campaigns share pipeline, laid params and dataset.

**What the second reader found.** Traced and run. LeaderPane opens a pin's Document without `changes`, so SearchpointDocument.tsx:119 draws NodeSurface in `values` mode. Its rows come from useNodeSchema, then useConnector, which is the viewed campaign's pipeline. node-config.ts:92 prints the row's own value for any key missing from the seed, and nothing in NodeConfigEditor marks such a row (`inSeed` is read only by the fork overlay). The seed is the arm's `resolved_params`, a dump of laid keys that drops nulls. My snippet uses the real JobSearchPoint, PipelineParams and NodeConfigParam with configRows transcribed. For a pin that set no temperature it printed the viewed campaign's 0.7, its max_tokens with the 'evolved' mark, and a whole node the pin's pipeline does not have. Keys the pin did set print correctly, and so does the Copy button. There is no effect where both campaigns lay the same keys on the same pipeline. In the base a `pipelineAt` prop existed that no caller passed, so the behaviour is unchanged.

**A fix it proposes.** Have the pin's NodeSurface read the pipeline at the pin's own address (`campaignPipelineRead(campaign, at)`, the one answer rule I9 names) instead of the viewed one.

## 7. A compared root keeps knob moves the form stops showing once the setup's optimizer is switched
`webapp/components/ingest/RootsEditor.tsx:196` · minor, pre_existing

**What happens.** State: a check-in on potter with a root on potter whose l1_generate.n_variants was moved to 7 (default 5). Then the setup above is switched to levi.
Path: a root's knobs are drawn only where root.optimizer === base (:196), so its row now says "Knobs move here on levi alone". Its `nodes` stay, and overridesOf (:24-27) still sends them.
Outcome: the page shows no move on that root, while Start runs potter with n_variants 7, so the comparison measures a root the form does not describe. Switching the root's own optimizer does clear its moves (:193).

**What the second reader found.** Traced and run. Switching the setup's optimizer patches only the draft (OptimizerSetupSection), while the roots stay in ReadyBlock's `compared`. RootsEditor.tsx:196 draws a root's knobs only where `root.optimizer === base`. Otherwise it prints only 'Knobs move here on {base} alone', with no count of the moves held. `overridesOf` (:24-27) still sends `nodes`. I ran the real StartCheckinPayload and fold_layers: with the setup on levi, a potter root still runs n_variants 7. Switching the root's own optimizer does clear its moves (:193), so the two switches disagree. The operator did set that move earlier, and it shows again if the setup is switched back. HeadToHeadArms.tsx in the base has the same code.

**A fix it proposes.** Clear a root's `nodes` when the setup's optimizer moves off that root's, as the root's own switch does. Or keep drawing its moved count with a reset when it is off the base.

## 8. A pin from an older campaign always reads "—" under "Lift over origin", though the server paired it
`webapp/components/searchpoint/LeaderRoster.tsx:36` · minor, pre_existing

**What happens.** State: viewing today's campaign with an earlier one pinned from the sidebar, the usual comparison.
Path: the evidence read sorts its subjects by age and serves each pair once, older first, so the older pin is `subject_a` and the viewed origin `subject_b`. The roster looks only for `subject_a === originKey && subject_b === key`.
Outcome: the pin's "Lift over origin" is "—", as if the two shared no cells, although the reading was served. The pin's Document drops its flips-against-origin line for the same reason (LeaderPane.tsx:91-93). A pin newer than the viewed campaign reads correctly.

**What the second reader found.** Traced through the server. The viewed origin is a candidate subject and a sidebar pin is its campaign's live cycle (reads.ts::servedSubject), so each row carries its own cycle's created_at (read.py:624). The rows sort by (created_at, round, key) at read.py:446, nothing reorders them, and _pairwise pairs each two once, older first. `graded_by` only picks the evaluator. A pin whose cycle was minted before the viewed origin's is therefore `subject_a`. LeaderRoster.tsx:36 looks only for the origin as `subject_a`, so the served lift reads as a dash. LeaderPane.tsx:91-93 has the same one-way lookup, so SubjectFlips draws nothing for that pin. The snippet, which takes the sort and pair lines from the source over stub rows, shows the same. Precisely, 'older' means the pin's live cycle, not its campaign. The pair can still be read in Evidence > Pairwise. The sort, the pairing and the lookup are identical in the base.

**A fix it proposes.** Orient the pairs on the server: `_pairwise` puts the `graded_by` subject first in every pair that holds it, so the reading is the pin over the origin and the one-way lookups are right. Matching both ways in the browser would print the lift with the wrong sign.

**Ruled:** orient the pair at the server, so the sign is right in every reader; say in the report which served answers change their order.

## 9. Pin mask: a sample list typed with spaces is ignored without a word
`webapp/components/searchpoint/PinMask.tsx:27` · minor, pre_existing

**What happens.** State: Leader with a pin's mask open, and "…over these samples only" typed as "3, 7, 11".
Path: the pattern accepts no spaces, so `samples` becomes null. LeaderRoster.tsx:112-117 then either returns because nothing changed, or drops a sample mask that was set before.
Outcome: the field goes on showing 3, 7, 11, nothing says it was not applied, and the pin's fitness and lift are over every sample it measured. The only sign is the missing "· 3 samples" in the pin's row. Any other malformed list behaves the same.

**What the second reader found.** Traced, with the parsing run. PinMask.tsx:26-28 turns any text outside `^\d+(,\d+)*$` into `samples: null`. LeaderRoster.tsx:112-117 then returns early because the pin is unchanged, or re-pins it without the sample mask it had. PinMask keeps the raw text in the field, and `invalid` carries only a read's refusal, which never happens here because nothing is asked. My snippet: '3, 7, 11' and '3,7,11,' both give null in the page, while the server's own parse_sample_ids reads both as [3, 7, 11]. The only sign is the missing '· 3 samples' in the pin's row. The placeholder shows '3,7,11' but does not say spaces are refused. The base has the same line.

**A fix it proposes.** Read the list as the server does (split on commas, trim each part). Give the field a `validate` so text that still cannot be read stays uncommitted and is marked invalid.

## 10. Scoring mask tells the user to tick tiles and use an "Expression mode" that this diff removed
`webapp/components/candidates/FitnessRankSummary.tsx:25` · minor, introduced

**What happens.** State: Candidates with the Scoring mask opened and no lens set, which is its first state.
Path: FitnessRankSummary prints its empty text for a run without a criterion (:22-28).
Outcome: the panel says "No criterion yet — tick a tile above, or type one in Expression mode." There are no tiles and no modes any more, only the "Score it as…" text field, so this instruction sends the user to controls that do not exist.

**What the second reader found.** Read and grepped. FitnessRankSummary.tsx:22-28 prints the sentence whenever no lens is set and there are bars, which is the mask's first state (CandidatesPane.tsx passes `criterion={lens !== null}` and `startRung={1}`, so the summary shows). Criterion.tsx at this commit has one input, 'Score it as…', and a 'Formula and more' toggle. A grep over the webapp finds 'Expression mode' and tiles only in this file, at the sentence and in its comment at :14. The file is unchanged by the diff, but the dial rows and the Expression mode it names were removed from Criterion.tsx in the same range, so a sentence that was true in the base is now false.

**A fix it proposes.** Reword the line to name the one control there is, such as 'No criterion yet: type one in “Score it as…” above.', and drop the stale comment at :14.
