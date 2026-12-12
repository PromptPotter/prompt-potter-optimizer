# r26e-axis-is-the-whole-run: a read at a moment names the candidates ahead of it; a served set's words and a served listing's order are the server's; a round says how its rows ran

## House rules
**BASE:** `origin/release/next`. Every file:line and count below was read on its tip of 2026-12-12 (`f57e41520`,
a label, never a check): recount every one in your census at your base. `briefs/common.md` binds you; where it
differs, this brief wins. **It differs three ways:** (1) a served shape moves and no file on disk does: no step,
no wipe; a behaviour key or the landing key moving is a failed proof; `SERVED_CONTRACT`
(`presentation/api/served_contract.py:4`, `d9fc74fb8cc4236a` today) moves, named old → new; (2) nothing is filed:
a holder outside Owns is added and named (never one in an r26d file: that is a stop), a smell in an owned file
is fixed where one edit of it closes it with no new served field (§ Owns, "What rule (2) covers"); (3) no later
pass.
**WAITS-ON (content checks on your base, never a sha: history was regrouped; each false one stops you):**
- `git grep -q "export function plotAxis" -- webapp/lib/derivations/plot-axis.ts` (one Plot on a derived axis)
- `git grep -q "Matrix" -- webapp/components/dashboard/samples/SampleTrajectory.tsx` (rows on one core)
- `! git grep -q "_around_bench" -- promptpotter/domain/dashboard_fold.py` (the records chain is in)
- `git ls-files --error-unmatch webapp/lib/hooks/useLaunch.ts` (the launch chain is in)
- `git grep -q OBJECTIVE_LABEL -- webapp` (this chain is not in yet)
**r26d-compare-into-leader runs AFTER you, on a base that holds your landing; never abreast** (it rewrites
`candidates/CandidatesPane.tsx` and moves a lane def into `candidates/series.ts`, which you edit).
**SPEC:** `docs/specs/webapp-v2.md` § Plot ("The axis is the whole run, and `at` is a position on it", `:71–76`),
§ Sequence step 2 ("Served here", `:194–195`), § Must not regress (`:215` "Order is served, never re-sorted",
`:227` "No CSS anchor positioning"); `webapp/CLAUDE.md` § Scoring authority (`:7` "No local re-sort", `:10` "a new
served field lands on the record that owns it"); `webapp/lib/CLAUDE.md:25–27` (a wire shape is generated; a
closed set and its words belong on the server).
**ROOT (R26, the end of step 2):** a view is subjects × reading × arrangement, and nothing a pane draws is
minted in the browser. Your slice: four things the browser still mints outside Compare, and no others (the
client words that stay are listed under Owns). (a) The axis is the whole run:
a mark at or before `at` carries its value at `at`; a mark ahead of `at` is drawn as ahead, with no value. (b) A
served set's word comes from its `Worded` table. (c) A served listing arrives in its order. (d) A round says how
its rows ran, in the server's word.
**PROBE (each count today → at your tip):**
- `git grep -c OBJECTIVE_LABEL -- webapp` 2 in 1 (`SampleTrajectory.tsx:9, 33`) → 0.
- `git grep -cE '"(scoring now|just measured|measured|next in line|queued)"' --
  webapp/components/chat/HardSamplesPreview.tsx` 5 → 0.
