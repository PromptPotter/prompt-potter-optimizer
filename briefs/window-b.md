# window-b: the election owns its stall and says what decided it; potter's key moves once

**BASE:** `aa156a5bb` (release/next with `fx-day-b` at `242510000`, `s3c` at `d2318adf5` and `launch-lines` landed). Every
file:line was read at `8eb59bdf0`; recount at BASE. `common.md` binds you; where it differs, this brief wins.
**Keys:** the potter window. Links 3 and 8 move potter's fingerprint (`assets/behaviour_keys.json`, so
`treatment:potter`); link 7 may. All land here. No link moves a filed shape (the ledger's `RECORDS`; `index.json`,
`dashboard.json` and round files are `file_kinds.py::FOR_A_PERSON`), so `landing_key.json` stays unmoved and no step
ships; a link that would move it stops and is named. **After it (the desk, paid):** one C0 re-seat of the L4 pin seats.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **THE BAR:** readability first.

## Why
- The 12-10 production critique (Fable, `10fc4b5ca..6599730cc`): the stall is derived three ways before the election
  stands; a re-election is worded as a stay; the advance's words, L1's prompt and the outer-signal panel name the
  origin panel, which has decided no advance since wb1-election (the crown reads the adopted on the round's unseen
  draw, `origin_panel.py::round_advance`). Verification found one more: the ceiling stop still decides on that panel.
- No authored arm resolved (`docs/research/benchmarks.md`, "At the 600-row seats": K3 −7.8 pts, p 0.016; A2 and B
  −2.3 vs their nulls; N, the null, adopted), so window B builds on the standing `l1_generate`. At a per-seat SD of
  7.6–8.6 pts only ~6-pt effects show at 12 seats: every link is proven offline.

## Where the draft and sequence-v4 are wrong
- `campaign_store.py:421–428` is `:426–433`; `ROUND_ADVANCE_INFO` is `origin_panel.py:101–129`. The ladder has a third
  holder the draft missed: the fork spine, `mask/load.py:81`. `ServedRound` serves no crown (`dashboard_rows.py:520`).
- Finding 6's "re-test still fails": the deleted row's re-test ("or it has a reader that decides") passes, since
  `run_stop.py:163` decides the ceiling stop on the panel's lead. "`OverlapReading` only monitors" is false today,
  though the class calls itself a monitor (`origin_panel.py:179`). Link 4 makes it true.
- Finding 7 is 57 sites in 27 package files, not about 40; likely [potter] (`escalation.py:241`'s assert sits on the
  re-election path no leg runs; the offline run decides). Too wide here: § Next pass 1.
- "Opens on a resolved arm": the round resolved the instrument (K3), no wide arm (A2 vs N2 p 0.28, B vs N p 0.50).
- sequence-v4 L5 joins its items with `·`. Its listed order puts #97 and #94 before moves 9 and 10 (i–ii), which
  `design-root-moves.md` (9e, 10e) and sequence-v3 put first. #97 rides here because a new knob field gets its served
  row generically (`pipeline_responses.py::_knob_rows`:651–670 over `node_decls`); #94 waits for move 10.
- sequence-v4 L5 omits what `wb1-election.md` § Later in Window B and `roadmap.md:66–78` add: the pooled crown and
  window A's rest (`theta_cells` and `build_round_order` are already gone). The row weight and `bbeh` have no def.

## Links (one commit each)
**Doors:** every link lands in `domain/`, `runner/`, `bench/` or the served dashboard, which all five doors read; no
route moves. Served shape: `RoundAdvance` gains `reelected` (2), `ServedRound` serves the crown (3),
`ServedRound.panel_reading` becomes `origin_panel` (7). Regenerate types and served values by their scripts.

### 1. `Election` owns its stall
- **Wrong:** the stall is derived before the election exists, three ways: `bench/cycle.py:125` (literal `STARTS`),
  `runner/round.py:213`, `bench/node_context.py:282`; `_ends_on_an_arm`'s last clause polices it (`round.py:94–96`).
  `crown_of` (`round.py:60`) is free only because of that order. Only `NOT_SEPARATED` carries information: the switch.
- **The decision:** `stall` stays filed (no step recovers the switch from a close that was not `NOT_SEPARATED`). One
  classmethod constructor takes the ending, what the crown reads and the switch, and derives `stall`; `crown_of`
  becomes the property `Election.crown`; the validator's stall clause goes, its three other invariants (:88–93) stay.
- **Holders:** `round.py:60–102`, `origin_panel.py:134`, `cycle.py:119–126`, `runner/round.py:51, 204–216`,
  `node_context.py:276–284`; `tests/factories.py:479–480, 531`, `tests/rules/scoring_values.py:147–148`,
  `tests/rules/test_run_standing.py:46–53`, `tests/rules/test_escalation.py:40`.
