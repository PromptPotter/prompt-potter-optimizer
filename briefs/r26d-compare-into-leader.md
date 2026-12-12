# r26d-compare-into-leader: N subjects are pins on the address; Compare dissolves into Leader; a searchpoint is one Document

**RUNS AFTER r13e-no-false-zero and r01d-handler-is-its-act land; never abreast of either.** r26e/r26f (the
axis is the whole run, `9ef4b9e49`) is in your base.

## House rules
**BASE:** `origin/release/next`. Every file:line and count below was read on 2026-12-12 at `df6541a16` (a label,
never a check), and for a file r13e or r01d touches, at its arc tip (`8cf19fcd0`, `12576f06c`): recount every one
in your census at your base. `briefs/common.md` binds you; where it differs, this brief
wins. **It differs five ways:** (1) a served shape moves but no data on disk does: no step, no wipe;
`SERVED_CONTRACT` (`presentation/api/served_contract.py:4`) moves, named old → new; a behaviour key or the
landing key moving is a failed proof; (2) the shrink measure is over `webapp` (hand files) AND `promptpotter`,
both reported, with the vitest test count, which FALLS; (3) nothing is filed: a holder outside Owns is added to
Owns and named, a smell in an owned file is fixed; (4) no later pass: a link too big is split into more links here;
(5) `gate.py --against` takes your base's sha (`scripts/gate.py:74`, a revision), never common.md's `/tmp/hb` home.
**WAITS-ON (content checks on your base, never a sha: history was regrouped; each false one stops you):**
- `git grep -q "class ArmSends" -- promptpotter/domain/dashboard_rows.py` (r13e-no-false-zero is in)
- `git grep -q "def refused_kinds" -- promptpotter/domain/command_kinds.py` and `git grep -q filable_refusals --
  webapp/lib/hooks/useFiles.ts` (r01d-handler-is-its-act is in, its `useFiles` half too)
- `git ls-files webapp/components/compare | grep -q .` (this chain is not in yet)
- Dropped, already in `df6541a16`: r26e's `AheadArm`, `OBJECTIVE_LABEL` and `localeCompare` checks, r05's
  `ForkStart`, r04's `useLaunch.ts`.
