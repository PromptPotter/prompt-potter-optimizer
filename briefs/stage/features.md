# What a person can do, learn and watch in the web app today
The contract for a redesign: each numbered line is one act or one fact in plain words, its mark, and where it stands today. A redesign may change every place and every form; an entry it drops it names, with the reason.
Marks: **core** most people need it in a normal run · **often** · **rare** keep it reachable, it may be tucked away · **question** looks doubled or unused, and the line says why.
Places: "list" is the campaigns' list, "head" the strip over a run, "dock" the floating run control, "card" the set-up in the chat. A digit is the presses needed once the named view is open (a view is one press away); "hover" is a card that opens under a resting pointer or the keyboard's focus, and by a tap where nothing else takes the tap. `code` names the command an act sends.
## Start something
1. Start a new campaign from anywhere, and be told on an empty page what to bring (core) · button over the list, 1
2. Bring your examples as a file, any table or JSON with any column names, see it read, choose when the name is taken (core) · clip or drop in chat · `ingest-upload`
3. Start from data already on the server, seeing its title and size or why it cannot start (core) · list in new chat, 1 · `open-dataset-draft`
4. Start again from an earlier starting point, its prompt unchanged, seeing its score and how often it was used (often) · same list, 1 · `open-origin-draft`
5. Run a campaign once more under a new name with a new draw, price first (often) · row's ⋯ menu, 3 · `mint-campaign`
6. Pick up an unfinished set-up or throw it away (often) · its row; new chat's list · `discard-draft`
7. Say the task in your own words, or let the assistant work it out from the rows (core) · chat box, button above · `edit-draft-campaign`, `resolve-origin`
8. Watch the assistant work, read what it makes of the data and what would run, ask again when it found little (often) · chat; top of card
9. Take its proposals one by one, each beside its evidence, and answer its questions (core) · top of card, 1 · `edit-draft-campaign`
10. See the whole set-up at a glance, what each part says now, the part that needs you standing open (core) · card, folds
11. See the first rows; name the data; say which column asks, which one answers, and for a file whether the answers are a fixed set (core) · card, Data fold, 1
12. Give the list of possible answers, from a column or a file (often) · card, Pipeline fold, 1
13. Change the scoring rule, one line of text for each of its parts (often) · card, Scoring fold, 1
14. Say when it must stop: dollars, tokens, rounds, time, or a score surely reached (core) · card, last fold, 1
15. Know before Start what is missing and how to mend it, the most it can cost, whether machine and backend are ready (core) · lines above Start
16. Start and be taken to the run; when it is refused, get the set-up back with the reason (core) · foot of card, 1 · `start-checkin`
## Watch it run
17. Read in one sentence what it is doing now, and each warning as it comes (core) · chat
18. Follow the examples in the order they are asked: done, now, next (core) · chat, short table
19. See its data, its models, its state, rounds, candidates and lives; once it ended, how, why and what to do next (core) · head; the why in hover
20. See which step of the optimizer works at this second (core) · Optimizer, glowing step
21. Watch several candidates being measured at once, their bars moving (core) · Candidates, pulsing bars
22. See every step of the run as a mark in time, press one to see the whole page as it stood then, come back to now (often) · Candidates, Timeline lane, 1
23. See how many runs are at work, jump to one, or let the page follow the newest (often) · floating mark; "Follow" in head
24. Trust that the page follows the run at work and every figure moves by itself, a pulse on what is alive (core) · everywhere
25. Read how the run ended, what it changed and what to do next, as a message (core) · chat, gone after a reload
26. Read the drafts when a run waits for you, and let it measure them (rare) · card in chat, 1; no page sets a run to wait · `submit-arms`
27. Show a run large across a room (rare) · `/stage/`, through Account, 3
## See who wins and why
28. Who leads, how much better than the start, and how sure that is (core) · head; the band in hover
29. Every candidate as a bar, round by round, the leader crowned, each value with its band by pointer or arrow keys (core) · Candidates
30. Choose what the bars show: plain or combined score, the leaders only, the share that was replayed (often) · chips, ⋯ menu, 1–2
31. How measuring a candidate ended: on how many examples it stands, that it was stopped early, and why (core) · caption; dot's hover; Optimizer's measuring step
32. What each candidate was made from, the whole family with its forks, and why a fork was cut (often) · Candidates, Lineage lane, 0–1
33. What the start and the pick score on held-out examples (core) · head; diamonds on the bars
34. Which rounds went wrong or crowned nobody, whether the start was healthy, and what to do (often) · under the bars; Leader
35. How many rounds moved the search, how many are real gains, how much work that took (often) · Leader, "standing" fold, 1
36. Compare candidates only on examples they all answered, and choose which (often) · ∩ chip over the bars, 1–2
37. Choose that set by a moment inside a round; see who else was read on the start's examples (question: a second way into 36, and a fold few can read) · folds under the chip
38. Ask "what if": another scoring rule, or nobody stopped early; see who would lead and where the search would have turned, and under the other rule go on from there for real (rare) · ⋯ menu over the bars, 3 · `fork-cycle`
39. Be told that what you see is such a what-if (often) · badge over bars; head
40. Read the rule every candidate is scored by (often) · head
## Look at one candidate
41. Open a candidate and let go of it again (core) · its bar, dot or list row, 1
42. Choose whose page you read: the best, the newest, a round's leader (often) · Leader, switch, 1
43. Read its whole prompt and settings, the best one's first of all (core) · its page; in Leader behind a fold
44. See what changed against the start (core) · Leader, names only, not the two texts together
45. Read the idea behind a new candidate: its claim, the example it cites, the rows it aims at, the exact edits (often) · Optimizer, writing step, 1
46. Its score, how sure, and whether it truly beat its parent (core) · its page
47. Every measured quantity from the start's value to its own, with tokens, replays and cache (often) · Leader, top; its page
48. Which examples it fixed and which it broke, each with old, new and wanted answer (core) · Leader, hover on the counts
49. Copy it as text or data, with its scores or every answer (often) · copy icon on its page, 2
## Look at rows and answers
50. Every example with how hard it is and how well it goes, opening into each candidate's answer; or one candidate's alone (core) · Samples; "Cells" on its page
51. The map of examples against candidates, filling in while it runs (core) · Heatmap
52. Show only right, wrong, failed or ungraded answers (often) · buttons over the table, 1
53. How many examples are never, sometimes or always solved, and the totals (often) · chat; line over the table
54. Open one answer: question, wanted, given, error; step to the next or the one before (core) · a row or a square, 1
55. Follow that answer through every step of the pipeline: what went in, what came out, model, time, tokens, cost (often) · opened answer, four tabs
56. Arrange by example, by candidate or flat, rank them, hide the unmeasured (often) · ⋯ menu over the table, 2
57. Read every campaign's answers on this data; see which examples came into or left each round (rare) · same menu; under Heatmap
## Steer, fork, repeat, verify
58. Pause (core) · dock, 1 · `pause`
59. Start or resume, run just one more round, and know why you cannot (core) · dock, 1 · `start-run`
60. Skip the candidate being measured, keeping what it has (often) · dock, 1 · `skip-searchpoint`
61. Say how many examples and how many candidates go out at once, up to top speed, for this round or every round (often) · dock's arrow, 2 · `set-sample-lookahead`
62. See the calls that are out, what holds one up, and at which provider (often) · dock's arrow, 1
63. Change a candidate's prompt, settings or limits by hand and go on from it, told at each edit what will run (often) · "Steer & fork" on its page, 2 · `fork-cycle`
64. See which numbers no longer hold while you edit: they turn "?" (often) · behind that dialog
65. Check a candidate on fresh examples: how many, or the hardest; watch it, stop it, read whether it held (often) · its page, 2 · `verify-candidate`, `cancel`
66. Grade the start and the pick on the held-out examples, watch it, stop it (core) · Leader, 1 · `held-out`, `cancel`
67. Go to a fork, back to its parent or on to the newer one; delete forks that never ran (rare) · sign on a dot; freed tree · `cleanup-empty-cycles`, `delete-cycle`
68. Know that a run was steered by hand and cannot be repeated exactly (rare) · dock's arrow, 1
69. Know what you may press, and why not (often) · beside each control
## The pipeline and its nodes
70. The pipeline from question to answer: the example passing through, each step's model, what may change there, pipelines nested inside (core) · graph over the chat
71. Open a step: what it is for, its prompt in parts, which version, changed or not; for the best, the newest or a round's candidate (core) · press it, 1
72. Its settings: which are searched, locked and why, or ignored by the model; the model's price, size and efforts (often) · step's page
73. Choose the pipeline's variant, a step's model and settings, add a model (core) · card, Pipeline fold · `edit-draft-campaign`
74. Write a step's prompt in parts, your pipeline's or the optimizer's own (core) · card; "Steer & fork"
75. Say what the search may change: a tick for each value, a lock for each part (often) · same places
76. A library of proven phrases: search, tap or drag one in; see where a phrase came from, reword it, take it out (often) · beside every prompt you edit
77. The shape of the answer, and which field of it is graded (often) · under the prompt
78. The backend: name, address, whether it answers, how it is connected, calls it repeated, another version than before (rare) · dot on the graph; Optimizer
## The optimizer and its prompts
79. Which optimizer runs, from which paper, in which version; choose it (often) · head; card, Optimizer fold
80. Its loop as a graph, for any round (core) · Optimizer, round strip, 1
81. What a step was asked, what it answered and thought, call by call (often) · press the step, 1
82. Its settings: what differs from the paper, what each is for, which two fight each other (often) · sliders icon, 1, with a count
83. Change or reset them before a start, say what is tried each round and what may be borrowed (often) · card, Optimizer fold · `edit-draft-campaign`
## Money and limits
84. What the run cost by kind, what replays saved, against its limit (core) · head, hover on spend
85. The same round by round or candidate by candidate, under the bars if you like (often) · Spend, 1
86. What the gain cost: points for a dollar and for a candidate, working time for a point (often) · only on `/stage/`; per dollar in a comparison
87. Change or lift a limit while it runs, seeing what is used; let it stop after this round (often) · dock's arrow, 2–3 · `set-limits`
88. Count the average price of a call against the limit, not the highest (rare) · dock's arrow, 2 · `set-limits`
89. What your account spent and what is left of the host's allowance (core) · foot of list; Account
90. Money, requests and tokens over time, by model or by key (often) · Account, Activity
91. Runs at once and campaigns today against their limits, what waits and its place in line; take a waiting run back (often) · Account, Usage · `cancel-queued`
92. Use your own provider key (often) · Account, API keys · `set-api-key`, `remove-api-key`
## Compare optimizers
93. Start several optimizers, or one with other settings, from one set-up, price and time first (often) · card, first fold · `start-checkin`
94. Hold a candidate or another run beside this one, in its own colour in every view, kept in the link (often) · square on its row, 1
95. The start, the leader and the held ones in one table; open one (often) · foot of Leader
96. Who won, whether the comparison is fair, who did more for the money, and the next step as a button (often) · Leader, "Evidence", 1 · `mint-campaign`, `start-run`, `held-out`
97. The same verdict again after a rename or a move (question: it opens by itself over what you were doing) · window
98. The held ones example by example, on any quantity or a formula of your own (often) · Evidence, "Levels"
99. Pairs with their band and p, the noise, how many more examples would settle it, skill corrected for hardness, two settings crossed, edits ranked (rare) · Evidence, seven sections
## Self-optimization
100. The inner runs of a candidate as bars: open one, be told you are inside, go back (rare) · Candidates; crumb; dock
101. A round's gain over the last adopted one, and how noisy the reading is (rare) · foot of Leader
102. Zoom out to the loop around the pipeline, or in to the pipelines inside it (often) · icons on the graph, 1
## Campaigns and files
103. All campaigns at a glance: state, money, rounds, last activity, models, which belong together (core) · list
104. Open one as you left it (core) · its row, 1
105. Its card without opening it: figures, settings, size on disk (often) · hover on its row, no tap opens it
106. Unfold it to forks, candidates and attempts set aside (often) · list, after a preference
107. Narrow the list: active or archived, one data set (often) · sliders icon over the list, 2
108. Rename it, group it, archive it, bring it back (often) · row's ⋯ menu, 2–3 · `edit-campaign`, `archive-campaign`, `unarchive-campaign`
109. Delete it, keeping its results if you want (rare) · row's ⋯ menu, 3 · `delete-campaign`
110. Open views side by side, close them, or take a ready-made set (often) · head's words; tabs, 1
111. Type a view's name to open it (question: doubles the tabs; any other text goes nowhere) · chat box
112. Share or bookmark exactly what you see; the browser's Back leaves the app (often) · address bar
113. Take the result away: a notebook, a deploy file, a folder for an agent, a text or report to paste (core) · Candidates, two icons, 2
114. Read the files a run wrote; copy a step, a round, an answer or an entry as data, and the run's id (rare) · Files; copy icons
115. A round's file drawn as a table of its candidates and answers (question: Candidates and Samples show the same round) · Files, a round's file
116. What takes space on disk; pack, restore or delete stored answers, shown before it happens (rare) · Account, Storage · `compact-archive`
## Account
117. Sign in, told what an account gives, and land where you were (core) · in the chat's place
118. How data is handled, terms, privacy, imprint (rare) · sign-in; Account, About; required
119. Agree to the terms (core) · window, once; required · `accept-terms`
120. Who you are here and what you may do; sign out while runs go on (often) · Account, Profile; list's foot
121. Delete your account (rare) · Account, Profile; required · `delete-account`
122. A token for a program of yours (rare) · Account, API keys · `mint-api-token`, `revoke-api-token`
123. Follow the host's example run while you have none (often) · Account, Preferences · `set-user-settings`
124. Light or dark; fold or widen the list (often) · foot and edge of list
125. Version, maker, licence, support, the last failed requests to copy (rare) · Account, About
126. How the page states who made it (question: two folds and a raw record few will read) · Account, About
127. Things announced and not there yet: thinking, web search, code, a search (question: kept on purpose, nothing happens on a press) · chat's "Tools"; list's foot
128. Reach everything by keyboard (rare) · everywhere
129. Do all of it on a phone: one view at a time, swiped or opened by its word, the list as a screen of its own (often) · everywhere; arrow back to the list
## Trouble said
130. The most urgent problem in one line, with Pause where it helps (core) · line over everything · `pause`
131. That the connection is lost and back, the last figures kept; why there is nothing to see; which record cannot be read (often) · in its place
132. That a link is old or its run gone; why sign-in failed; that an account is switched off (rare) · line in head; own pages
133. Announcements of the host, put away one by one (rare) · icon at list's foot · `dismiss-bulletin`
## Inside a chat host
134. See one run in a chat app, moving, to read only, choosing among six views (often) · `/boxes/`, chips
## The server takes it, no page offers it
Checked: each of the 34 commands a browser may press and 40 of the 42 reads has an entry above, and so has each of the eleven views (chat 2–18, 25–26, 53, 70, 73–77, 93 · leader 34–35, 42–44, 46–48, 66, 95–96, 98–99, 101 · candidates 21–22, 29–34, 36–39, 41, 100, 113 · spend 85 · heatmap 51, 57 · samples 50, 52–57 · optimizer 20, 31, 45, 78, 80–82 · node 71–72, 81 · files 114–115 · account 89–92, 116, 118, 120–123, 125–126 · campaigns 103–109).
Each of the 34 is sent from some page; what no control lets a person choose is in what they carry (a page may still pass such a value on as the server hands it over):
- `submit-arms`: hand a waiting run a candidate of your own (prompt, examples, settings, a note), or keep only some of its drafts; where it drafted nothing the page shows the wait and no button.
- `start-run`: go back to a round in place, a number of rounds other than one or all, a budget with it. A speed set at the start, on this or any other launch.
- `fork-cycle`: a round you name, with the rounds before it kept (today only where a what-if parts), and a reason.
- `mint-campaign`: a new campaign from any candidate of an earlier one, with another cut of the data, a fixed seed or a task text of your own; here and on `start-checkin`, compared starts that differ in their first prompt or in where they come from.
- `edit-draft-campaign`: another backend, possible answers typed in, a new scoring part, a run that holds each round for your own candidates.
- The rest: a reason with `pause`, `archive-campaign` or `delete-campaign`; for `skip-searchpoint` a candidate other than the one shown; for `verify-candidate` a seed; for `cancel` a check begun in another tab.
- Reads: `evidence` over every campaign of one data set; `trail` and `archive-inventory`, the only two reads without a page.
- By decision the host does these outside any page: `post-bulletin`, `withdraw-bulletin`, `block-email`, `unblock-email`, `grant-delegation`, `revoke-delegation`, `set-coupon`.
## Tangles in today's code (files under `webapp/components/`, or `webapp/lib/` where the path starts with `lib/`; the number is lines; a file may stand in two, so never add the sums)
1. Setting up keeps a second machine beside the draft the server holds (stages, a copy of its fields, a write queue, own sentences): `lib/hooks/useIngestFlow.ts` 609, `ingest/IngestConversation.tsx` 435, held above the whole app in `lib/state/ingest-flow.tsx` 60; the set-up is 2,290 in all.
2. One family of candidates is laid out and drawn three times: `candidates/lineage-tree.ts` 533, `candidates/Forest.tsx` 419, `candidates/FreedForest.tsx` 154, `candidates/DendrogramStrip.tsx` 83, `candidates/TreePairing.tsx` 35, `lib/hooks/useCampaignForest.ts` 166 (runs twice once the tree is freed), `shell/sidebar/ForestRows.tsx` 449: 1,839.
3. One lane type draws bars, money, tree, time and squares: `ui/Plot.tsx` 713; over it `candidates/CandidatesPane.tsx` 454 counts the same slots on two number lines (`slotLayout`), with `candidates/series.ts` 244: 1,411.
4. A step's settings are drawn by two editors and two lists: `node-surface/NodeConfigEditor.tsx` 505, `pipeline/NodeKnobsPanel.tsx` 463, the lists in `shell/sidebar/RowHoverCard.tsx` 152: 1,120.
5. A round's candidates are listed by six components: `candidates/CandidatesPane.tsx` 454, `node-surface/MeasurementRun.tsx` 219, `node-surface/L1Variants.tsx` 174, `searchpoint/LeaderRoster.tsx` 123, `files/RoundFileView.tsx` 119, a row in `shell/sidebar/ForestRows.tsx` 30: 1,119.
6. "What am I looking at" is kept in three stores, split by convention only: `lib/address.ts` 359, `lib/state/workspace.tsx` 488, `lib/state/view-state.ts` 260: 1,107.
7. Evidence is one column of nine sections behind one button: `searchpoint/EvidenceDetail.tsx` 314, `HeadToHeadVerdict.tsx` 296, `EvidenceCharts.tsx` 161, `FactorGrid.tsx` 140, `MetricPicker.tsx` 83, `PairwisePanel.tsx` 73, `EvidenceSaid.tsx` 13: 1,080.
8. The pipeline graph has three geometries (one card, a ring, a rail): `pipeline/PipelineFlow.tsx` 516, `lib/derivations/pipeline-layout.ts` 213; the layer it draws is put together by hand in `pipeline/PipelineStack.tsx` 148, `pipeline/OptimizerPane.tsx` 126 and two set-up sections of `ingest/`: 1,003 without those two.
9. A step's page passes fourteen props through eight mounts, its settings twice: `node-surface/NodePane.tsx` 576, `node-surface/NodeSurface.tsx` 289: 865.
10. "May I press this, and why not" is worked out four ways in one dock: `shell/remote/` 632, `lib/hooks/useRunControl.ts` 101; Pause is sent a second time from `shell/CriticalAlertBanner.tsx` 75: 808.
11. One candidate's page has three shapes by optional parts and says one score up to four times: `searchpoint/SearchpointDocument.tsx` 283, `SubjectFlips.tsx` 143, `LeaderPane.tsx` 125, `SubjectDiff.tsx` 100, `SubjectSignals.tsx` 47, `SubjectHeadline.tsx` 29, `dashboard/scoring/ScoringInspector.tsx` 19: 746.
12. A form field is drawn three ways (`ingest/SchemaFields.tsx` 147, `KnobValue` in `node-surface/NodeConfigEditor.tsx` 65, `ingest/QuestionAnswer.tsx` 50) and the optimizer is picked in two places (`ingest/OptimizerSetupSection.tsx` 77, `ingest/RootsEditor.tsx` 235): 574.
13. A view opens from the head's figures, its words, tabs, sets and typed text, each by its own path: `shell/masthead/RunMasthead.tsx` 211, `shell/families.tsx` 92, `shell/Views.tsx` 92, `shell/FigureRow.tsx` 79, `shell/lazy-panes.tsx` 47, `shell/ViewTabs.tsx` 45: 566.
14. Backend health is told by six files: `shell/remote/SamplesInFlight.tsx` 137, `pipeline/ConnectorInspector.tsx` 135, `shell/CriticalAlertBanner.tsx` 75, `lib/derivations/connector-state.ts` 37, `pipeline/BackendRetries.tsx` 32, `pipeline/BackendRevisionDrift.tsx` 21: 437.
15. A what-if has three forms (a list, a panel, a held one's mask): `criterion/Criterion.tsx` 124, `candidates/CandidatesPane.tsx:384` 71, `candidates/FitnessRankSummary.tsx` 69, `candidates/ApplyScenarioPanel.tsx` 67, `searchpoint/PinMask.tsx` 59, `lib/state/scoring-mask.ts` 41: 431.
16. A campaign's row carries three dialogs and a hover page with reads of its own: `shell/sidebar/CampaignMenu.tsx` 277, `shell/sidebar/RowHoverCard.tsx` 152: 429.
17. Money is told three times in one card (`shell/SpendBuckets.tsx` 125), its limits again in the dock (`shell/remote/RunLimitsControl.tsx` 216), the allowance in `shell/sidebar/AccountSpend.tsx` 53 and `account/AccountUsageTab.tsx:64` off one read; the per-round switch exists twice (`dashboard/scoring/SpendPane.tsx:46`, `candidates/CostLane.tsx:40`).
18. Which examples, in which order, is drawn three ways: `dashboard/samples/TrajectorySeriesView.tsx` 136, `candidates/SampleSetControl.tsx` 135, `dashboard/samples/SampleTrajectory.tsx` 77: 348.
19. Samples and Heatmap are one component under two names, mounted five times with different presets: `measurements/MeasurementsPane.tsx` 347.
20. "Run a check, watch it, stop it" is written twice, its button a third time in `searchpoint/HeadToHeadVerdict.tsx`: `searchpoint/VerifyAction.tsx` 186, `searchpoint/BenchGradeAction.tsx` 54: 240.
21. "Lay the draft anew when what it was read from moves" is written by hand four times beside `ui/CommitInput.tsx` 132, which does it for one field: `node-surface/NodeConfigEditor.tsx:66`, `PromptFieldsEditor.tsx:78`, `shell/remote/RunLimitsControl.tsx:54`, `candidates/CandidatesPane.tsx:408`; the same latch resets a filter, a pick or a scope in eight more files.
22. An explanation hides behind four devices (a title, `ui/Term.tsx` 23, `ui/HoverCard.tsx` 154, an svg title), a fold behind three (`ui/Details.tsx` 32, a bare details, own buttons).
23. Written more than once: signing out three times (`shell/sidebar/Sidebar.tsx:29`, `account/AccountProfileTab.tsx:143`, `onboarding/AccessGate.tsx:18`), the theme switch twice (`shell/sidebar/Sidebar.tsx:82`, `account/AccountPreferencesTab.tsx:89`); what is running stands in `shell/JobsDock.tsx` 153, the list, the head and Account.
24. Kept for a use nobody has yet: `ingest/ComposerTools.tsx` 80 (three switches locked off, on purpose), and the seam by which another app could take the chat (`chat/README.md` 70, `lib/state/chat-thread.ts` 127).