- **Probe:** `git grep -cE "crown_of|stall=(StallEffect|round_advance)|\"stall\": round_advance|is not
  advance\.stall" -- 'promptpotter/*.py'` 9 → at most 1 (the constructor's own line).

### 2. A re-election is its own advance
- **Wrong:** `node_context.py:282` passes `reading` to `round_advance`, which reads a crown for `CROWNED` alone
  (`origin_panel.py:138–139`). A re-election closes `MOVED_UNCROWNED`, "the pick stays the last one promoted"
  (:117–121), while `Election.selected` names the re-elected arm THE pick (`round.py:104–108`).
- **The decision (mine):** a re-election advances nothing: it pairs with the parent on rows the line already read
  (`stood_on_reading`, `MEASURED_BY_BOTH`), picked after the round, past the crown's multiplicity bar. So
  `RoundAdvance.REELECTED`, worded so, stall `COUNTS` as today; `round_advance`'s reading argument for it goes.
- **Probe:** `git grep -c "round_advance(RoundEnding.REELECTED" -- 'promptpotter/*.py'` 1 → 0; a rule fact: a
  re-elected round reads `REELECTED`, stall `COUNTS`, whatever its `deciding_pair`. No leg re-elects.

### 3. The advance's words, L1's EVOLUTION and the outer-signal panel read the crown on its draw [potter key]
- **Wrong:** `Election.advance` reads the crown over the adopted on the round's draw (`round.py:99–102`), yet these say
  "origin panel": `ROUND_ADVANCE_INFO` (ADVANCED, ADVANCED_UNPAIRED, NOT_SEPARATED, UNREAD), `origin_panel.py:51–52`,
  `campaign_config.py:179`, `run_standing.py:298`; L1's EVOLUTION (`potter/dispatch/injections/panels.py:189–238`,
  :199, then the panel's line, lead, previous pick, triggered arms); `webapp/.../OuterSignalPanel.tsx` plots the
  panel's `lead` (:37) coloured by `advance`, drops a round whose lead is unread (:40), and says so (:111, :117–120).
- **The decision:** the words say the pick's lift over the adopted on its round's draw, rows no line member had read.
  EVOLUTION keeps its stall line and adds one: the newest crown over the adopted on its draw (`Election.crown`, in
  `_SIDE_VERDICT`'s words). The panel's lines leave L1's prompt: they decided nothing, and under unseen draws mostly
  read nothing. `ServedRound` serves the crown beside `advance`; the webapp plots it for every round past 0, an unread
  crown drawn as its state, never dropped, worded vs the adopted (`webapp/CLAUDE.md` I8).
- **Doors:** the readout (`views/render/phase.py:199`), L1's prompt, the served values, the webapp prose.
- **Probe:** `git grep -cE "origin panel|rr\.origin_panel|overlap_line|triggered_rates|_vs_previous_pick" --
  promptpotter/application/optimizers/potter/dispatch/injections/panels.py` 8 → 0; a rule fact: no
  `ROUND_ADVANCE_INFO` sentence and no `not_separated_stall` description names the origin panel.

### 4. The ceiling stop reads the adopted's own re-reads; the origin panel only monitors
- **Wrong:** `run_stop.py::standing_tripped` (:154–169) stops `TARGET_HIT` on `RunStanding.vs_origin` (:163), the
  panel's lead (`run_standing.py:339–348`). Under unseen draws a pick rarely holds the panel's rows
  (`measure.py:132–133`: `PASS_STOPPED`), so `halt_at_fitness` stands unarmed and says nothing. The docs disagree:
  `candidate-elimination.md:35` says no decision reads the panel; `verdict-resolution.md:100–104`, the stop does.
- **The decision:** the stop pools the adopted pick's own cells on the rounds that re-read it after its crowning
  (draws the line had not read, so unselected), at the same bound (`anytime_level_lower`, `_CEILING_ALPHA`). The panel
  then decides nothing, as `origin_panel.py:177–179` and `measure.py:67–70` say; it stays served (operator, 12-03).
  The level is still the pick's absolute rate (`rate_b × n` over `n`), now over the pooled re-read cells. A set
  target with no re-read yet is a state: the round's readout names it (unarmed, and why), never silence.
  (Reviewed at dispatch, 12-10: accepted.)
- **Probe:** `git grep -c "vs_origin" -- promptpotter/application/run_stop.py` 1 → 0; a rule fact: a panel reading
  `PASS_STOPPED` beside re-reads that clear the target stops `TARGET_HIT`. No leg sets `halt_at_fitness`.

### 5. A fork's lift levels stop at its cut
- **Wrong (PLAUSIBLE):** `CampaignStore.ladder` (`campaign_store.py:426–433`) lays a fork's closes on its parent's
  WHOLE ladder (:431): no `cut_round`, no moment. A level is its individual's latest reading, so a parent round past
  the cut that re-reads one moves a level the fork never saw. It reaches `BenchLineage.levels`
  (`node_context.py:243–246`: mating's donors, recombination's order), `CycleResult.lift_levels` (`entry.py:114`:
  L4's `final_lift`, `peak_lift`) and the fork spine (`mask/load.py:81`: UCB's branch round).
- **First, prove the premise:** a fact where a parent re-reads an individual past a fork's cut. If the fork's levels
  already equal those laid on the parent's closes below the cut, the link is void: say so and go on.
- **The decision:** a fork lays its closes on its parent's ladder as it stood below the cut (`CycleIndex.cut_round`;
  lifting no round, `mask/load.py::_branch_round`'s), through the store's own fold of the parent's standing rounds.
- **Probe:** the premise fact, red at BASE, green at the tip; `--against` names each fork leg whose decisions move.

### 6. One reader of the panel's newest line
- **Wrong:** "the newest round whose panel holds a line" is spelled at `domain/dashboard_rows.py:497`,
  `infrastructure/store/lineage_queries.py:124` and `application/served_dashboard.py:533`.
- **The decision:** one reader beside `overlap_line` in `origin_panel.py`, newest first; the three call it.
- **Probe:** `git grep -cE "overlap_line\(" -- 'promptpotter/*.py' ':!promptpotter/domain/origin_panel.py'` 5 files
  at BASE (link 3 takes `panels.py`) → 1 (`views/render/primitives.py:37` renders one given panel).

### 7. Names: the paired-lift ladder is `lift_levels`; the served panel is `origin_panel` [potter key if unrun]
- **Wrong:** one thing is `CampaignStore.ladder`, `run_standing.py::LiftLevels`, `CycleResult.lift_levels` and
  `Lineage.levels`; `Round.origin_panel` is served as `panel_reading` (`dashboard_rows.py:390, 536`).
- **The decision:** `ladder` collides with potter's escalation `Ladder` (`potter/records.py:79`), so:
  `CampaignStore.lift_levels`, `Lineage.lift_levels` (the `LiftLevels`; readers take `.levels`). The served field takes
  the filed name, `origin_panel`; `OverlapReading` keeps its name (a filed `$defs` name).
- **Holders:** `campaign_store.py:426, 431`, `node_context.py:243–246`, `entry.py:114`, `mask/load.py:81`,
  `optimizer_contract.py:219–222`, `potter/dispatch/facade.py:199`, `optimizers/variation/members.py:92`,
  `domain/stop.py:62`, `dashboard_rows.py:390, 536`, `served_dashboard.py:533`, `OuterSignalPanel.tsx`.
- **Probe:** `git grep -cE "\.ladder\(|def ladder\(|lineage\.levels\b" -- 'promptpotter/*.py'` 7 → 0;
  `git grep -c "panel_reading" -- 'promptpotter/*.py' 'webapp/components/*.tsx'` 6 → 0. `facade.py:199` and
  `members.py:92` (past `offspring == 0`'s return) may be unrun lines, which key by their AST: name each re-key.

### 8. #97: L1 reads earlier candidates' transcripts on rows the line already read [potter key]
- **Missing:** `sample_transcripts` shows the parent's rows alone (`panels.py::_transcript_plan` :329–346, `_misses`
  :433–435 on `b.parent_rows`). Issue #97: earlier candidates' raw traces 50.0, a summary 34.9, scores only 34.6.
- **The decision:** a `TranscriptKnobs` field (`potter/knobs.py:76–90`), off in potter's `pipeline.yaml`. On, the
  transcripts come from every individual the line measured, on the rows `potter/members.py::line_reads` folds (the
  unseen draw's fold): no transcript buys a row, no second "seen" derivation. Grep the name for a collision first.
- **Probe:** a rule fact: on, `sample_transcripts` shows an earlier candidate's cell on a row in `line_reads` and none
  outside it; off, every leg's requests equal link 7's tip.

## Owns
The defs and holders above, about 22 package files; deleted: `crown_of`, the stall clause, `_vs_previous_pick`.
**Never touch:** `CampaignConfig`'s fields (each moves every `measured_address`; descriptions are words), `Round`'s
filed fields, `OverlapReading`'s name, `maintenance/steps.py`.

## Landed before it (all in BASE; recount every line they moved)
- **`s3c`** (`d2318adf5`) rewrote `read_model.py`, `io.py` and `campaign_store.py`'s delete and `spend`; its steps moved
  the landing key to `b8dc6f35352bd8bf`, BASE's. Links 5 and 7 edit `CampaignStore.ladder` alone, on its landed text.
- **`fx-day-b`** (`242510000`) owns nothing you touch; `scripts/gate.py` and `scripts/gatehouse/*` are never edited.
- **`launch-lines`** (`aa156a5bb`) moved the launch code: `LaunchSpan` is gone, `enter_cycle` returns `EnteredCycle`.
  Its lines in `entry.py::close_cycle` (link 7), `node_context.py` (links 1, 2, 5, 7) and
  `runner/round.py::_round_result` (link 1) moved: recount them at BASE.

## Proof
- **Per link:** its probe and `gate.py --changed`; `ladder_edges` and `piece_edges` by pair, none raised.
- **At the tip:** the full gate, then `gate.py --against <BASE>`:
  - MUST move, old → new: potter's fingerprint (`77140fe394949f70` at `8eb59bdf0`; read it at BASE), `treatment:potter`.
  - Named with its cause, moved or not: the estimator (`99dbd11f66a76eba`; moves if the L4 leg's inner L1 prompt
    renders EVOLUTION), potter's decisions, a fork leg's decisions (link 5).
  - UNMOVED: capo, capo-pobb, gepa, levi (unless link 7 re-keys one through an unrun line, named); `WORLD`.
  - Regenerate `behaviour_keys.json`, the estimator corpus and the generated files at the tip from a green build.
- **No step:** `landing_key.json` unmoved; `land-data --dry-run` on a copied BASE home names nothing.
- **The seats:** each L4 pin seat's `source_pin.instrument` at BASE and the tip: it MOVES; old → new.
- **The surface ledger:** no row raised; a raise edits the baseline with its reason in the commit body.
- **Docs, same commit:** `verdict-resolution.md` (:100–104, :206–211), `candidate-elimination.md` (:35, :76),
  `dispatch-hub.md` (:175, :185, :207). The roadmap is the orchestrator's: report what it should say.

## Symptoms (root-fix inside the owned files, else a row by title; list every one you meet)
- `RunStanding.climb` (`run_standing.py:227–280`) prices the panel's lead, mostly unread under unseen draws.
- `domain/ruler.py::LevelSeries.levels` (θ by round) beside `LiftLevels.levels` (fitness by individual).
- `CampaignConfig.origin_panel_cells` (`campaign_config.py:252`) sizes a monitor yet reaches every measured address.

## Next pass (by def; each [potter] item needs a second key window and a second C0 re-seat)
1. **`Round.election` required, the round vocabulary beside `Election`** [likely potter]: 57 sites, 27 files; rows
   `code-debt-cleanup.md:871–876`. One key-only step: `2e00b613`'s step already refuses a null election.
2. **Knobs from their model** (move 9) [each moved model's owner]: `config_map.py::_member_couplings` (:150),
   `_draw_couplings` (:175), `_starves_shots` (:192); `pipeline_responses.py::_knob_rows` (:651). Probe 3 → 0.
3. **The `rewrite` kind, workspace manifests** (move 10 i–ii) [capo, gepa, levi]: the seven Proposers over
   `optimizer_contract.py::RewriteKnobs` (:93); `optimizer_contract.Proposer` in their packages: 10, falling.
4. **#94's knobs** [potter, peers]: `race.py::BeatsBarTest` (:394), `minibatch_improves` (:374) as rows × bar, staged;
   the validation split a draw off `line_reads`, never a third `DatasetSplit` count. After 2 and 3.
5. **Closure 5** [estimator]: `race.py::field_p_best` (:528) promotion over inner arms; area under lift; `mean − λ·std`.
6. **The anytime-valid stop** [potter, peers]: confidence sequences the default (`race.py::PoBBCheck` :547); the
   early-winner stop and the pooled crown on one bound (`crowning_bar.py::CrowningBar`, `e_process`), on a replay.
7. **Recombination at $0** [potter]: `facade.py::_recombination` (:193), `knobs.py:114–131`; then the mode head-to-head.
8. **Window A's rest** [potter]: `statistics.py::floored_se` (:95), `adaptive_queue_mechanism.py::pick_value` (:58),
   `inner/tasks.py::inner_instrument_config`'s solver pin (:286), μ0 and τ (unbuilt).
9. **No package def:** the row weight (after #102); `bbeh`'s partition (no key). Then the desk: C0, round two, L4 1–4.

**Push:** `arc/window-b`. **Report** (`out/window-b-report`, ≤400 words): links +added/−deleted; probes; link 5's
premise; every digest old → new or unmoved, with its cause; the seat print; the landing key; gate; Rows; Symptoms.