- `git grep -c localeCompare -- webapp/components/files/FileTree.tsx` 2 → 0.
- `git grep -c "class AheadArm" -- promptpotter/domain/dashboard_rows.py` 0 → 1 (r26d's WAITS-ON reads it).
**WHAT THIS CHAIN IS:** it closes no ledger row. It is the first link of R26's remaining work (the spec's two
"Served here" lines of step 2), and r26d, which closes R26's rows, cannot start without it (its WAITS-ON reads
`class AheadArm`, no `OBJECTIVE_LABEL` and no `localeCompare` in `FileTree.tsx`).
**ROWS IT DISSOLVES:** none of the three R26 rows that stand (**Compare's map falls back to the top campaign**,
**A steer fork's second prompt edit reverts its first**, **A lens equal to the viewed cycle's served criterion
is still sent**: all three are r26d's, and r26d deletes the R26 section). You close the two "Served here" items
the spec owes step 2 and the minted words and order below, none of which has a row. If the ledger at your base
holds a row for any of them, it is yours and is deleted in its link. **You file no new row.**
**WHAT STAYS OPEN OF THIS ROOT after you:** r26d's slice (subjects), whole: the three rows and the root's probe.
**FOREGROUND:** never end your turn on a running background sub-agent or command. **No paid call.** **PUSH**
`wip/r26e-axis-is-the-whole-run` after every commit. **THE BAR:** readability first; honest traces: the
unobserved is unknown, never a zero, a default or a bound; mobile first (every pane you touch is laid out and
seen at 390 px before any other width); no CSS anchor positioning. **Model:** Opus. Every design decision is
made below; where the tree contradicts one, stop on the green prefix and say which, never redesign. **A chain
that cannot make a link's fact green stops there.**

## Why
- Viewing a past moment shrinks the axis to that moment. The dashboard read at `at` is one fold cut after line
  `at` (`served_dashboard.py:687–688`; `read_model.py:1453`), the candidate bars come from its `line` joined to
  a subtree read cut at the same moment (`lib/derivations/candidate-views.ts:63–64, :73`), and the one head read
  the pane makes (the steps, `lib/state/poll.tsx::useTimeRay`) is trimmed to the moment in the browser
  (`candidates/TimeLane.tsx:26–30`). So the playhead has nowhere to sweep.
- `dashboard/samples/SampleTrajectory.tsx:9` holds `const OBJECTIVE_LABEL = "by decision_information_gain"`.
  It is false: `decision_information_gain` (`application/intelligence/adaptive_queue_mechanism.py:37`) feeds
  only the hard-sample leaderboard's `pick_score`; a round's rows are ordered by
  `application/optimizers/row_policy.py::send_rows` under `RowChoice`, recorded as `RowsRan`
  (`domain/phase_acts.py:372`) on `MeasureOpened.rows`, and worded by a private dict the browser never sees
  (`application/views/render/ansi.py:166–170`).
- `chat/HardSamplesPreview.tsx:102–119` words a row's place in the walk in the browser, beside served word
  tables for every other set it draws.
- `files/FileTree.tsx:66–67` sorts in the browser because the listing arrives in `os.scandir`'s order
  (`application/cycle_files.py:69–83` over `infrastructure/store/io.py::iter_files`).

## Links (one commit each, in this order)
### 1. A read at a moment names the candidates ahead of it, without values [served move; regenerate]
- **The decision, the model:** `domain/dashboard_rows.py` gains `class AheadArm(FrozenModel)`: `address: str`
  (the hierarchy address a `LineArm` carries, `:163`) and `arm: ArmName` (key, round, label:
  `paired_reading.py:213–218`). It has NO value field: no reading, no rank, no spend, no count (a type, not a
  convention). Beside it one `Worded` table, `AHEAD_LABELS: Worded[Literal["ahead"], str]`, its one row
  `"ahead": "not yet measured at this moment"`: the word the reading line and the terminal print.
- **The decision, the read:** `ServedDashboard` (`application/served_dashboard.py`) serves `ahead:
  list[AheadArm]`, empty at the head. At a moment (`at is not None`, `:702–717`) `served_dashboard` also reads
  the head's `DASHBOARD` line (`stores.campaigns.read(hop, DASHBOARD)`, the fold the head read already keeps)
  and names, in the head's order (its closed rounds, then its in-flight round where `unfiled()` is not None),
  every head arm whose address (the same `owners`, `:561`, `_addresser` `:279–288`) is not in the head's retired
  set (`line_retired(stores, hop, None)`: a second kept derivation, said in the report) and is not an arm the
  fold at `at` holds (`state.rounds[*].candidates` and `current_round.candidates`, sent or elided). NEVER
  subtract the answer's `line`: a held series empties it (`closed_line = [] if elided`, `:586`), and the client
  sends `series=` on every dashboard URL, a moment's included (`webapp/lib/api/reads.ts:411–412`). `ahead` is no
  part of `series_version` and is sent whole on every answer. Where the head re-ran a round the moment still
  holds (a `--from` re-entry on one ledger), the head's arms follow the folded ones and a round number can repeat
  on the axis (`plotAxis` opens a second `AxisRound`): leave it, name it in the report.
  ONE dashboard read, one model. (Dropped: ahead nodes in the subtree read,
  which would put unmeasured candidates in every tree reader, the Forest and the sidebar; dropped: a second
  client read of the head, which is the stitch the spec refuses.) The subtree read is not touched.
- **The decision, the axis:** ahead is a fact of the SLOT, never a bar. `CandidateBar`
  (`lib/types/candidate.ts:17–37`: a `reading: null` bar IS a `CycleBar`, and `node` is required),
  `candidate-views.ts::candidateBars`, `candidates/useCandidateBars.ts`, `candidates/lineage-tree.ts`,
  `DendrogramStrip.tsx` and `useCandidatesModel.ts` are NOT touched. `AxisSlot` (`plot-axis.ts:5–10`) gains
  `ahead: boolean`. `CandidatesPane.tsx:97–100` lays the views' slots (`ahead: false`), then one slot per
  `dash.ahead` entry (key its `address`, round its `arm.round`, label its `arm.label`, `ahead: true`); none where
  the bars are cycles (`m.areCycles`). Every per-view array a lane hands Plot (values, captions, crown, pulse)
  stays `views.length` long, so an ahead slot holds no value by construction: Plot draws per `sr.values`
  (`ui/Plot.tsx:141–215`) and its cells per `axis.slots` (`:581–582`); absent, never 0. `costLane`'s slots
  (`CandidatesPane.tsx:105–108`) get `{round, arm: null}` per ahead slot, so `series.ts::costSeries`'s `unknown`
  (`:227`) reads false there: ahead is not "unknown". `useTimeLane` takes lane bars, not views: the views'
  `{key, round, arm}`, then each ahead's `{key: address, round: arm.round, arm: arm.key}`. A press on an ahead
  slot picks nothing and clears nothing (the fitness lane's `onPick`, `CandidatesPane.tsx:160`).
  `SpendPane.tsx::costAxis` (`:68–79`) lays one slot per `dash.ahead` arm, in served order, as it lays a held
  round's arms (`:74–76`): `ahead: true`, `arm: null` for its bill (no bill, `unknown` false).
- **The decision, the mark:** ONE ahead ink in `ui/Plot.tsx`, drawn per slot whose `axis.slots[i].ahead` is true,
  across every lane, as the `unreadBefore` shade is drawn (`:78–79, :380`). A press or a focus on an ahead slot
  reads `AHEAD_LABELS.ahead` in the reading line, in place of every lane's own reading, and offers no value;
  Plot imports the table itself (`ui/Hearts.tsx:2` already imports a served table). The steps lane stops
  trimming: `TimeLane.tsx:26–30` goes, and steps past `at` are placed by `placeSteps` as today and fall on ahead
  slots. **The playhead:** `k` (`TimeLane.tsx:42–43`) is the last placed own step with `offset <= at` (the last
  own step where `at` is null); where none is loaded at or before `at`, `current` and the playhead are null,
  never the last placed step.
- **The decision, "‹ Earlier" stays** (`TimeLane.tsx:114`): it pages the steps READ's window
  (`poll.tsx:110–149`, `?before=`, 200 a window), not the axis, and is the way back where the moment precedes
  the loaded window. (Dropped: serving the whole ray, unbounded on a long run.) The `:63–66` hasMore branch of
  `instead` goes: untrimmed, `steps.length === 0` means nothing is loaded, so `instead` keeps the read's state
  and "Nothing recorded yet".
- **Parity (five doors):** REST serves the field; the embedded `answer_read` and the MCP read answer the same
  body; the CLI's `dashboard --at N` prints one line from it (`application/views/render/answers.py:118–139`:
  a line of its own, "N not yet measured at this moment (rounds a–b)", its words `AHEAD_LABELS.ahead`, one round
  printed once where a equals b, absent where `ahead` is empty) and `--json` carries it; `/potter-run`
  rides the CLI; the webapp draws it. No other verb reads a moment (`trail` is the account audit; `resume
  --from` is a launch).
- **Freshness:** `ahead` is head-derived inside a read at a moment. The read's validator is stamped by its
  campaign's version in the leaf store (`read_params.py:224–227`, `entries_version`), which every append moves,
  and the feed frame re-asks it; so a round the head closes later reaches a held moment. Prove it: a read at a
  moment, re-asked with its ETag after the head closed another round, answers 200 with the new arm, not 304.
- **Holders (recount):** `domain/dashboard_rows.py`; `application/served_dashboard.py:495–663, :687–749`;
  `views/render/answers.py`; `lib/derivations/{plot-axis, time-ray}.ts`;
  `candidates/{CandidatesPane.tsx:97–108, :160, series.ts, TimeLane.tsx}`;
  `dashboard/scoring/SpendPane.tsx`; `ui/Plot.tsx` and its module CSS.
- **Facts (red at BASE, green at the tip):** a dashboard read at a moment before the head's last round names
  every later candidate, and at the head names none (pytest, in the file that proves `served_dashboard`); the
  same moment read asked with its own `series` version answers `series_held` and the same `ahead`; the model has
  no field but `address` and `arm` (the generated type); a `dom` fact: an ahead slot draws the ahead ink and no
  bar, its reading line says the served word, and a press on it leaves the pick as it was; `plot-axis.test.ts`
  for the flag; `time-ray.test.ts` for steps past `at` placed on ahead lane bars; a `dom` fact for the playhead
  at `at`, and null where no step at or before `at` is loaded.

### 2. A served set's words are its `Worded` table's; a listing is served in its order [served move; regenerate]
- **The words:** `HardSamplesPreview.tsx:102–119`: `Tone`, `toneAt` and `labelAt` name a place in the walk from
  the served cursor. **The decision:** the walk's places are a closed set the server declares beside
  `SampleWalk` (`served_dashboard.py:77–82`): `WalkPlace = Literal["measured", "just_measured", "now", "next",
  "queued"]` with `WALK_PLACE_LABELS: Worded[WalkPlace, str]` (today's five strings), and `SampleWalk` serves
  `places: list[WalkPlace]`, one per `ids` entry, built in `_walk` (`:193–204`) from the cursor it already
  computes. `labelAt` and `toneAt` go; `MARKS` becomes `Record<WalkPlace, { glyph, cls }>` (layout) on the three
  classes `app/styles/domains/chat.css:117–119` already styles (`is-done` for `measured` and `just_measured`,
  `is-now` for `now`, `is-next` for `next` and `queued`): no CSS edit, the styles are r26d's. At rest the mark is
  "·" with no class. At rest (no walk) the place column is replaced, in its position, by `measured("rank", …)`
  (`measurements/columns.tsx:34`, read, never edited), handed the served `hard_sample_rank`, or null for a row
  the roster lacks, which now draws blank where it drew the placeholder (say so in the report); the `rank N`
  string goes with them. (Dropped: a place on the roster row,
  `DatasetItem`: the roster is the dataset's and holds no walk.)
- **Column headers left as chrome, listed in the report, not chased:** `#`, `Sample`, `Candidate`, `Lift`
  (`columns.tsx:34–37, :56–59`) and `Predicted` (`MeasurementsPane.tsx:142`): no served word exists for any of
  them (checked against every export of `types.generated.ts`), and a header naming a column is layout.
  `ARRANGED` (`MeasurementsPane.tsx:48–53`) labels a client arrangement. `columns.tsx:42` already reads
  `DISPLAY_METRIC_INFO`. One is more than chrome and is NAMED FOR r26d in the report, not edited (its file):
  `Lift`'s hint (`columns.tsx:57`) composes prose about a served reading ("95% interval") in the browser.
- **The order:** `files/FileTree.tsx::dirNodes` (`:65–67`) sorts twice over a listing served unsorted. **The
  decision:** `list_cycle_files` returns its entries sorted by scope (cycle, then campaign: the order it builds
  them in) and path, one `sorted` at the return (`cycle_files.py:83`), its key exactly
  `lambda e: (e.scope != "cycle", [(p.casefold(), p) for p in e.path.split("/")])`: by path segment, case folded
  first, so a directory's entries stay together and no name sorts by its case (a bare `(scope, path)` puts
  "campaign" first, `a.txt` before `a/` and uppercase first). `FilesResponse.entries`' description says the
  order, so `FilesResponse` moves in the generated contract too. `iter_files` stays a walk (its other
  callers count, link and delete). `dirNodes` groups what it is handed and holds no comparator; the comment at
  `:63–64` goes. Directories before files is the tree's layout, not an order.
- **The false label goes here, with no served field behind it:** `SampleTrajectory.tsx:8–9` (`OBJECTIVE_LABEL`
  and its comment) and its use at `:33`; the toolbar reads "Sample trajectory". Link 3 serves the true word, and
  a stop there leaves no false one standing.
- **Parity:** REST, the embedded `answer_read` and the MCP read answer the same sorted listing; no CLI verb
  prints a cycle's files (`CycleFilesParams` declares no renderer, `READ_VERBS` has no row): say so in the report.
- **Holders (recount):** `application/served_dashboard.py` (`SampleWalk`, `_walk`); `chat/HardSamplesPreview.tsx`;
  `application/cycle_files.py`; `files/{FileTree.tsx, __tests__/file-tree.test.tsx}`.
- **Facts (red at BASE):** a walk serves one place per id and the five places around its cursor (pytest); the
  served listing is sorted (pytest: the fact sorts nothing itself and builds a cycle dir of a dozen or more
  names, mixed case, in nested directories, created in reverse; it is red at BASE on Linux only, since NTFS scans
  sorted: say so in the report; no test of the listing exists today); `file-tree.test.tsx` gains two sibling files and two sibling
  directories served in an order the old comparators would have changed, and asserts the served order stands.

### 3. A round says how its rows ran, in the server's word [served move; regenerate]
- **Why this and not the spec's "objective":** the spec's "trajectory objective's word" rested on the false
  label. What a round records about its sample order is how its rows ran.
- **The decision:** `ansi.py:166–170`'s private `_ROWS_RAN_WORDS` becomes `ROWS_RAN_LABELS: Worded[RowsRan,
  str]` beside `RowsRan` in `domain/phase_acts.py` (same three strings; `ansi.py:161–163` reads it, so the
  readout's MEASURE header is byte-equal). `ServedRound` (`dashboard_rows.py:368`) serves `rows_ran:
  RowsRan | None`: the round's LAST `MeasureOpened.rows` (a rewind or a fork re-runs a round's measure, and a
  round is its last close), null where its chain recorded no measure for it (the origin). The dashboard fold
  keeps a `dict[int, RowsRan]` by round, set in `DashboardFold.__init__` and NEVER in `_launch`
  (`dashboard_fold.py:299`, which every resume re-runs); `CycleState.forked()` deep-copies it, so a fork holds
  its parent's below the cut. It is written as the fold takes a `PhaseRecord` whose act is `MeasureOpened`
  (`dashboard_fold.py::_phase`, `:396`) and handed to `served_rounds` (called `:543`, built
  `dashboard_rows.py:480–512`). (Dropped: a list of the distinct values, which would serve a displaced run's word
  beside the standing one's.) (Dropped: riding `optimizer_facts`, which is written under
  `application/optimizers/**` and moves what a round files.)
  (Dropped: wording the round DRAW, `AdaptiveQueue.draw`, which decides what enters and leaves the set: it has
  one mechanism and no recorded variant, so a word for it would be a constant again.)
- **The trajectory:** it prints the table's word for every recorded value, `random` included (the readout omits
  that one, `ansi.py:162`; the trajectory does not). Where every drawn round that recorded one shares it, the
  toolbar says it once, quieter than the title, and no row repeats it. Where they differ, the toolbar says none,
  each row's label stays `R{n}` and its word rides the Matrix row's `title` (`ui/Matrix.tsx:77`): a row header
  carrying the sentence breaks 390 px. A round that recorded none adds nothing. (`OBJECTIVE_LABEL` itself went
  in link 2.)
- **No key moves, checked by the planner:** fold state rides the pickled fold checkpoint, an opaque cache row
  keyed by the code that pickled it (`data_root.py:136, :185`; `read_model.py:637, :662`: one "folded by other
  code is refolded"); `dashboard.json` and the round files are unparsed layout files
  (`store/layout.py:184, :189`); `RowsRan` is already the ledger's (`MeasureOpened.rows`). So `landing_key.json`
  is byte-equal; if it is not, stop and name the row. **Expected and no failure:** `--against` prints `derived
  MOVED dashboard.json` on every leg (`ServedRound` rides `LiveDashboard.rounds` into the file,
  `scripts/offline_run.py:2044`); the derived digest is no fingerprint's input (`offline-run.md:72`). Never pass
  `--derived`.
- **Parity (five doors):** the readout and the terminal print the same table's word (the MEASURE header); REST,
  the embedded read and the MCP read serve the field; the CLI's `dashboard` renderer prints a line of its own,
  `round {n} rows {word}`, for `dash.rounds[-1]` where its `rows_ran` is not null (never on `lines[0]`, which
  names the LIVE round, `answers.py:124`); the webapp draws it.
- **Holders (recount):** `domain/phase_acts.py`; `application/views/render/{ansi, answers}.py`;
  `domain/{dashboard_fold, dashboard_rows}.py`; `dashboard/samples/{SampleTrajectory, TrajectorySeriesView}.tsx`
  (the label's readers alone).
- **Facts (red at BASE):** a journeys fact over every leg (no new edge run): each served round's `rows_ran`
  equals the last value `tests/journeys/leg_reads.py::rows_read` (`:247–253`) reads for that round off the
  ledger, and is null for a round with none (so a potter round reads `informative` or `cold`, a capo-pobb round
  `random`); the readout's MEASURE line is unchanged (the existing readout facts stay green); `dom` facts: the
  trajectory prints the served word once in the toolbar where the rounds share it, in each row's `title` where
  they differ, and no `decision_information_gain`.

## Owns
`domain/dashboard_rows.py` (`AheadArm`, `AHEAD_LABELS`, `ServedRound.rows_ran`, `served_rounds`);
`domain/dashboard_fold.py` (the rows-ran state); `domain/phase_acts.py` (`ROWS_RAN_LABELS`);
`application/served_dashboard.py` (`ServedDashboard.ahead`, `SampleWalk`, `_walk`, `WalkPlace` and its table);
`application/views/render/{ansi, answers}.py` (the named lines); `application/cycle_files.py`;
`lib/derivations/{plot-axis, time-ray}.ts`; `ui/Plot.tsx` and its CSS (the ahead ink alone);
`candidates/{TimeLane.tsx, series.ts}`, `CandidatesPane.tsx:97–108, :160` (the axis line, the lane bars handed
to `useTimeLane`, the cost slots and the fitness lane's `onPick` alone: name them in the report for r26d's
base); `dashboard/scoring/SpendPane.tsx`;
`dashboard/samples/SampleTrajectory.tsx`; `chat/HardSamplesPreview.tsx`; `files/FileTree.tsx`; the tests beside
each. **Shared files:** the generated contract; `docs/specs/webapp-v2.md` § Sequence step 2's two "Served here"
lines (struck in the link that serves each).
**Against r26d (it runs after you; one owner per file):** the rest of `candidates/CandidatesPane.tsx`,
`candidates/useCandidatesModel.ts`, `candidates/Forest.tsx`, `pipeline/RoundAxis.tsx`, `compare/**`,
`searchpoint/**`, `lib/address.ts`, `lib/state/**`, `lib/theme.ts`, `lib/api/reads.ts`,
`application/evidence/**`, `domain/spend_rollup.py`, `measurements/**` and the styles are r26d's: you edit none,
and a line you would need in one of them is a stop, never added. Not yours either, and not touched:
`lib/types/candidate.ts`, `candidates/{lineage-tree.ts, useCandidateBars.ts, DendrogramStrip.tsx}`,
`lib/derivations/candidate-views.ts`. If an ahead slot cannot reach the lanes without another line of
`CandidatesPane.tsx` (its inline lanes, `:144–184`), that line is yours in this chain (r26d is not running) and
is named in the report for r26d's base.
**What rule (2) covers:** a smell one edit of your own file closes with NO new served field. Client words that
stay, listed in the report and NOT fixed though the file is yours or beside yours: R24's rows (the crown
sentences in `DendrogramStrip.tsx:60–67` and `Forest.tsx`, `MOVE_MARK`, `KIND_GLYPH`), `series.ts:232–233`
("beyond its arms" and its hint), and every lane, column and control name (`TimeLane.tsx`'s "Timeline",
"Nothing recorded yet", "‹ Earlier"; the trajectory's "Moves" / "Series"; "Walk" / "Rank"). The line between
them: a lane, column or control name is chrome; a word for a member of a served closed set or a state of the
run is served.
**Chains abreast (the lander's):** r26e runs abreast of r13c (running now) and of r01 (not yet dispatched).
r01 owns `views/render/answers.py` and rewords `:79, :133`; `answers.py::dashboard` is shared with it BY DEF, and
you edit only the lines your links name (link 1's ahead line, link 3's rows line), never `:133`'s. r13c moves
`ArmReading.spend` / `BilledSpend` and cites `series.ts:228` and `SpendPane.tsx:36` as read-only proofs: you
edit other defs of both files, so its line cites shift, and both chains move `SERVED_CONTRACT`. The lander
lands serially and never merges a generated hunk: on each rebase it takes the base's
`webapp/lib/api/types.generated.ts`, `presentation/api/served_contract.py`,
`webapp/lib/served-values.generated.ts` and `docs/specs/*.generated.json`, then regenerates every one on the
merged tree by the three scripts under Proof. A report's `SERVED_CONTRACT old → new` holds on that chain's base
alone.
**Never touch:** `application/optimizers/**`, the toolkit, `variation/`; `infrastructure/store/**`
(`iter_files`, the read model); `application/hierarchy_*.py`; `scripts/complexity_ledger.py` BASELINE;
`docs/specs/roadmap.md`; `steps.py::STEPS`, `landing_key.json`.

## Proof
- **Per link:** its facts red at BASE, green at the tip; `python scripts/gate.py --changed`.
- **Generated, in each link, by the repo's scripts and never by hand or by a hand merge:** `python
  scripts/build_specs.py`, `python scripts/build_ts_types.py` (it writes `webapp/lib/api/types.generated.ts`
  and `served_contract.py`), then `python scripts/gate.py --only served-values` (it rewrites
  `webapp/lib/served-values.generated.ts`; run again to green). Expect `ServedDashboard`, `AheadArm`,
  `SampleWalk`, `ServedRound`, `FilesResponse` (its description) and the three word tables to move, nothing else.
- **Seen, at 390 first, then 1280:** Candidates at a past moment (the candidates ahead drawn as ahead, the
  playhead mid-axis), Spend at the same moment, the trajectory's rows-ran word, Chat's roster walk, the Files
  tree. `page.screenshot` inside the existing walk specs (`e2e/walk/dashboard.spec.ts`, `records.spec.ts`, the
  `touch` project at 390: `cd webapp && node e2e/start.mjs e2e/walk/dashboard.spec.ts --project=touch`); add
  assertions to existing tests, no new spec file and no clock wait. PNGs on the report branch.
- **Chromium:** probe `chromium.launch()` in the census, after `npm ci` and before link 1, and never install it.
  The gate's playwright check has no skip (`scripts/gatehouse/e2e.py:25–34`), so without Chromium it is the one
  named red in every gate run that selects it (`--changed`, `--web`, the full gate): not a stop, not a failed
  proof, never green. Per-link proof is then vitest (`dom` and `logic`), tsc, eslint and vite-build. The
  report's first line then reads `NOT LANDABLE: display unseen` and lists, per pane, the walk command and the
  screenshot the desk owes at 390 then 1280 (`webapp/CLAUDE.md:10`: a display field is not done until seen).
  **The lander's full gate and walk on the merged tree is the display proof**, with Chromium or without it here.
  Two things no walk here can show, with it or without: the walk world holds no live walk
  (`served-values.generated.ts:4957`, `"walk": null`), so the walk's places are proven by the `dom` fact alone
  (case fields laid over the served value) and the screenshot shows the at-rest rank; and no spec opens a
  moment by URL, so the past moment is reached by pressing a Timeline step inside `dashboard.spec.ts`.
- **At the tip, once:** `python scripts/gate.py --web` (lockfile, eslint, vitest, vite-build, tsc, playwright:
  each named in the report; a playwright red is re-run once and named), the full gate, `python scripts/gate.py
  --against <BASE>`: every behaviour key, decision, request, `WORLD` and the landing key UNMOVED; `derived MOVED
  dashboard.json` expected from link 3 on (never `--derived`); `SERVED_CONTRACT` old → new; `--only
  surface-ledger`: `p_served` and `p_unread_fields` not raised (each new field has its reader in the same link).
- **Counts:** +added/−deleted per link over `promptpotter` and over `webapp` (generated apart); vitest's wall at
  BASE and at the tip.

## Symptoms (a smell rule (2) covers is FIXED and listed; any other, or one in a file you do not own, is named with its root)
- `ServedRound.selection` is one arm's order ("off the longest candidate sequence", `dashboard_rows.py:383,
  :474–477`), drawn as the round's: name it under R24, patch nothing.
- A round's and a sample's label are spelled in the browser (`R${round}`, `s${position}`:
  `SampleTrajectory.tsx:43–48`, `TrajectorySeriesView.tsx:53, :111`, `columns.tsx:35`, `ui/Plot.tsx:396`) while
  `lib/format.ts::fmtSampleTag` mirrors the served sample tag: r26d's link 3 gives the round its one speller.
  `AheadArm` serves a round's number, never a label: say so in the report so r26d does not look for one.
- A step served `arm: null` though its words name the arm (R24's "An arm's walking cycle is not served"):
  r26d's link 1; never patch `time-ray.ts::placeSteps`.

**Push:** `arc/r26e-axis-is-the-whole-run`; `wip/r26e-axis-is-the-whole-run` after every commit.
**Report** (branch `out/r26e-axis-is-the-whole-run-report`, file `report.md`, ≤400 words): per link the commit
and +added/−deleted; the facts red → green (the listing fact's red on Linux only); each probe before → after;
`SERVED_CONTRACT` old → new; the five doors per link; the second kept derivation link 1 reads
(`line_retired` at the head); a round number repeating on the axis after a re-entry, if met; link 3's
checkpoint finding and `derived MOVED dashboard.json`; the column headers left as chrome and the client words
left under rule (2); `Lift`'s browser-composed hint (`columns.tsx:57`), named for r26d; the roster row that now
draws blank; the web gate per check; the screenshots' names, or `NOT LANDABLE: display unseen` as the first
line with the walks the desk owes; the two spec lines struck; what r26d must re-read (`AxisSlot.ahead`, the
ahead ink, `CandidatesPane.tsx:97–108, :160`, `series.ts` and `SpendPane.tsx` as left).
Appendices: Symptoms, holders added.