**SPEC:** `docs/specs/webapp-v2.md` § The end state, § Compare dissolves into Leader (`:146–157`), § Graph and
Document, § State (`:159–185`), § Must not regress (`:210–233`), whole. The planning census
(`census-view-model.md`) is in no branch: every decision it made that binds you is written below.
**ROOT (R26, steps 4 and 5):** every pane through `Pane` and `ReadState`; a view is subjects × reading ×
arrangement. Your slice: SUBJECTS. The one pick plus an ordered roster of pins, on the address; N = 1 is the
dashboard, N > 1 is what Compare does today. No family owns a second pick, a second mask or a second store.
**PROBE (yours; with it the root's reads 0), each count today → at your tip:**
- `git ls-files webapp/components/compare webapp/lib/state/compare-selection.ts` 20 files (3,003 + 111 lines) → 0.
- `git grep -c CardFrame -- webapp ':!*/__tests__/*'` 33 in 5 (`ComparePane` 19, `FactorGrid` 5,
  `SearchpointPanels` 5, `PairwisePanel` 3, `ui/Card.tsx` 1) → 0.
- `git grep -cw compare -- webapp/lib/address.ts` 1 (`:19`, the family id) → 1 (the retired family's name; see link 3).
- the root's probe, whole: `git grep -cE 'readGap\(|\.status [!=]== "(idle|loading|ready|failed)"' --
  webapp/components ':!webapp/components/ui/states.tsx' ':!webapp/components/ui/Pane.tsx' ':!*/__tests__/*'`
  7 in 4 (`compare/ComparePane.tsx:83, 122, 132`, `compare/ChannelDetail.tsx:211`,
  `searchpoint/SteerForkPanel.tsx:70, 119`, `searchpoint/SubjectDiff.tsx:42`) → 0. Every hit left is yours.
- `git grep -cE '<DataTable' -- webapp/components/compare` 6 in 6 → 0 (link 3).
**ROWS IT DISSOLVES (text and Re-test: the ledger at your base, found by title; every line number there moves
as r13e and r01d land):**
- R26, all three that stand (`code-debt-cleanup.md` § R26): **Compare's map falls back to the top
  campaign** (deleted with the channel stack) · **A steer fork's second prompt edit reverts its first** · **A lens
  equal to the viewed cycle's served criterion is still sent**. With them no R26 row stands and its probe reads 0:
  your last link deletes the R26 section and its index row and adds R26 to the ledger's "Done, no heading:" line
  (as R09, R11 and R12 are), no doc linking its heading (`gate-readings.md:173`'s bare "R26" tag is no link).
- R24, landing WITH this chain because their client holders are files you rewrite or delete: **An arm's walking
  cycle is not served**, whole: its `armAt` half with its riding sub-bullet under root E (`useOriginEvidence.ts`,
  `useCompareWithOrigin.ts`, `armAt`), and its steps half (a cell beat's step served `arm: null`, link 1a) · **A
  subject copies its address**. R24's heading loses "and `RankAgreement`'s two fields" from its needs (they read
  "the decisions on the served-unread fields and a frame's `sequence`").
- **`RankAgreement` serves two fields nothing reads** has no ledger row (it is `roadmap.md:84–88`'s, under
  § Forks left to the operator). **DECIDED (operator, 2026-12-12): DROP.** `df` and `kendall_w` leave the
  model in link 1b, and `shared/statistics.py::FriedmanReading`'s two fields with them (their one reader was
  `RankAgreement`'s constructor); no webapp or package reader names either. The report names the roadmap lines
  dropped.
**WHAT STAYS OPEN OF THIS ROOT after you:** no ledger row. One held reading tags R26:
`docs/operations/gate-readings.md`'s **The running indicator hides behind another element** (unreproduced at
390 px, its element [U]), named in the report, untouched. Not this root's: R24's **A leaf's kind is declared
but never served** (its server half is the pipeline read's): `SubjectDiff`'s inference stands as it is, named.
**You file no new row.**
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **PUSH**
`wip/r26d-compare-into-leader` after every commit. **THE BAR:** readability first; mobile first (the Leader +
pins walk runs at 390 px before any other width, and every pane you touch is laid out there first); no CSS
anchor positioning; panes pair and unpair; notes quieter than data; a pin keeps its own mask and never silently
follows the viewed one. **Model:** Opus. Every design decision is made below; where the tree contradicts one,
stop on the green prefix and say which, never redesign. **A chain that cannot make a link's fact green stops
there.**

## Why
- Showing N subjects grew into a second app: `components/compare/` (19 files, 3,003 lines) and
  `lib/state/compare-selection.ts` (111), with a second pick, a second mask, a second inspector and a second
  Forest host. Its writers are scattered (`git grep -cE
  'compare-selection|useCompareSelection|toggleCampaign|addSubject' -- webapp ':!*/__tests__/*'
  ':!webapp/lib/state/compare-selection.ts'` 18 in 8) and its store is transient: a comparison is in no link.
- `ComparePane.tsx` holds nine `useState`s (`:57–67`, `:90`) and writes state during render (`:91–97`, `:104`).
- A searchpoint is rendered three ways: `searchpoint/SubjectBox.tsx` (83), `searchpoint/SearchpointDrillIn.tsx`
  (183, under `dashboard/scoring/ScoringInspector.tsx`) and `compare/ChannelDetail.tsx` (242).
- The browser mints what the server knows: a rank counted over the read rows (`compare/lift-columns.tsx:20–23`,
  `withReadRank`), a reading's path, address and masked key rebuilt from the fields it restates (`readingPath`,
  `readingAddress`, `maskedSubject`: 31 lines in 11 files), an inherited arm found by climbing `spawn.parent`
  (`lib/derivations/lineage-candidates.ts:151–154`), a sum of several subjects' fitness drawn as one bar (the
  Stacked view).

## Links (one commit each, in this order; the last leaves every probe at its target)
### 1a. A subject and an arm are placed by served addresses [served move; regenerate]
- **Wrong:** `application/evidence/subjects.py::SubjectReading` (`:100`) restates its `Subject` (`inside`,
  `campaign_id`, `cycle_id` at `:105–107`), so the browser rebuilds a reading's path, address and masked key off
  them (`lib/api/reads.ts::readingPath` `:535`, `::maskedSubject` `:582`,
  `lib/derivations/lineage-candidates.ts::readingAddress` `:117`); `domain/paired_reading.py::ArmName`
  (`:213–218`) serves key, round and label but not the cycle that walked the arm, so `armAt` climbs
  `spawn.parent`; a cell beat's step is served `arm: null` though its words name the arm
  (`domain/narration.py::Narration._progress`, `:476–486`, drops the `CellBeatRecord.arm` that `:270–272` reads).
- **The decision:** `SubjectReading` serves its resolved hierarchy address (`address: str`) and its unmasked
  subject key (`unmasked: str`) once, and the three address fields go; `key` (the evidence subject's own key,
  the join every row uses) and `kind` stay. `readingPath`, `readingAddress` and `maskedSubject` go: their readers
  read the two served fields. `candidateSubject` and `withMask` stay: they are the ask side, which link 2 folds
  into the one pin minter. The package's readers of the three fields (`evidence/read.py:383, :429`,
  `evidence/head_to_head.py:364, :537`) read them off the `Subject` the row was built from
  (`read.py::_reading_row`'s `spec`), carried where they need it, never parsed back out of `address`.
  **The walking cycle does NOT go on `ArmName`:** it is filed on the ledger (`PassOpened.arm`,
  `domain/phase_acts.py:398`), so a field there moves the landing key. It is already served:
  `domain/dashboard_rows.py::LineArm.address` is the arm's address under the cycle that walked it, minted by
  `served_dashboard.py::_addresser`, for every arm on the viewed line (`ServedDashboard.line`).
  `useOriginEvidence`, `useCompareWithOrigin` and its caller `searchpoint/CompareOriginAction.tsx` place a pick
  by that served address; a caller holding an evidence subject and no dashboard reads that subject's new
  `address`. The climb over `spawn.parent` (`lineage-candidates.ts:151–154`) goes; `armAt` stays the lookup on
  the cycle that walked the arm, for its third caller, `candidates/TimeLane.tsx:88`, which you do not edit: a
  step's `path` is the ledger that filed it, and a cycle files no round below its cut
  (`domain/hierarchy.py::CycleSpawn.cut_round`, "the first round it ran itself"). A caller of `armAt` covered
  by none of these stops you; name it. `Narration._progress` serves a cell beat's arm (`arm=` on its `_Line`,
  `None` for an `LLMCallProgressRecord`), so `time-ray.ts::placeSteps` places that step under its bar with no edit
  there.
- **Parity (five doors):** the terminal's `evidence` verb prints the served fields through
  `application/views/render/evidence.py`, a generic model walker (no edit there); REST, the embedded
  `answer_read` and the MCP read serve them; `/potter-run` rides the terminal; the webapp draws them. The steps
  read's arm reaches every door that reads steps.
- **Generated, in this link, by the repo's scripts and never by hand or a hand merge:** `python
  scripts/build_specs.py`, `python scripts/build_ts_types.py` (it writes `webapp/lib/api/types.generated.ts`),
  then `python scripts/gate.py --only served-values` (it rewrites; run again to green). Expect `SubjectReading`
  to move and no other schema (`ArmName` moving is a failed link); a cell beat's served step `arm` moves as a
  value (null → its arm), named; `SERVED_CONTRACT` old → new.
- **Holders (recount):** `application/evidence/{subjects.py, read.py, head_to_head.py}`; `domain/narration.py`
  (`_progress`'s one line); `webapp/lib/api/reads.ts` (a later chain, `r01c`, adds one `apiTokensRead`
  descriptor there after you land: touch no account read in it); `lib/derivations/lineage-candidates.ts`;
  `lib/__tests__/lineage-address.test.ts` (`armAt`'s climb cases go with the climb); `lib/hooks/{useOriginEvidence,
  useCompareWithOrigin}.ts`; `searchpoint/CompareOriginAction.tsx`; `dashboard/scoring/ScoringInspector.tsx`;
  every `compare/` reader of the three fields (re-pointed here, deleted in link 3).
- **Probe:** `git grep -cE "^\s+(campaign_id|cycle_id|inside): " -- promptpotter/application/evidence/subjects.py`
  3 → 0; `git grep -cE '\b(readingPath|readingAddress|maskedSubject)\b' -- webapp ':!*/__tests__/*'` 31 in 11 → 0;
  `git grep -c "spawn.parent" -- webapp/lib/derivations` 1 → 0; a cell beat's served step names its arm (a fact);
  `scripts/complexity_ledger.py`'s `p_served` and `p_unread_fields`: neither raised.

### 1b. The evidence read serves its ranks and its words; rank agreement loses two fields [served move; regenerate]
- **Wrong:** evidence rows carry no rank: `compare/lift-columns.tsx::withReadRank` (`:20–23`) mints one off the
  edits' served order; `evidence/comparison.py::RankAgreement` (`:147–156`, built `:432–440`) serves `df` and
  `kendall_w` to no reader, and `shared/statistics.py::FriedmanReading` (`:325–330`) carries them for it alone;
  the verdict's prose is composed in the browser (`HeadToHeadVerdict.tsx:8–40` frames the served `verdict_line`
  with a title and a tone, `:9–19`, and words each refused arm itself, `:28–36`).
- **The decision:** `evidence/read.py::RankedEdit` serves `rank: int | None`, set by `_ranked` (`:766–773`): its
  place among the read edits in served order, null where its pair was not read, as `withReadRank` mints it
  today (a rank is a score, served as `ServedArm.rank` is). `RankAgreement` loses `df` and `kendall_w`, and
  `FriedmanReading` its two fields with them. Every sentence the browser composes about a verdict (census them
  in `ComparePane.tsx`, `HeadToHeadVerdict.tsx`, `PairwisePanel.tsx`, `FactorGrid.tsx`; list each in the report)
  becomes a `Said` row on the evidence answer, built by the def that holds its numbers: `HeadToHead.verdict_line:
  str` is REPLACED by a `Said` that `head_to_head.py::_verdict_line` (`:620`) words, title and tone included,
  never a second field beside the string. A refused arm's head line ("Arm {key} minted no campaign",
  `HeadToHeadVerdict.tsx:33`) is served as `application/command_reading.py::RefusedArm.said`, worded in
  `refused_arms` (`:189`) where the arm is built, so both reads that serve a `RefusedArm` (this one and the
  price read's `ended_refused`) carry it; its `refusal` stays the served `Refusal` each surface words with its own
  verbs (`lib/derivations/run-phase.ts::refusalText`, `views/render/phase.py::refusal_text`), the split R24
  already settled for acts. `HeadToHead.refused_arms` stays served and read.
- **Parity (five doors):** the terminal's `evidence` verb prints the rank and the `Said` rows through the generic
  walker (no edit); REST, the embedded `answer_read` and the MCP read serve them; `/potter-run` rides the
  terminal; the webapp draws them. A sentence worded in two renderers after this link is a failed link.
  (`price-head-to-head` answers `HeadToHeadPrice`; its `ended_refused` carries `RefusedArm.said` too, and its
  terminal renderer prints it where it prints that arm today.)
- **Generated:** the same three scripts. Expect `RankedEdit`, `RankAgreement`, `HeadToHead` and `RefusedArm`
  (on the evidence and the price read) to move, and `Evidence` where a `Said` row lands on it, nothing else;
  `SERVED_CONTRACT` old → new.
- **Holders (recount):** `application/evidence/{comparison.py, read.py, head_to_head.py}`;
  `application/command_reading.py` (`RefusedArm`, one field); `shared/statistics.py`; `compare/{lift-columns.tsx,
  ComparePane.tsx, HeadToHeadVerdict.tsx, PairwisePanel.tsx, FactorGrid.tsx}` and the tests beside them.
- **Probe:** `git grep -c withReadRank -- webapp` 6 in 3 → 0; `git grep -c kendall_w -- promptpotter` 4 in 2 → 0;
  `p_served` and `p_unread_fields`: neither raised.

### 2. Pins are the address's; Compare's store and the Candidates model hook go [no key]
- **Wrong:** `lib/state/compare-selection.ts:41–44`: `{subjects, views}` in memory, keyed by evidence subject
  strings that bake in the viewed lens and samples, so the Candidates tick reads off once the mask moves
  (`useCandidatesModel.ts:52–57, :136–140`). `workspace.tsx:149–156, :195` already call a chosen path a "pin".
  `candidates/useCandidatesModel.ts` (195 lines) is a model hook the spec's § State refuses (`:183`): it holds
  the mask panel's open state (`:46, :172–173`), the lens write (`:50`) and the compare toggle (`:52–57,
  :136–140, :190–193`).
- **The decision, the pin:** a pin is a hierarchy address plus its whole mask: `Pin = { address: string; lens:
  string | null; samples: number[] | null }`. `Address` gains `pins: readonly Pin[]` beside `keys`, outside
  `keysAfter`'s cross-campaign reset (pins survive a campaign move). **The spelling:** one named segment per
  pin, in roster order, `;pin=<encodeURIComponent(text)>`, where `text` is `<address>[;lens=…][;samples=…]` in
  the grammar `formatAddress` already writes for those two keys (`address.ts:193, :196`); `pin` is the one name
  `parseAddress`'s `seen` check (`:288`) lets repeat; a pin that does not parse is `MALFORMED`, and the same
  address pinned twice under one mask is one pin. A campaign-line pin holds the line's address and so follows
  its line. (Dropped: one comma-joined key, which a lens formula's own `,` and `;` break.)
- **One writer, one minter:** ONE writer, `pin` (toggle) in `workspace.tsx`: the sidebar tick, the Candidates
  toggle and the map's add all call it. ONE minter, `pinSubject(pin)` in `lib/api/reads.ts`, from a pin to its
  evidence subject key: the address's kind (campaign, cycle or candidate, off the hierarchy grammar) through
  `subjectKey`, then `;lens=` before `;samples=`. It absorbs the three that mint one today: `candidateSubject`
  (`reads.ts:544`, which throws on any address but a candidate's, `:547`), `withMask` (`:571`) and
  `compare-selection.ts::defaultChannel` (`:11`, a cycle key off `live_cycle`, which never follows a later fork;
  a campaign-line pin mints its campaign's key, which does). `git grep -cwE
  'candidateSubject|withMask|defaultChannel' -- webapp ':!*/__tests__/*'` 18 in 8 → 0; its output byte-exact
  with the served `SubjectReading.key` (a fact, one per subject kind). `workspace.tsx`'s
  older "pin" (a chosen path: `lineMovedTo`'s parameter and the comments at `:149–156, :195, :251`) is renamed
  so the word names the roster alone. `docs/specs/webapp-v2.md:182` ("A pin's mask is its address's lens")
  becomes "a pin's mask is its own lens and samples", in this commit.
- **The lens row rides here:** `workspace.tsx::navigate` (`:260`) drops a lens equal to the viewed cycle's
  served criterion at the move (`address.ts::campaignKeys`, `:120–123`, keeps the others).
- **`useCandidatesModel.ts` goes:** the mask panel reads `view-state` where it opens, the lens has its one
  writer beside `lensOf`, the toggle is the pin writer, and what is left is a derivation in `lib/derivations`
  or a read in `CandidatesPane`. `git ls-files webapp/components/candidates/useCandidatesModel.ts` → empty.
- **Holders (recount):** `lib/address.ts`, `lib/api/reads.ts` (`pinSubject`), `lib/state/{workspace.tsx,
  compare-selection.ts, scoring-mask.ts}`; every `compare/` caller of the three old minters (re-pointed here,
  deleted in link 3); `candidates/{useCandidatesModel.ts, CandidatesPane.tsx, CandidatesToolbar.tsx}` (the toolbar reads the hook's
  `CandidatesModel` type) and `candidates/__tests__/lanes.test.tsx`;
  `shell/sidebar/{CompareToggle.tsx, ForestRows.tsx:31, :256}`; `lib/hooks/useCompareWithOrigin.ts`;
  `searchpoint/CompareOriginAction.tsx`; `lib/__tests__/address.test.ts`.
- **Probe:** `git ls-files webapp/lib/state/compare-selection.ts` → empty; a formatted address with two pins
  parses back to itself (`address.test.ts`); a reload restores the pins (a walk fact); the lens row's Re-test:
  the next read after a move into a cycle whose criterion the lens equals carries no `lens`.

### 3. Leader reads [origin, pick, …pins]; the channel stack goes [no key]
- **Wrong:** the second app. `compare/ChannelMap.tsx:39–43` draws the subject's whole top campaign while a
  channel has no reading (the row; `LINEAGE_WARMING` at `:84–91` covers the other branch only).
  `compare/EvidenceCharts.tsx:14` maps the view its picker calls Stacked (`ComparePane.tsx:40`) to the Plot's
  `stack` mark, which adds each subject's value on the one before (`ui/Plot.tsx:155–163`, summed again for the
  domain at `:582–585`): a bar whose top is a sum of fitnesses nobody measured.
- **The decision:** Leader makes the one evidence read for [origin, pick, …pins], the call it makes for two
  today. The roster table sits under Leader as a `ui/DataTable` whose columns come from
  `measurements/columns.tsx::measured` (lift, fitness, rank, cells): Compare's six `<DataTable` call sites
  (`ComparePane:523`, `EvidenceCharts:112`, `FactorGrid:136`, `HeadToHeadVerdict:45`, `PairwisePanel:26`,
  `SearchpointPanels:56`) become presets on `ui/Rows` or go, the factor grid a `ui/Matrix`, and none of the
  five row lists beside them is left (`ChannelCards.tsx:40`, `EvidenceCharts.tsx:193`,
  `HeadToHeadVerdict.tsx:38`, `SearchpointPanels.tsx:208`, `channel-parts.tsx:44`). The Evidence card is
  Leader's ONE detail (`ui/Pane.tsx::PaneDetail`): pairwise, intervals, power, factor grid, ranking,
  head-to-head, their charts `ui/Plot` lanes. The Stacked view goes: subjects sharing a cell draw side by side
  or as a line each, never summed (no edit to `ui/Plot.tsx`'s `stack`, which Spend's kinds use rightly). Pins
  are ink marks in the bars and the Forest. "Open in Compare" becomes a door with no write: it opens Leader.
  The channel stack, its second pick, mask, inspector and Forest host, the config-edit overlay
  (`compare/config-edit.tsx`: the Steer & fork draft feeds `withdrawnUnder` instead) and the `compare` family go.
- **Decided (operator, 12-11): an old `…/compare` link refuses as `retired`.** `address.ts` refuses `retired`
  today only for a retired cycle segment (`:270`). The family id leaves `FAMILY_IDS` (`:9–22`); beside
  `RETIRED_CYCLE_SEG` (`:163`) one constant names the retired family, and `parseAddress`'s views loop
  (`:274–279`) answers `{ refused: "retired" }` for it before `parseView` reads it as `MALFORMED`. Never a
  second reader that opens Leader with pins.
- **The lanes the pane lays, fixed while you hold the file (read at `df6541a16`, r26e in):**
  `CandidatesPane.tsx:25` imports `costLane` from `dashboard/scoring/SpendPane.tsx:18`, one surface reaching into
  another's file: the lane's def moves into a new `candidates/CostLane.tsx`, beside the other lane builder
  (`candidates/TimeLane.tsx::stepsLane`), and both panes import it from there. Not into `candidates/series.ts`,
  as this brief first said: `costLane` draws JSX controls and `series.ts` is a `.ts` module of series alone. A
  round's label is spelled in the browser 18 times in 10 files (`git grep -cE 'R\$?\{[A-Za-z.]*[rR]ound\}' --
  webapp/components webapp/lib ':!*/__tests__/*'`: `Forest.tsx:358, :362`, `SampleSetControl.tsx:101`,
  `ChannelMap.tsx:131`, `channel-parts.tsx:49, :58, :69`, `SampleTrajectory.tsx:46, :53`,
  `TrajectorySeriesView.tsx:53, :111`, `ScoringInspector.tsx:45, :46`, `SpendPane.tsx:33, :39, :79`,
  `RoundAxis.tsx:59`, `ui/Plot.tsx:399`): ONE speller, `roundLabel(round)`, beside `plotAxis` in
  `lib/derivations/plot-axis.ts`, and the count → 1. No served round label exists (`AheadArm` serves a round's
  number): the speller formats the number. `RoundAxis` keeps its own layout.
- **Dead after the Plot landed, deleted here:** `app/styles/domains/compare.css:395` `.cmp-canvas` (with the
  file, and `app/styles/index.css:32–33`'s two compare imports with both compare sheets), `domains/ui.css:10`
  `.chart-frame`, `foundation/base.css:9–10` `canvas{…}` and its comment (`git grep -cE 'cmp-canvas|chart-frame'
  -- webapp/components webapp/lib` is 0); `lib/theme.ts:8`'s comment "for a canvas" says what `cssPx` is for now
  (`pipeline/PipelineFlow.tsx:135`'s text measure); `lib/api/reads.ts::subjectRoot` (`:558`), whose readers
  are Compare's alone (`ChannelCards.tsx`, `ComparePane.tsx`, and `compare-selection.ts`, gone in link 2). `docs/specs/webapp-v2.md:256`'s "but for
  Compare's tables" goes in this commit.
- **Holders (recount):** `components/compare/**` whole; `shell/{families.tsx:9, :43–49, lazy-panes.tsx:4, :8,
  :31, :43}`, `shell/sidebar/Sidebar.tsx:71–77`; `lib/address.ts:19`; `lib/api/reads.ts`; `searchpoint/{LeaderPane,
  SubjectSignals}.tsx`; `dashboard/scoring/{ScoringInspector, SpendPane}.tsx`; `candidates/{CandidatesPane,
  Forest, CostLane}.tsx`; `pipeline/RoundAxis.tsx`; `ui/Card.tsx`; `app/styles/index.css`; `domains/{compare,
  compare-evidence, ui}.css`, `foundation/base.css`; `e2e/walk/{compare, views, records, responsive}.spec.ts`
  (`compare.spec.ts` whole, `views.spec.ts:33–34, :67–76`, `records.spec.ts:4–14`, `responsive.spec.ts:33`),
  `e2e/cold/first-run.spec.ts:80`, `e2e/README.md:40`.
- **Probe:** the chain's file, `CardFrame`, family-id and `<DataTable` counts at their targets; `git grep -c
  overlaid -- webapp` 3 in 2 → 0; `git grep -c "scoring/SpendPane" -- webapp/components/candidates
  ':!*/__tests__/*'` 1 → 0 (`lanes.test.tsx` imports the `SpendPane` component and keeps it); `git grep -cw
  subjectRoot -- webapp` 12 in 4 → 0; `git
  grep -cE 'cmp-canvas|chart-frame|^canvas\{' -- webapp/app/styles` 3 in 3 → 0; `git grep -cE '<ul|<ol' --
  webapp/components/compare webapp/components/searchpoint ':!*/__tests__/*'` 6 → 0; the round-label count 18 in
  10 → 1; an old `#/…/compare` link refuses `retired` (`address.test.ts`); the Leader + pins walk green at
  390 px, then at desktop.

### 4. One searchpoint Document [no key]
- **Wrong:** three renderings. `SteerForkPanel.tsx`'s `onApply` (`:153–164`) rebuilds `editedPrompts` from the
  patch alone and the editor is seeded from the static `startPrompts` (`:62, :148, :158`), so committing a
  second node's prompt drops the first, and its snippet versions follow the last patch (`:163`) (the row).
- **Settled, not yours to wire:** every sender of a launch already reads its job's END line through
  `lib/hooks/useLaunch.ts` (`useRunControl.ts:34`, `SteerForkPanel.tsx:85, :178`, `ApplyScenarioPanel.tsx:24,
  :55`). Keep that through the rewrite: a fork whose job ends refused shows its refusal (a fact below).
- **The decision:** one Document reads a searchpoint (its headline, signals, diff, flips, verify, fork), and
  is Leader's body for the pick and a pin's detail for a pin; `SubjectBox`, `SearchpointDrillIn` and
  `ChannelDetail` are that one component or gone. The fork host re-seeds `point` from its own edit, so both
  edits reach the start; the start it sends is the ask as `CycleStart` types it (`SteerForkPanel.tsx:91–99`):
  only what the operator edited, every edited node. `searchpoint/` reads its reads through `ReadState`:
  `SteerForkPanel.tsx:119` and `SubjectDiff.tsx:42` branch on `read.status` by hand today;
  `SubjectFlips.tsx:109`'s `<ul>` is a `ui/Rows` preset. `SteerForkPanel.tsx:70`'s `checking` goes: Confirm
  (`:189`) is offered only with the preview's verdict in hand (`readyData(preview) !== null`), so a pending
  and a failed preview both withhold it (a control that looks operable is operable), and the wait and the
  failure are said by the `ReadState` the panel already draws for that read (`:128`). No wrapper that hides
  the status test from the probe. `node-surface/NodePane.tsx` is not this chain's.
- **Decided (operator, 12-11): a steer fork's held param starts locked, and its narrowing is sent closed.**
  The row is seeded (`lib/derivations/node-config.ts:91`, `locked = p.movable_by.length === 0`, and `:100`'s
  `open: !r.locked`); you own the sender: `SteerForkPanel.tsx:97` sends `node_narrowing` only for a node the
  operator touched. Re-test the sent ask: a fork confirmed with no row touched leaves a held param closed in
  what the server starts, and one the operator opened is sent open. A `dom` fact, and a KEEP-fact: a node the
  start does not name inherits the campaign's narrowing (`domain/records/lineage.py::CycleStart.node_narrowing`),
  so both halves likely hold at BASE already; it guards the rewrite, green at both ends, and a half red at BASE
  is fixed in this link and named.
- **Holders (recount):** `components/searchpoint/**`; `candidates/ApplyScenarioPanel.tsx`;
  `dashboard/scoring/ScoringInspector.tsx`; `lib/hooks/useRunControl.ts` (read, edited only if a reader of the
  Document's moves it).
- **Probe:** the steer row's Re-test as a `dom` fact (two nodes' edits committed in turn both reach the sent
  `CycleStart.origin_prompts`); the locked fact above; a fork whose job ends refused shows its refusal (the
  cold walk, offline backend); the root's probe → 0; R26's section and index row deleted, R26 on the "Done, no
  heading:" line.

## Owns
`webapp/components/{compare,searchpoint}/**`; `candidates/{ApplyScenarioPanel, CandidatesPane, CandidatesToolbar,
Forest}.tsx`, `candidates/CostLane.tsx` (new, link 3), `candidates/useCandidatesModel.ts` (deleted);
`dashboard/scoring/ScoringInspector.tsx`; `measurements/columns.tsx` (Compare's columns join the registry);
`pipeline/RoundAxis.tsx` (its label line alone); `shell/{families.tsx, lazy-panes.tsx}`,
`shell/sidebar/{Sidebar.tsx, CompareToggle.tsx, ForestRows.tsx}` (its toggle lines); `ui/Card.tsx`;
`lib/address.ts`; `lib/theme.ts` (the comment); `lib/state/{workspace.tsx, compare-selection.ts,
scoring-mask.ts}`; `lib/api/reads.ts`; `lib/derivations/lineage-candidates.ts`; `lib/hooks/{useCompareWithOrigin,
useOriginEvidence}.ts`; `app/styles/index.css` (its compare imports); `domains/{compare, compare-evidence,
searchpoint, searchpoint-fork, ui}.css`, `foundation/base.css` (the named rules); `e2e/walk/{compare, views,
records, responsive}.spec.ts`, `e2e/cold/first-run.spec.ts` and `e2e/README.md` (their compare lines);
`application/evidence/{subjects, comparison, read, head_to_head}.py`; `application/views/render/evidence.py`
(read; a generic walker, edited only if a new field will not print); `application/command_reading.py::RefusedArm`
and `refused_arms` (its `said`); `shared/statistics.py::FriedmanReading`;
`domain/narration.py::Narration._progress` (its `arm`, one line); the tests beside each,
`lib/__tests__/lineage-address.test.ts` and `candidates/__tests__/lanes.test.tsx` among them.
**r26e's files (in your base), owned for the named lines alone:** `lib/derivations/plot-axis.ts` (the one
round-label speller); `dashboard/scoring/SpendPane.tsx` (`costLane` leaves it for `candidates/CostLane.tsx`;
`:33, :39, :79`'s labels); the round-label lines of `SampleTrajectory.tsx:46, :53`, `TrajectorySeriesView.tsx:53,
:111`, `candidates/SampleSetControl.tsx:101` and `ui/Plot.tsx:399`. You edit no other line of `ui/Plot.tsx`,
`lib/derivations/{candidate-views, time-ray}.ts`, `candidates/{TimeLane, DendrogramStrip}.tsx`,
`candidates/{series, useCandidateBars}.ts`, `chat/HardSamplesPreview.tsx`, `files/**`, `domain/{dashboard_fold,
dashboard_rows, phase_acts, arm_reading, spend_rollup}.py`, `application/served_dashboard.py` or
`application/cycle_files.py`.
**r13e and r01d (in your base; nothing runs abreast):** neither touches a file you own but the generated contract
and the ledger. r13e's `domain/{dashboard_rows, dashboard_fold, arm_reading, spend_rollup}.py` are fenced above
(read `LineArm.address` and `ServedArm.rank` by symbol: r13e moved their lines). r01d's `lib/hooks/useFiles.ts`,
`hierarchy_subtree.py` and `commands/**` are outside Owns; your `useFiles(path)("fork-cycle")` calls
(`ApplyScenarioPanel.tsx:26`, `searchpoint/SteerForkAction.tsx:19`) keep the shape r01d left; only its
`.refusal(kind)` changed, which no file of yours reads.
**Shared files:** the generated contract (regenerated on your base by its scripts, never edited or merged by
hand; the lander regenerates last); `webapp/CLAUDE.md`, `components/CLAUDE.md` (its `:6` rule names no Compare
exception; its `role="table"` == 2 probe holds with the factor grid on `ui/Matrix`), `lib/CLAUDE.md` (pins on
the address; the one pin writer), `docs/specs/webapp-v2.md` (link 2's one sentence `:182`, link 3's `:256`
clause; the rest is the lander's); `docs/specs/code-debt-cleanup.md` (r13e edits R13 and R24's index row, r01d
R01: disjoint from R24's body and R26; the rows named above, each deleted in the link that closes it, then the
R26 section and index row, R26 onto the "Done, no heading:" line).
**Never touch:** `application/optimizers/**`, the toolkit, `variation/`; `command_kinds.py`,
`command_payloads.py`, `commands/**`; `lib/hooks/{useLaunch, useFiles}.ts`; `node-surface/**`;
`docs/operations/gate-readings.md`; `scripts/complexity_ledger.py` BASELINE; `docs/specs/roadmap.md` (the report
names its lines to drop).

## Proof
- **Per link:** its facts red at BASE and green at the tip (a KEEP-fact, named so, green at both); its probes;
  `python scripts/gate.py --changed`.
- **Seen, per link, at 390 first, then 1280:** Leader with no pin, with two pins, its Evidence detail open, the
  searchpoint Document as body and as a pin's detail, the steer fork with two nodes edited. `page.screenshot`
  in the walk specs you own (the `touch` project at 390: `cd webapp && node e2e/start.mjs e2e/walk/views.spec.ts
  --project=touch`); `e2e/walk/compare.spec.ts` becomes the Leader + pins walk, in the same file count. PNGs on
  the report branch.
- **Chromium:** check `chromium.launch()` after `npm ci` and never install it. Without it the report says
  "playwright not run", never green, and lists the walks and screenshots the desk owes before the landing.
- **Must not regress (the spec's list, `:210–233`), each a fact:** a pair is read only on shared cells;
  `comparable` and its note reach every row; every Δ names its floor; a pin keeps its own mask; `?` under a
  changed setup (`withdrawnUnder`), fed by the fork draft; order is served, never re-sorted.
- **At the tip, once:** `python scripts/gate.py --web` (lockfile, eslint, vitest, vite-build, tsc, playwright:
  each named in the report), the full gate, and `python scripts/gate.py --against <BASE>`: every behaviour key,
  decision, request, `WORLD` and the landing key UNMOVED; `SERVED_CONTRACT` (old: your base's
  `served_contract.py:4`) and the evidence schemas moved, named; the steps read's cell-beat `arm` moved as a value
  (null → its arm), named; nothing else served moved; `--only surface-ledger`: no row raised. A playwright red on `cold/launch.spec.ts` or
  `walk/account.spec.ts` is re-run once and named.
- **Counts:** the vitest test count before → after (it falls) and its wall; +added/−deleted per link over
  `webapp` and over `promptpotter`, generated apart.

## Symptoms (a smell in a file you own is FIXED and listed; one in a file you do not own is named with its root)
- `searchpoint/SubjectDiff.tsx` infers a leaf's keyspace from its key's spelling: R24's standing row, named.
- `ComparePane.tsx` composes statistics paragraphs in the browser: link 1b's `Said` rows close them; none is left.
- `time-ray.ts::placeSteps` (`:94`) and `armAt` mint a candidate's address from a step's path and (round, arm):
  a step serving its arm's address would retire both. R24's root (the browser derives nothing); `time-ray.ts`
  is outside Owns: named, not built.
- `SearchpointPanels.tsx:224` joins by label (`findIndex`) and `:253` sorts in the browser; `ComparePane.tsx:87`
  sorts roots for a key: the served order and rank close them; `git grep -cE 'findIndex|\.sort\(' --
  webapp/components/compare webapp/components/searchpoint ':!*/__tests__/*'` 3 in 2 → 0.
- `e2e/harness.ts::command` is a second sender of `/commands/{kind}`: if link 4's walk needs a fork, use it as
  it is and name it.

**Rows closed, R26:** Compare's map falls back to the top campaign · A steer fork's second prompt edit reverts
its first · A lens equal to the viewed cycle's served criterion is still sent. The R26 section and index row go with
them; R26 joins "Done, no heading:". **R24:** An arm's walking cycle is not served (both
halves) · A subject copies its address.
**Push:** `arc/r26d-compare-into-leader`; `wip/r26d-compare-into-leader` after every commit.
**Report** (branch `out/r26d-compare-into-leader-report`, file `report.md`, ≤400 words): per link the commit
and +added/−deleted (`webapp` and `promptpotter` apart, generated apart); each probe before → after; each fact
red → green (keep-facts named); `SERVED_CONTRACT` old → new and the schemas moved; the five doors for links 1a
and 1b; whether a `costLane` or round-label line had moved from what this brief cites; the test count; the web gate per check; the screenshots' names or "playwright not
run"; the roadmap lines to drop. Appendices: Rows closed (titles, R26 and R24 apart), the sentences moved to
`Said` rows, Symptoms, holders added to Owns.
