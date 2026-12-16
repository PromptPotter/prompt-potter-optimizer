# r24e-browser-derives-nothing-2: a cursor names the landing it was counted under; a press is served by the lay its act runs; a start is priced on what it opens

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/scn/r24d-bdn` as you fetch it (no fixed sha: the lander re-freezes it on
release/next after `arc/r24d` lands) = release/next plus h24d's holdout commits (`scripts/offline_run.py`'s leg
`potter/served-presses`, `tests/journeys/test_served_presses.py`). **<REL>** is
`git merge-base origin/scn/r24d-bdn origin/release/next`. The WAITS-ON checks below say whether the freeze was
redone; if one fails, stop and build nothing.
Every `path:line` and count below was read at `eb462f61a` (`origin/arc/r24d`: r24d-bdn links 1, 3, 4, 5, 6 on
`838b8db73`); the judge files were read at `origin/scn/r24d-bdn` as it stood on `838b8db73`. Your census re-reads
each at <BASE> and reports any that moved.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) and `briefs/RUNNER.md` bind you; where they
differ, this brief wins. **It differs in eight ways:**
1. **You are the second half of one chain.** `briefs/r24d-browser-derives-nothing.md` is your predecessor's brief and
   `git show origin/out/r24d-report:report.md` its report: read both whole. Its links 2, 7 and 8 stopped on stop-ifs
   that are now decided (§ ROOT); they are your links 1, 4 and 5. Where this brief says "as r24d's link N", that
   link's Owns, Change and Probes bind you unchanged, bar what this brief replaces. Commit subjects name
   `r24e link N`.
2. You file NO ledger row, and `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` and `CHANGELOG.md` are the
   lander's: the report carries their lines verbatim.
3. `gate.py --against` takes a REVISION, and yours is **`<REL>`, never `<BASE>`**:
   `python scripts/gate.py --against <REL>`. It always checks the files a run derives and names the first moved
   entry (`--derived` is gone). `potter/served-presses` reads `no base` there by design (the leg is the holdout's).
4. No xdist, no WSL gate. The co-author line names the model you run as. No paid call.
5. Save every ~20 minutes: a `wip:` commit pushed to `wip/r24e`.
6. `scripts/complexity_ledger.py::BASELINE` and every generated file (`webapp/lib/api/types.generated.ts`,
   `webapp/lib/served-values.generated.ts`, `served_contract.py`, `docs/specs/*.generated.*`) you regenerate on your
   branch by its script, never by hand; the lander regenerates each after the cherry-pick and never merges your
   hunk. The report names each BASELINE row moved and the reason for any raise. `p_served` never rises: a served
   part left with no reader by name leaves the served model in the commit that orphans it.
7. **Two files are shared, each with one chain running beside you:**
   - `promptpotter/application/hierarchy_subtree.py` with **r02b**. Yours: `_descent`'s `GeneSource(` build
     (`:289-292`), `_candidate`'s facts (`:630-672`) and what `_Candidate` holds of a label. Theirs: `_Hang`,
     `_Build._hang`, `_Build.holding`, `unplaced_reason`, `inner_host`. Never a line of theirs.
   - `docs/developer/stable-api.md` with **r10b**. Yours: § The event stream only. Theirs: `:69`.
     `scripts/build_specs.py` is r10b's too, so **you never edit it**: its line `:50` ("gap recovery; no replay",
     which link 1 makes false) is the lander's hunk, carried in the report; you only run the script.
     `application/maintenance/landing.py` is r10b's as well (it edits `complete_registries`): link 1 **reads** the
     two stamp writes there (`apply_landing`'s `:560-561`, `walk_steps`' `:635-636`) and edits no line of the file.
   With r16b (spend: `spend_book.py`, `scoring/turns.py`, `backend.py`, `domain/money_fold.py`,
   `domain/spend_rollup.py`) and r30h (judge files) you share none: a link that seems to need one of their files
   stops, named.
8. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`, nor add or change a scenario.

**NOT LANDED:** `git grep -c "since" -- promptpotter/infrastructure/projections/event_stream.py` prints nothing,
`git grep -c "press" -- promptpotter/application/pipeline_responses.py` prints nothing, and
`git grep -c "start-preview" -- promptpotter/application/read_params.py` prints nothing.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24e origin/scn/r24d-bdn`. If `origin/wip/r24e` exists,
continue from it instead (common.md § successor). Push only `wip/r24e`, `arc/r24e`, `out/r24e-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you, named):**
- the freeze was redone on release/next: `git rev-list --count <REL>..origin/scn/r24d-bdn` prints 2 (h24d's two
  holdout commits and nothing else) and `git diff --stat <REL> <BASE> -- promptpotter webapp` is empty. The three
  greps of the next line then say r24d is under it: at a stale freeze they print nothing.
- r24d's five links are under it: `git grep -c partial_panel -- promptpotter/domain/arm_reading.py` ≥ 1,
  `git grep -c CYCLE_MINT_INFO -- promptpotter/domain/hierarchy.py` ≥ 1 and
  `git grep -c "wide" -- webapp/components/ui/DataTable.tsx` ≥ 1.
- h24d's holdout is under it: `git grep -cw SERVED_PRESSES -- scripts/offline_run.py` ≥ 1 and
  `git grep -c "def test_" -- tests/journeys/test_served_presses.py` prints 2.
  **Two facts read red at <BASE> on purpose**, both on leg `potter/served-presses`: "a fork press is the ask's moves
  and nothing else" (link 4 turns it green) and "a start press is priced on the keys it mints" (link 5). Any other
  red at base stops you, named.
- The census records at <BASE>: the landing key (`promptpotter/infrastructure/landing_key.json` `key`),
  `SERVED_CONTRACT` (`promptpotter/presentation/api/served_contract.py`), and `python scripts/complexity_ledger.py`'s
  `p_served`, `p_unread_fields`, `p_reads`, `test_facts`, `test_lines`.

**Every link ends the same way:** `python scripts/gate.py --changed` green, one commit whose subject names
`r24e link N` and whose body keeps common.md's form (three one-line bullets, under 1000 characters: probes before →
after; the ledger lines the report carries; smells fixed), then `git push origin arc/r24e:refs/heads/wip/r24e`. A
resume starts at the first link `git log --oneline origin/wip/r24e` lacks.

**ROOT.** R24 (`docs/specs/code-debt-cleanup.md` § R24 · One wire model per subject; a surface words nothing; a
served field has a reader), its clause **"the server serves the number, word or body; the client reads it through
the generated contract; the browser derives nothing"**, and the 2026-12-13 decision beside it (roadmap § Forks: the
acted-on fields are shown everywhere; on a phone they fold into a details row). r24d moved five of the browser's
facts to the server and stopped on three, each because the server-side owner of the fact had the wrong shape. Each
is decided by the root rule; you ask nothing more:
1. **A cursor names what it counts** (r24d link 2). `sequence` counts lines of one ledger *as it was written*, and
   a landing writes a ledger again: every step that writes a ledger whole (`maintenance/steps.py::_mend_ledgers`
   `:105-148`; `:61` `_renamed_ledgers`; `:803`, `:994`, `:1058`, `:2117`), and a mend may drop lines under a kept
   cycle id. All are steps, and a landing already re-bases every on-disk holder of an offset (`_mend_ledgers`
   re-points `forked_at_offset`, `:118-120`); the browser's cursor is the one holder off disk. **The step's drop is not the wrong shape:** each drop
   translates a line whose fact moved to another file or whose kind the key retired (`steps.py:697-703` a ceiling
   moves to the book; `:1093-1095` a `fork_cut` its mint already files; `:1960-1968` a wiped fork's take). Keeping
   such a line would have the code read a retired kind, a second shape, so a landing step shortens a ledger by
   right and an offset is positional within one landing. `steps.py` is not yours. No other path was found that
   makes a ledger again under a kept address: a campaign id is drawn at random and never one a deleted campaign
   held (`campaign_store.py::claim_campaign_id` `:218-228`), and a fork's id hashes its stamp
   (`bench/fork.py:59`); the census re-checks it (b). So a `sequence` is valid within one landing, and the served cursor is
   `sequence` **and the landing it was counted under**: a cursor of another landing is answered a snapshot. The
   landing is the root's, a global, and is named as one (`landing`), never as a fact of this ledger.
2. **The lay answers its steer** (r24d link 7). The steer's refusal is raised inside the act's lay
   (`launching.py::fork_laid` `:130-131`) while the money's is answered (`fork_refusal` `:149-155`: "answered, never
   raised: its handler raises it at the ask, its preview serves it"). The lay itself answers: one def returns the
   steer's verdict and either its refusal or the lay; `fork_laid` is its raising read for the act, and the preview
   reads the answer once and never calls `fork_laid`.
3. **A start is priced on what it opens** (r24d link 8). `price_head_to_head` (`head_to_head_price.py:138`) reads a
   stored dataset by name; a draft's Start opens the draft (`launching.py::_checkin_served`,
   `pipeline_resolve.py::DraftSource` `:275`). The price reads the source its start opens.

**Rows in** (R24's bullets; each closed or cut by the link named):

| R24 bullet | Link | After this chain |
|---|---|---|
| roadmap § Forks: `StampedEnvelope.sequence` is served and read by no one (DECIDED 2026-12-15) | 1 | gone |
| r24d symptom: the wide-fold breakpoint reads the viewport, not the pane (the 12-13 decision's intent) | 2 | gone |
| r24d symptom: `FitnessRankSummary.tsx`'s `rank-*` classes have no CSS | 2 | gone |
| Candidates and node-surface keep words for served sets: `lineage-tree.ts`'s link notes | 3 | cut to `FACET_LABEL` |
| A derivation the browser runs…: `searchpoint/SteerForkPanel.tsx::editOf` | 4 | gone |
| A derivation the browser runs…: `ingest/HeadToHeadArms.tsx::pricePlan` and `startOptions` | 5 | gone; "Command bodies" empty, the sub-list deleted |
| EP 08 wording: the JSON `--set` refusal's cite | census | cite corrected or the item struck (§ Census f) |

**Rows staying** (each with the reason the ledger keeps and the chain that closes it):
- **`lib/format.ts::fmtMetric` and the unit formatters: split to chain r24f** (WAITS-ON r24e and r16b landed). The
  fact (`webapp/lib/__tests__/format.test.ts` over `estimate-words.generated.json`) pins `fmtUnit`, `fmtLift`,
  `numberIn` and `fixed` to Python's `paired_reading.py::level_text`, so it goes only when every caller does: 50
  use lines in 28 files at `eb462f61a` (`git grep -n "fmtUnit(\|fmtUsd(\|fmtLift(\|fmtMetric(" -- webapp
  ':!webapp/lib/format.ts' ':!*.generated.*' ':!*test*'`). A partial move closes nothing. They sort three ways:
  served floats printed bare (≈ 35: spend and money, fitness scalars, span seconds and tokens, variance parts),
  numbers the browser computes (`HeadToHeadVerdict.tsx:99` a lift per dollar; `paired-reading.ts:26-27`;
  `candidate-views.ts:24`), and plotted series' hovers (`CandidatesPane.tsx:317`, `EvidenceCharts.tsx:58`,
  `Forest.tsx:102,144,353,357`). The served-float class sits on the spend models r16b is rewriting
  (`domain/spend_rollup.py`, `domain/money_fold.py`): more than one shared file with a running chain, so it waits
  on r16b. r24f's rule: a measured level or lift is served as an `Estimate` and read by `point`; a figure line is
  a `Said`; no `_text` twin per field. Its files: those 28, the served models behind them, `lib/format.ts`,
  `format.test.ts`, the JSON, `scripts/build_ts_types.py::_estimate_words`; the gate graph's `_ESTIMATE_WORDS`
  (`scripts/gatehouse/graph.py:64`, a judge file) is its lander's line. **You open `lib/format.ts` in no link**;
  link 3 deletes one caller (`lineage-tree.ts:55`).
- **The `lib/ids.ts` parsers: split to chain r24g** (WAITS-ON r24e landed; one operator decision, § Questions 1).
  `pathOfAddress`, `cycleAddressOf` and `ownerOfAddress` split a SERVED address because every cycle read's route
  takes `campaign_id`/`cycle_id`/`descend` (`read_params.py::_CycleRead`). What closes them is the route taking
  the served address, the root of R24 § "A dataset-cells read holds its own address"; that moves the two routes
  `stable-api.md` § 6 and § 7b call permanent, and every judge read that builds a cycle read by its ids
  (`tests/journeys/served_leg.py`). r24g's files: `read_params.py::_CycleRead`, `DatasetCellsParams`,
  `domain/command_payloads.py::CycleAddressed` if a command is addressed alike, `webapp/lib/ids.ts`, `address.ts`,
  `api/reads.ts`, `state/workspace.tsx`, the 23 use lines; a judge chain re-points the legs' reads first. The
  lander moves the ledger line under that bullet (§ Report). You delete one site: link 1's
  `useCycleEvents.ts:31`.
- **`node-surface/L1Variants.tsx`'s quote join: R10's last row, chain r10c** (as r24d's brief). You never open
  `L1Variants.tsx` or `NodePane.tsx`.
- **`SnippetLibrary.tsx::FACET_LABEL`** rides NODEUI (a client-only set; no link opens the file).
- **EP 08's other four strings** (the stop box's `repr`, "0 candidates on 40 cells", the `\\?\` prefix, "identical
  origin already run") sit in files no link opens (`views/render/primitives.py`, `views/render/ansi.py`,
  `config/paths.py`, `domain/phase_acts.py`). If a link opens one, fix the string there and report it struck.
- Every other R24 bullet (dataset-cells address, nullable Delete, `LeafKind`, check-in readout, readout blocks,
  `:.4f`, jobs shapes, draft wire, GEPA composite, pair config diff, `p_served`) is not this clause's.

## Proof, tests and the holdouts
- **No new test.** Each link proves itself by its probes, `gate.py --changed`, the legs and `--against`. Links 4 and
  5 DELETE the webapp facts pinning the mechanisms they replace.
- **Links 4 and 5 are judged by h24d's leg `potter/served-presses`** (`scripts/offline_run.py::run_served_presses`,
  its `read.json`): fact 1 (three fork asks) and fact 2 (four start asks). Read the builder and both rules before
  link 4: the leg posts `ForkCyclePayload.model_dump(mode="json")` whole to the fork preview and a
  `StartCheckinPayload` dump plus `arms` (and `head_to_head_id`) to `POST /drafts/{draft_id}/start-preview`, and
  reads `steer`, `press`, `price`, `unsent`. Those names are fixed.
- **Link 1's holdout is judge chain h24e's**: "a tail resumed on a cursor of its landing serves exactly the lines
  past it, none twice, no snapshot; a cursor of another landing is answered a snapshot". You build link 1
  regardless; the order is the lander's (§ Lander's checks 3). **A ledger shortened by a real step under a kept id
  is held by no leg** until judge chain h24f (WAITS-ON h10b's committed step home and this link landed): link 1's
  Proof (c) is its only run, so run it and report it whole.
- **Scratch proofs** (run, counts in the report, nothing committed): link 1's three walks; link 4's press over
  each leg's fork-able candidates.

## Symptoms at BASE (read before link 1)
1. `event_stream.py:35,44`: a snapshot's `sequence` is `at_offset + 1` (the NEXT line), a record frame's its OWN
   offset. Link 1.
2. `event_stream.py:45`: "a ledger that restarted below the cursor" is told by `self._line < stood` alone, so a
   ledger made again and regrown past the cursor between two ticks is read as the same one. Link 1 replaces the
   test with the landing.
3. `cycle_reads.py::cycle_event_frames`: a snapshot kind out of `read_new` is yielded with `payload=None`, though
   `CycleFrame` says a snapshot's payload is the dashboard. Link 1.
4. `webapp/lib/live-stream.ts:49-52`: on a drop the browser retries the URL the `EventSource` was built with.
   Link 1 (the door owns every reopen).
5. `launching.py:157-171`: `fork_preview` asks `steer_verdict` itself, then `fork_laid` asks it again and raises
   what the preview just answered. Link 4.
6. `head_to_head_price.py:73`: `HeadToHeadPrice.heads` is typed `list[MintHeadToHeadPayload]` ("dispatched, it mints
   its arms"); priced for a draft under the draft's label it would be a body that mints the stored dataset of that
   name. Link 5.
7. `ui/DataTable.module.css:104`: `@media (min-width: 640px)` reads the viewport. The `column` container its
   siblings query is the shell's (`webapp/app/styles/domains/shell.css:5` `.main`, `:8` `.view`), not the pane's:
   the Ability table sits in `LeaderPane.tsx:66-72`'s `detail=`, which a view of 880px or more lays as a
   `minmax(360px, 2fr)` track (`ui/Pane.module.css:93-95`), so at 1280×800 neither the viewport nor `column` reads
   the track's ~430px. `:115` ellipsizes a `wide` cell on the grid line. Link 2.
8. `hierarchy_subtree.py:664`: a candidate's label is read off its reading inside `_candidate`, so no other def
   can name a candidate (r24d link 6's stop). Link 3.

## The keys
- **L (landing key): unmoved at every link.** No hashed shape changes: link 1 changes a frame and a read's params,
  never a record; links 4 and 5 change READ params and answers; `ForkCyclePayload`, `CycleStart`,
  `StartCheckinPayload`, `ArmRequest`, `HeadToHeadRequest` and `MintHeadToHeadPayload` are posted unchanged.
  **Stop-if (every link):** the key moves → stop that link and report the model.
- **T (treatment digests): unmoved.** `python scripts/offline_run.py --digests` at base and tip match line for line.
- **P (`SERVED_CONTRACT`): moves at links 1, 3, 4, 5**, regenerated each time; at link 2 always
  (`partial_panel`'s description). Name each value before → after in the report.
- **B / decisions:** no optimizer decision and no request moves: `gate.py --against <REL>` prints every leg's
  trace `UNMOVED`, and **no derived file is expected to move**: r24d deleted `CandidateFacts.fate` and reshaped
  `LensShift` under the same check and all 84 legs read `derived UNMOVED`, link 1 changes a frame no leg files,
  and links 4 and 5 change reads only `potter/served-presses` asks. That leg reads `no base` at every link (the
  holdout's leg, absent at <REL>); its move is the two facts turning green, quoted before → after from its
  `read.json` (each ask's refusal replaced by its answer). Any moved entry on another leg is named with its first
  moved entry and explained by a key this chain adds or takes out (`donor_note`, `GeneSource.note`, the parts link
  3 removes), or it is a failed proof. Link 2: if `--against <REL>` names `potter/capped` (or a sibling capped leg)
  moved, its first moved entry must be `partial_panel` false → true on a short arm with null `end`; any other entry
  is a failed proof. L unmoved (a computed field; `walked_short` stays).

## The trial (the planner's)
The planner ran no code for this brief. r24d's planner trialled link 1's resume rule (its brief § The trial: 55 offsets
over `potter/crossed-resumed`'s cycle, the off-by-one real, `since` past the head a snapshot), and h24d's judge
echoed link 4's wire (its report § Echoes: an uncut echo and an empty start each read red under some clause).
**Link 1's `landing` is read, not run** (no leg home was at the planner's desk): each `_mend_ledgers` drop site
and what it translates; both stamp writers (`landing.py:560-561`, `:635-636`), each stamping a fresh `at`; the
stamp's reach from the read (`cycle.stores.jobs_dir`); the two id mints that rule out a re-mint under a kept
address (`claim_campaign_id`, `bench/fork.py:59`); outside `steps.py` the one whole-file line writer under
`store/` and `application/` is `maintenance/migration.py:91`, the steps' own, and `jobs/reaper.py:39` and
`campaign_store.py:442` delete an inner tree only once its owner is gone. Proof (c) is its first run: do it
before you build the hook.

## Order
1 is the stream. 2 is draw-only bar one served boolean's rule (`partial_panel`); 3 is word-only. 4 and 5 are the command bodies, each with its own stop-ifs,
so 1-3 stay a landable green prefix.

## Census (no commit; its output opens the report)
For each link: `git grep -n` every symbol under its Owns at <BASE> (counts beside the ones below), each probe's
"before". Also:
(a) the names this brief introduces are free: `git grep -nE "start-preview|start_preview|donor_note" --
promptpotter webapp` prints nothing, and no frame, read param or served model holds a field `landing`
(`git grep -nwE "landing: (str|int)" -- promptpotter/domain promptpotter/application/read_params.py
promptpotter/application/cycle_reads.py`); a taken one stops link 1 (the name is the lead's decision), another is
renamed here and said in the report;
(b) **every writer of a cycle's ledger that is not an append**, and every path that makes one again under a kept
address: `git grep -nE "write_lines|rmtree_robust|unlink" -- promptpotter/infrastructure/store
promptpotter/application` read against `CycleLayout.ledger`, inner trees (`.inner/`,
`campaign_store.py::delete_inner_tree`) included. The brief knows landing steps alone; any other is link 1's
stop-if 1. Record too that for a cycle read through `descend`, `cycle.stores.jobs_dir` is the root's
(`stores.py:108-109`);
(c) whether a viewed cycle's ledger can hold no line (r24d census b: yes, the dir is made before the first append);
(d) Chromium: `ls ~/.cache/ms-playwright 2>/dev/null` and `npx --no-install playwright --version`; if either is
missing you shoot nothing and install nothing (§ Lander's checks lists the shots);
(e) what the terminal prints for a `RefusalError` built from a served `Refusal` against the `NotFoundError` the
act raises today (`launching.py:131`), for link 4;
(f) EP 08: the JSON `--set` refusal. `git grep -n "JSON" -- promptpotter/presentation/cli/commands/launch.py`
names none; `presentation/cli/main.py:554` only describes the spelling. Find the def that refuses a `--set` or
`--steer` value it cannot read (`domain/campaign_config.py::LaidSpan.typed` and what raises under it). If it words
JSON by hand in a file link 4 opens, reword it there as a served refusal row and report the item struck; else the
report carries the corrected cite (file and def), or "no such refusal prints: strike the item" with the grep;
(g) link 4: for one leg's crown, that each served non-prompt row's `value`
(`CampaignPipelineParams(at=<candidate address>).node_config_schema`) equals the candidate's laid value in its
declared type, dotted keys (`output_schema_descriptions.answer`) and list values included; a row that differs is
link 4's stop-if 2;
(h) link 5: whether the terminal can start a draft with arms (`presentation/cli/commands/launch.py::_checkin` and
its callers); if it can, it posts the served press too (§ Link 5).

## Link 1: the events read resumes after a sequence of its landing
**Decision.** As r24d's link 2 (`since`, never `Last-Event-ID`; a frame's `sequence` is the offset of the last line
it stands on, the snapshot's too; the door owns every reopen), with its stop-if 2 closed: **a frame names the
landing its `sequence` was counted under, a resume names both, and a cursor of another landing is answered as no
cursor.**

**The landing.** `landing`: a short `stable_hash` of the data root's landed stamp as filed, its raw text
(`infrastructure/landed.py::landed_stamp(cycle.stores.jobs_dir)`, `read_text_optional`; `stores.py:108` hands the
dir), read by `cycle_event_frames` each time the tail reads a head and handed to the tail as a value. Every
landing writes the stamp anew, whatever it kept (`maintenance/landing.py:560-561`, `:635-636`: its `at`, and a
null `key` where a walk was cut short), so every rewrite of a ledger moves it; a root never landed has none, and
its `landing` is the hash of none. Never this code's `landing_key()`: an older server over a root landed past it
would vouch for a cursor the landing ended. Never the stamp's parsed shape (`LandedAs` is lax on purpose). The
cost is one snapshot per open tab after each landing. **One identity:** nothing else is hashed in, in-run or
later (stop-if 1).

**Who gets the cursor.** It is two fields of the one read row. A streamed read's route is its only door
(`application/host_surface.py::_answers_once` `:181-183` keeps every streamed read out of `HOST_TOOLS`, and no CLI
verb names `CYCLE_EVENTS`), and the webapp is its only client: the REST route and the webapp get the cursor; the
CLI, `/potter-run`, the embedded run and MCP hold no events read and get none. r24d's "reaches REST, MCP and the
CLI as every `ReadParams` row does" is false and does not stand. That is no parity gap of this root: those four
follow a run off the same ledger by the readout and the step window, which resume by offset on disk. Add no CLI
or host spelling, and file no row.

**Owns.** Everything r24d's link 2 owns (`event_stream.py::CycleLedgerTail`, holder `cycle_reads.py`;
`cycle_reads.py::cycle_event_frames`, `_snapshot`, `CycleFrame`; `read_params.py::CycleEventsParams` `:658-674`;
`domain/projection_envelope.py::ProjectionEnvelope`; `webapp/lib/live-stream.ts::openLiveStream`, holders
`useCycleEvents.ts`, `read-cache.ts`; `webapp/lib/hooks/useCycleEvents.ts`; `webapp/lib/__tests__/fake-stream.ts`
and the tests that stub it, only where the door's signature moves them; `docs/developer/stable-api.md` § The event
stream; `webapp/lib/CLAUDE.md`'s stream line; generated specs and types; BASELINE's `p_unread_fields`), **less
`scripts/build_specs.py:50`** (house rule 7: the lander's hunk).

**Change** (r24d's link 2 § Change stands; these lines replace or add to it).
- `ProjectionEnvelope.landing: str`, described ("the landing the root stood under when this frame was read: a
  landing may rewrite any ledger, so a `sequence` is valid within one"), on every frame. `sequence` is
  `int | None`, null where the ledger holds no line (census c).
- `CycleEventsParams.since: int | None` (`ge=0`) and `landing: str | None`, both or neither (a validator; a
  `since` without its landing is refused as input, never guessed).
- `CycleLedgerTail`: opened on a cursor of the root's landing, its cursor starts at `since + 1` and no snapshot
  is read; on a cursor of another landing it opens as with none. `read_new` takes the landing read with its head
  and answers a snapshot whenever that is not the one its cursor was counted under; that one rule replaces
  `self._line < stood` (Symptom 2). r24d's "a `since` past the head answers a snapshot" rode on the rule that
  goes: a `since` past the head under its own landing is a cursor no frame ever served, and answers nothing
  until the ledger grows past it.
- `cycle_event_frames`: every snapshot kind, the leading one and one out of `read_new`, goes through `_snapshot`'s
  payload build (Symptom 3).
- `useCycleEvents`: one ref holds the newest frame's `sequence` and `landing` (read by name: `p_unread_fields`
  falls by this read); the URL thunk passes both or neither; a path change clears it. The browser never compares
  landings: it sends what it read.
- `stable-api.md` § The event stream, items 1, 2 and 4 as r24d's link 2 says, plus: a cursor is `sequence` and
  `landing` together, valid within one landing; a cursor of another landing is answered a fresh snapshot; a gap
  is recovered by a reopen without a cursor.

**Probes.** `python scripts/complexity_ledger.py | grep p_unread_fields` falls by one.
`git grep -c "sequence" -- webapp/lib/hooks/useCycleEvents.ts` nothing → ≥ 1.
`git grep -cw "landing" -- promptpotter/infrastructure/projections/event_stream.py` nothing → ≥ 1.
`git grep -c "_line < stood" -- promptpotter/infrastructure/projections/event_stream.py` 1 → nothing.
`git grep -c "No replay" -- docs/developer/stable-api.md` 1 → nothing.

**Proof (scratch, counts in the report).** On each leg's copied home, one cycle with ≥ 20 ledger lines: (a) r24d's
resume walk (for every `k` in `S-10 … S`, a tail opened on `(k, landing)` yields exactly the offsets
`k+1 … head`, in order, none twice, no snapshot; `since = head` yields nothing); (b) the same `k` with any other
landing yields one snapshot first, stamped the head; (c) on the copy, one line under `S-5` dropped and the stamp
rewritten as a landing writes it (a real step's effect, by hand in scratch: a landing of a root already at this
key rewrites no ledger): the old cursor yields a snapshot, never a record line, and the frames' `landing`
differs. Report the cycle, `S`, both landings and the counts. (c) is the only run of this case until h24f.

**Stop-if.** (1) Census (b) finds any path but a landing step that makes a ledger again under a kept address:
stop and report the def. The identity is one fact; a second is a decision, never hashed in here. (2) A landing
that rewrites a ledger is found that writes no stamp: stop and report it; that landing is the defect.

**The lander's hunk (report, verbatim).** `scripts/build_specs.py:50`: "gap recovery; no replay" becomes the
resume (`since` and `landing`, never `Last-Event-ID`), and the AsyncAPI spec is regenerated.

**Ledger line (report).** None in `code-debt-cleanup.md` beyond R24's header probe (`p_unread_fields`, the measured
figure). The roadmap fork's deletion is the lander's.

## Link 2: a wide cell is shown whole wherever its table is laid; a rank mark's ink is served
**Decision (roadmap § Forks, 2026-12-13: acted-on fields are shown everywhere).** r24d's fold reads the viewport,
and the shell's `column` container would read the view (Symptom 7); the box that cuts θ's caveat is the table's
own. A `wide` column is the acted-on text: it is never ellipsized, and its row folds by the width of the table's
own box.

**Owns.** `webapp/components/ui/DataTable.module.css` (`:84-121`), `ui/DataTable.tsx` only if a class moves;
`webapp/components/candidates/FitnessRankSummary.tsx` (`:33,39,53`); `domain/hierarchy.py::RANK_MOVE_INFO`
(`:57-63`, holders `rank_moves` `:360-362` and the generated served values) only if the tone is served;
`webapp/components/measurements/columns.tsx` (`:63`); `domain/arm_reading.py::ArmReading.partial_panel`
(`:259-262`; its one reader `candidates/series.ts:151`, read, not edited). `ArmReading.walked_short` stays (reader
`node-surface/MeasurementRun.tsx:95`). `domain/round.py:284` (`is_partial=reading.samples.short and reading.end !=
"locked_in"`) is the rank's own rule (a lock-in is short and not partial): read, never edited or folded into
`partial_panel`; a move there moves a decision.

**Added by the lander (r24d's desk shots, 12-16).**
- The lift column is laid `minmax(0, 2fr)` (`measurements/columns.tsx:63`), so in Leader roster at 390×844 and in
  Pairwise at both 390×844 and 1280×800 it lays 0 px wide and its cells are not drawn at all. It was the same at
  r24d's base. A lift is an acted-on figure. Its track becomes `minmax(<N>ch, 2fr)`, N the widest lift the leg
  draws at `--text-sm` (point, interval, reference word), measured in census (d) and stated in the report (about
  22ch; the critic's estimate, unmeasured). Never `auto` or `min-content`: each row is its own grid
  (`DataTable.module.css:13-23,37-45`), as `candidate`'s `minmax(10ch, 2fr)` (`columns.tsx:40`). The table scrolls
  sideways past its box as it already does. The same zero floor at `MeasurementsPane.tsx:144` (Predicted,
  ellipsized text) is not this fact: leave it.
- One fact has two definitions in one file. `ArmReading.partial_panel` is `measuring or walked_short`
  (`arm_reading.py:259-262`), while `ArmSamples.short` (`:121-123`, read by `count` `:138`) is "its own walks
  drew fewer cells than asked". On leg `potter/capped`, C2.1 is served as "Partial panel 6/20" with
  `partial_panel` false, so its bar is drawn full. Decided: `partial_panel` reads `samples.short` (or
  `measuring`), one definition, not a second; its description becomes "SERVED: it holds less than its panel: still
  measuring, or its own walks drew fewer cells than asked." `ArmReading.walked_short` stays:
  `MeasurementRun.tsx:95` reads it. `partial_panel` stays by name: this brief's WAITS-ON and h24e's grep it.
  Census: print C2.1's `state`, `end`, `samples.own`/`expected` and its walk's `stopped` on `potter/capped`.
  Expected: `measured`, `end` null, 6/20, `budget` (`application/scoring/arm_states.py:116-117` seals a
  budget-ended walk as run whole). Carry under Symptoms, verbatim, for the lander: "an arm whose walk a cap ended has
  no `end`; `ArmReading.end`'s description is false for it". Do not add an `ArmEnd`: that moves L. `count`'s "— a
  partial panel, not a verdict." is said of a locked-in arm too (`:140`): Symptoms, not reworded here.

**Change.**
- `DataTable`'s root is its own container (`container-type: inline-size`, as `ui/Plot.module.css:3` with its
  unnamed query `:114`) and the fold's breakpoint is `@container (min-width: 640px)`: one breakpoint, read off the
  table's box, in every holder. A `wide` cell wraps on the grid line too (`.td.wide:not(.wrap)`'s ellipsis goes).
- `rank-up`, `rank-down`, `rank-unchanged` and `rank-${m.key}` name no rule anywhere (`git grep -n "rank-" --
  webapp/app/styles webapp/components` finds `.rank-candidates` alone). The mark's ink is the served tone: a
  `Said`'s `tone` where the line is one (`shift.moves`), and a `tone` on `RankMoveInfo` for the per-candidate mark,
  drawn with the `tone-*` classes the app already has. Delete the dead class names.

**Probes.** `git grep -c "@media (min-width: 640px)" -- webapp/components/ui/DataTable.module.css` 1 → nothing.
`git grep -c "container-type" -- webapp/components/ui/DataTable.module.css` nothing → 1.
`git grep -cE "rank-(up|down|unchanged|\$)" -- webapp/components/candidates/FitnessRankSummary.tsx` 3 → nothing.
`git grep -c "minmax(0" -- webapp/components/measurements/columns.tsx` 1 → nothing;
`git grep -cE "minmax\([0-9]+ch, 2fr\)" -- webapp/components/measurements/columns.tsx` 1 → 2.
`git grep -c "self.walked_short" -- promptpotter/domain/arm_reading.py` 1 → nothing;
`git grep -c "self.samples.short" -- promptpotter/domain/arm_reading.py` nothing → 1;
`git grep -c "walked_short" -- webapp/components/node-surface/MeasurementRun.tsx` 1 → 1.

**Proof.** `gate.py --changed`; shots (census d), each on leg `potter/capped`: Leader → Evidence → Ability (θ) at
390×844 (the phone) and at 1280×800 with one view, where the table sits in `LeaderPane`'s detail track
(`LeaderPane.tsx:66-72`, about 430px): the caveat whole and the ruler folded under its subject in both; one shot
where the table's box is 640px or more (`MeasurementsPane`): its rows on the grid line, wide cells wrapped;
Candidates under a `score:` lens: the marks inked; Leader roster at 390×844 and Pairwise at both sizes, each shot
scrolled to the lift column: report the cell's drawn width (≥ its floor) and `scrollWidth ≤ clientWidth` (no clip);
the `potter/capped` C2.1 arm's bar hollow, and its read's `partial_panel` true beside `end` null, quoted.

**Stop-if.** A container on the table's root breaks `ui/Rows.tsx`'s windowing (the virtualizer's measured row):
stop and report it. Census: over every leg's served arms, count old ≠ new `partial_panel` by direction. Any
true → false where `samples.own` is null: stop and report the arm; an unknown count is never "not partial".

**Ledger line (report).** None stands for these two (r24d's symptoms); say both closed.

## Link 3: a link's note is served
**Decision.** As r24d's link 6 § Link notes, with its stop closed: a candidate's label is the candidate's
(`_Candidate`), minted once and read by `_candidate` (`:664`) and by the notes, so a note is built where the facts
are.

**Owns.** `application/hierarchy_subtree.py`: `_Candidate` (its label), `_descent` `:277-292`, `_candidate`
`:630-672` (shared file: house rule 7); `domain/hierarchy.py::CandidateFacts` (`donor`, `donated_loci`),
`GeneSource` `:382-389`; `webapp/components/candidates/lineage-tree.ts:34-60`.

**Change.** `CandidateFacts.donor_note: str | None` ("donor {label} gave {loci}" / "… gave no locus verbatim";
null without a donor) and `GeneSource.note: str | None` ("{locus} resembles {label} ({rate} alike)", the share by
`level_text(similarity, "rate")`; null where `source` is). `descentLinks` keeps WHICH links draw (a giver that is
not the parent, a source the tree lists) and prints the served note. Each part left with no reader by name
(`donated_loci`, `GeneSource.locus`, `similarity`: run the ledger) leaves the served model in this commit; `donor`
and `source` stay (the link's ends).

**Probes.** `git grep -cE 'gave \$\{|resembles \$\{' -- webapp/components/candidates/lineage-tree.ts` 2 → nothing.
`git grep -c "fmtUnit" -- webapp/components/candidates/lineage-tree.ts` 2 → nothing (the import and `:55`).
`git grep -c "label=reading.arm.label" -- promptpotter/application/hierarchy_subtree.py` 1 → nothing.

**Proof.** `gate.py --changed`; L unmoved; on one leg whose tree holds a donor and one that holds a gene source,
the served notes read as the browser worded them at base (quote both pairs in the report); a shot of a donor
link's note (census d).

**Stop-if.** A peer's label needs a reading `_descent` cannot reach without building the peer's `ArmReading` a
second time: stop the link and report what the label is read off.

**Ledger line (report).** Cut R24 § "Candidates and node-surface keep words for served sets" to its `FACET_LABEL`
half (re-test: `git grep -cE "FACET_LABEL" -- webapp/components` is 0).

## Link 4: the fork preview serves the press; the lay answers its steer
**Decision.** As r24d's link 7 (the `LensFork.press` precedent: the preview is asked with `ForkCyclePayload`'s own
field set and answers `press`, its `start` cut to what moved), with its stop-if 5 closed: **the steer's refusal is
answered, never raised, by the lay the preview and the act share.**

**Owns.** Everything r24d's link 7 owns (`launching.py::fork_preview` `:157-171`, holders `read_params.py:800` and
`presentation/cli/commands/launch.py:398` `_confirm_steer`, called at `launch.py:427`;
`read_params.py::ForkPreviewParams` `:782-800`; `pipeline_responses.py::ForkPreviewResponse` `:189-194`;
`webapp/lib/api/reads.ts::forkPreviewRead`; `webapp/components/searchpoint/SteerForkPanel.tsx` and its test;
`node-surface/NodeConfigEditor.tsx:174`'s comment), plus `launching.py::fork_laid` `:127-136` and every holder:
`launching.py:402`, `:421` (the act) and `tests/edges/test_fork.py:28` (re-pointed only where the signature moves
it; the fact stands). Read-only: `application/bench/fork.py`, `pipeline_resolve.py::steer_verdict` `:761`,
`domain/command_payloads.py::ForkCyclePayload`, `domain/records/lineage.py::CycleStart`.

**Change** (r24d's link 7 § Change stands; these lines replace or add to it).
- **The lay itself answers.** One def in `launching.py` returns the steer's verdict and either its refusal
  (today's `NotFoundError("Not found", code="not_found")`, built there and nowhere else) or the lay (`CutRead`,
  `CycleConfig`). `fork_laid` is that def's raising read, for the act (`:402`, `:421`, `test_fork.py:28`).
  `fork_preview` calls the answering def once and calls `fork_laid` never: the steer is asked once per preview
  and once per act. No flag is passed to tell the def which caller it serves.
- `ForkPreviewResponse.refusal` is the steer's or the money's; `press` is null exactly where `steer` is
  `refused`. A refusal the lay raises between the two (`cut_read`, `fork_config`, `select_optimizer`, `:132-134`:
  an unknown candidate, a knob its optimizer does not take) is the read's own error, as at base.
- The terminal: `_confirm_steer` takes the whole payload, asks the same def and hands back the press, which
  `cmd_resume` dispatches. On a null press it raises the served refusal (`domain/refusal.py::RefusalError`) and
  dispatches nothing.
- The cut compares in the declared type against what the fork starts from: the named candidate's own start, or
  with none named what `cut_span` lays at the cut (r24d census g). The leg's `fork_whole` (every served row sent
  back) and `fork_unnamed` (one key at its own value) must each cut to an empty `CycleStart`.

**Probes.** As r24d's link 7, plus `git grep -c "steer_verdict(" -- promptpotter/application/commands/launching.py`
2 → 1, `git grep -c "fork_laid(" -- promptpotter/application/commands/launching.py` 4 → 3 (the preview's call
gone) and `git grep -c 'NotFoundError("Not found", code="not_found")' --
promptpotter/application/commands/launching.py` 1 → 1 (moved, never doubled).

**Proof.** Fact 1 on `potter/served-presses` reads green; r24d's link 7 scratch proof (a), (b), (c) per leg, counts
in the report; `gate.py --changed`; L unmoved.

**Stop-if.** r24d's link 7 stop-ifs 1-4 stand. Its 5 is replaced: (5) census (e) shows the terminal prints other
words for the served refusal than for the raise it replaces: stop and report both texts; the wording is then a
row of the refusal, never a second spelling in the CLI. (6) Census (g) found a served row whose value is not the
candidate's laid value in its declared type: stop and report the row; the cut would then name a key the person
never moved.

**EP 08.** Census (f).

**Ledger line (report).** Strike `searchpoint/SteerForkPanel.tsx::editOf` from R24 § "A derivation the browser runs…".

## Link 5: a draft's Start is one served press, priced on what it opens (last)
**Decision.** As r24d's link 8 (one draft-addressed read, `POST /drafts/{draft_id}/start-preview`, answers `press`,
`unsent` and `price`; `startOptions` and `pricePlan` go), with its stop-if 2 closed: **the price reads the source
its start opens, never a dataset looked up by the draft's label.**

**Owns.** Everything r24d's link 8 owns (`read_params.py`, the new row beside `DraftParams` and
`HeadToHeadPriceParams` `:737-752`; `head_to_head_price.py::price_head_to_head` `:138`, one caller;
`domain/read_inputs.py`; `domain/command_kinds.py::ReadKind`; `presentation/cli/main.py::READ_VERBS`;
`application/views/render/answers.py`; `webapp/lib/api/reads.ts::headToHeadPriceRead`; `webapp/lib/CLAUDE.md`
§ Display-data sources; `webapp/components/ingest/HeadToHeadArms.tsx`, `IngestConversation.tsx` and
`ingest/__tests__/HeadToHeadArms.test.tsx`), plus `head_to_head_price.py::HeadToHeadPrice.heads` `:73` and
`priced_head_to_head` `:181`. Read-only: `pipeline_resolve.py::DraftSource`, `draft_source`, `source_served`,
`draft_pipeline`; `datasets/startability.py::draft_bank`; `launching.py::_checkin_served` (call, never edit:
`cycle_opened` beside it is another fix's).

**Change** (r24d's link 8 § Change stands; these lines replace or add to it).
- `price_head_to_head` prices heads over a launch source: the connector, endpoint, local pipeline, layers and
  bank a start reads. The plan's read hands the stored dataset's (as today); the draft's read hands the draft's
  (`_checkin_served`'s draft, served pipeline and resolution; `draft_source`; `draft_bank`), so an upload, which
  names no stored dataset, prices too. Every `offered_dataset(stores, plan.dataset_name)` read inside the price
  goes to the plan's caller.
- A head is the body whose dispatch mints its arms. For a draft that is the press itself, so
  `HeadToHeadPrice.heads` is typed by what mints (`MintHeadToHeadPayload | StartCheckinPayload`) and the draft's
  price carries its press, never a `mint-head-to-head` under the draft's label (Symptom 6). `priced_head_to_head`
  reads a head's `head_to_head` alone.
- The read's def is `launching.py::start_preview`, beside `fork_preview`: `_checkin_served` is module-private
  (`:562`) and is imported into neither `read_params.py` nor `head_to_head_price.py`. It refuses what Start's own
  read refuses (not found, origin not ready).
- **An unknown price never withholds the press** (architecture §0: unknown, never zero): where no archive row
  prices a cell (`cell_unpriced`) the answer serves `press`, `price` null and that refusal as a served `Refusal`
  beside it (`unpriced`, which carries `cell_unpriced` alone; null where a price is served or no arm was asked),
  and the form says it.
- **A refusal run init owes is not an unknown price.** Where an arm is one run init refuses
  (`pipeline_resolve.py::unrunnable_refusal`, "nothing is priced that run init refuses") the pressed Start would
  meet it, so it is served as the press's refusal with `press` null, link 4's shape (`refusal: Refusal | None`),
  never under `unpriced`.
- Body: the launch's own fields as `start-checkin` takes them, `arms: list[ArmRequest]` (empty: one campaign) and
  `head_to_head_id`, required with an arm and refused without one.
- If census (h) found a terminal Start with arms, it asks this read and posts its press.

**Probes.** As r24d's link 8, plus `git grep -c "offered_dataset" -- promptpotter/application/head_to_head_price.py`
before → one less (the price's own read gone).

**Proof.** Fact 2 on `potter/served-presses` reads green; r24d's link 8 four cases on a leg's draft; one upload
draft (a scratch draft over a leg's rows) priced or served `unpriced` with its press; `gate.py --changed`; L
unmoved; shots (census d): Ingest → Start with 0, 1 and 2 arms and a look-ahead set.

**Stop-if.** r24d's link 8 stop-ifs 1 and 3 stand. (2) The config the price lays for a draft's arm differs from the
one its Start's plan lays (`initialization/mint.py::arm_plans`, an authored origin's override) in a field the price
reads (the models, the split, the seed, a treatment digest's input): stop and report the field; the price would
name another run. (4) The union on `heads` breaks a reader (`answers.py::head_to_head_price`, the MCP row): stop
and report it; never a second price model. (5) `draft_bank` answers none for a draft `_checkin_served` passed:
stop and report the basis. (6) Start today admits a head one of whose arms run init refuses (`RefusedArm`,
`ArmPrice.ended_refused`: all-or-none at the ask, each arm minting or refusing alone after): report what it mints;
what the preview serves there is a decision, so the link stops on it.

**Ledger lines (report).** Strike the `ingest/HeadToHeadArms.tsx` line from R24 § "A derivation the browser runs…";
with link 4 "Command bodies" is empty: delete the sub-list. Under "Numbers and words" two lines stand, each with
its chain: "`lib/format.ts`'s unit formatters (r24f)" as a new line, and the L1 quote join (r10c). And, verbatim:
"move 'The `lib/ids.ts` parsers' under 'A dataset-cells read holds its own address', root: every cycle read's
route takes the served address (r24g)", with the census count of its use lines.

## Lander's checks (on the desk, before landing; never the runner's)
1. Shots owed if the runner had no Chromium, each at 390×844 and 1280×800: link 2's Ability shots (the phone,
   and `LeaderPane`'s detail track at 1280×800), its grid-line shot and the inked marks; link 3's donor note; link 4's Steer & fork (one prompt edit and one model edit, Confirm enabled
   after the preview, the fork's start holds both and nothing else; a refused steer shows its refusal and no
   Confirm); link 5's Start with 0, 1 and 2 arms; link 1: a running cycle's chat with the tab hidden and shown
   again, and the server restarted under it: the activity resumes, no frame doubled. r24d's owed shots for its
   links 1, 4, 5 and 6 are still owed.
2. `npm run build` on the desk after the fast-forward.
3. Link 1 lands after judge chain h24e's leg is frozen and reads green on it; links 2-5 do not wait on it.
4. `roadmap.md` § Forks: delete the `StampedEnvelope.sequence` fork.
5. `stable-api.md` calls the stream contract "permanent ([`decisions.md`] § 0001)", and link 1 moves its items 1,
   2 and 4: the snapshot's `sequence` moves by one and is null on an empty ledger, a gap's recovery and "No
   replay" become the resume, and every frame gains `landing`. Decided and allowed (no backward compatibility; no
   outside client yet); name it for the operator beside the CHANGELOG line.
6. Regenerate BASELINE and every generated file after the cherry-pick; merge none of the chain's hunks of them.
7. R24's clause stays open for r24f (the unit formatters) and r24g (the address); R10's quote join for r10c.
8. Link 1 rests on `maintenance/landing.py`, which r10b edits: after r10b lands,
   `git grep -c "write_text(landed_stamp" -- promptpotter/application/maintenance/landing.py` still prints 2 and
   each follows its walk; else link 1 does not land.
9. File for judge chain h24f (WAITS-ON h10b's committed step home and link 1 landed): "a ledger shortened by a
   real step under a kept id is held by no leg; h24f reads a cursor of the home's pre-landing stamp against the
   walked ledger".

## Report (`report.md`, pushed to `out/r24e-report`, in common.md's form)
Opens with the census and this checklist, each `run` or `NOT RUN: <why>`: link 1's three walks; link 4's press
proof; link 5's cases; shots (or "Shots owed"); `--against <REL>` per leg with each moved entry named;
`--digests` both sides; L and `SERVED_CONTRACT` before → after per link; facts 1 and 2 before → after. Then
common.md's body. Appendices: **Ledger lines for the lander** (verbatim: rows closed, rows cut, the two split
lines with their chains, EP 08's cite); **CHANGELOG lines**; **BASELINE rows moved**; **Holdouts** (link 1's, for
h24e); **Symptoms** (`file:line`, symptom, suspected root).

## CHANGELOG (the lander's; carry these lines in the report)
- `### Changed` The live event stream resumes: `events:subscribe?since=<sequence>&landing=<landing>` sends only
  what came after, and the app reopens a dropped stream from the last frame it read. A snapshot's `sequence` is now
  the last line it holds (one less than before).
- `### Changed` Steer & fork: Confirm sends exactly what the server says changed; a `--steer` equal to the
  candidate's own value is no longer recorded as an edit.
- `### Fixed` Starting a head-to-head from a draft is priced on the arms it will run, one arm and an uploaded
  dataset included, and the form says when a look-ahead is not sent or a price is unknown.
- `### Fixed` A table's long cells are shown whole in a narrow pane on any screen.

## Questions for the operator (the runner asks none; the lander carries these)
1. **The unit formatters (`fmtMetric`'s row) leave this chain for r24f, after r16b.** Recommended: yes. Their
   served floats are declared in `domain/spend_rollup.py`, `domain/money_fold.py` and `domain/spend.py`, which
   r16b's link 6 rewrites now, and the fact goes only when every one of the 50 callers does. The other way is to
   hold all of r24e until r16b lands.
2. **Chain r24g moves every cycle read's route to the served address**, which changes the two routes
   `stable-api.md` §§ 6 and 7b call permanent. Recommended: yes (no backward compatibility, no outside client
   yet). Blocks no link here.
Decided by the root rule, named so they can be reversed before dispatch: the cursor's `landing` is the root's
landed stamp, hashed, and nothing else (link 1), not a per-line mark as the store's own `FileMark` keeps (the tail
opens no file and holds no line's bytes), at the cost of one snapshot per open tab after each landing; the
steer's refusal is served by the preview (link 4); an unknown price never withholds a press, and a refusal run
init owes is served as the press's refusal (link 5).

## Symptoms demand
The report's Symptoms list is owed even if empty: say "none met" per link, never omit it.
