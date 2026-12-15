# r24-acted-on-fields-shown: every served field a person acts on is shown, on a phone in a fold; a served field no person acts on and no engine reads leaves the wire

## House rules
**Model: Opus.** **BASE: `5cd7c7af3`**, release/next's tip, with r31e landed. Every `file:line` and count below was read at `5cd7c7af3`.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you. Where it differs from this brief, this brief wins. **It differs in four ways:**
1. You file NO ledger row. What you cannot close stops that link on a pushed green prefix, and you say it in the report under R24.
2. `gate.py --against` takes a REVISION: `5cd7c7af3`. Run it without `--derived` (§ The keys).
3. No xdist, no WSL gate.
4. You never edit `scripts/complexity_ledger.py`.
   - Its `BASELINE` is rebaselined at landing (`complexity_ledger.py::check`: "a branch edits `BASELINE` only to raise").
   - `--changed` compares each row with the merge-base's count. The deletions come first (Links 1-2) so that the Python added later (Links 4-6) stays under base `package_lines` (106787).
   - Print `python scripts/complexity_ledger.py`'s rows at each link. If a row rises above base anyway, stop that link and report it. Never raise a ceiling.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24-acted-on-fields-shown 5cd7c7af3`. If `origin/wip/r24-acted-on-fields-shown` exists, continue from it instead (common.md § successor).

**NOT LANDED:**
- `git log --oneline --grep "r24-acted-on" origin/release/next` prints nothing.
- `git grep -c "def _edit_spread" -- promptpotter/application/evidence/read.py` prints `promptpotter/application/evidence/read.py:1`.
- `git grep -c candidates_tested -- webapp/components` prints nothing.

**WAITS-ON:** r31e has landed. `git grep -c "def _spend_figure" -- promptpotter/application/hierarchy_listing.py` prints `promptpotter/application/hierarchy_listing.py:1`.

**ROOT (R24):** one wire model per subject; a surface words nothing; a served field has a reader. This chain's share is the last clause, as the operator decided it:
- 2026-12-11: show the acted-on fields, drop the rest.
- 2026-12-13: an acted-on field is shown everywhere it belongs, and on a phone it folds into a details row.

**THE RULE.** It applies to each served field that no reader reads. Write it into Link 1's commit body.
1. **Acted on** means the operator's list (`docs/specs/roadmap.md:60-66`: θ and its ruler, an estimate's se, a winner's standing, an overlap's triggers). It is shown, and its values are served: a served word, or a number formatted by `lib/format.ts`.
2. **Read by no engine**, beyond the read that serves it: it leaves the wire, together with its writer.
3. **Engine-read**: it leaves the served view through a served model of its own (`roadmap.md:66-69`).
   - This chain does that where the model is unrecorded.
   - Where the model is recorded, kept or judge-read, the field stands and is named (§ Stands).

**THE COUNT.**
- **Shown:** the operator's list, re-derived at base, field by field: 18. The roadmap's 20, less `RunStanding.vs_previous_pick`, `OverlapReading.stall` and `OverlapReading.vs_previous_pick`, which are gone, plus `RunStanding.worked_s`, which is new.
- **Riders:** fields shown alongside them: 7.
- **Dropped:** every property of a served schema that leaves the served view, cascades included: 43.

**WHAT IT CLOSES.** R24 stays open.
- `roadmap.md` § Forks, **R24 — `RankAgreement` serves two fields nothing reads** (`:79-83`): stale at base, because `df` and `kendall_w` are already gone from the model. Link 1 deletes the model itself.
- `roadmap.md` § Forks, **R24 — served fields the browser never reads** (`:60-71`): narrowed. `p_served` falls from 33 to 9, and each of the 9 is named with its blocker (§ Stands).
- Editing `roadmap.md` is the lander's job, never yours.
- `docs/specs/code-debt-cleanup.md` § R24: the heading's probe (`:595`, "`p_served` 34") and the table row (`:54`) are recounted by the lander from your report. "34" is stale; `BASELINE` says 33.
- No ledger bullet closes. R24 has 17 bullets (`:600-695`); at base they stand as follows:
  - **Tested and open (9):** a derivation the browser runs, root E, the crown sentences, the lens movement line, the lane title, `FACET_LABEL`, `LeafKind`, the readout blocks, and the draft wire.
  - **Ambiguous (2):**
    - `DatasetCellsParams`: its re-test reads 0 only because `campaign_id` is inherited from `DatasetCellsInput`.
    - `:.4f`: 9 hits, not classified.
  - **Untested (6, no grep re-test):** the nullable Delete, EP 08, the check-in, machine-status, GEPA, and the pair diff.

**FILE SET** (every file the chain may edit):
- **Python:**
  - `promptpotter/domain/{paired_reading,ruler,origin_panel}.py`
  - `promptpotter/application/evidence/{read,comparison,head_to_head,subjects}.py`
  - `promptpotter/application/evidence/CLAUDE.md`
  - `promptpotter/shared/statistics.py`
- **Webapp, new:**
  - `webapp/components/ui/{Details,EstimateText}.tsx` and their CSS modules, plus `ui/index.ts`
  - `webapp/components/candidates/OverlapTriggers.tsx`
- **Webapp, edited:**
  - `webapp/components/searchpoint/{WinnerStanding,EvidenceDetail,SearchpointDocument,VerifyReading,HeadToHeadVerdict}.tsx`
  - `webapp/components/dashboard/scoring/OuterSignalPanel.tsx`
  - `webapp/components/measurements/{columns,MeasurementsPane}.tsx`
  - `webapp/components/files/RoundFileView.tsx`
  - `webapp/components/candidates/CandidatesPane.tsx`
  - the CSS files those components already import
- **Generated, by the repo's builders only:**
  - `promptpotter/presentation/api/served_contract.py`
  - `docs/specs/openapi.generated.json`
  - `docs/specs/events-asyncapi.generated.json`
  - `webapp/lib/api/types.generated.ts`
  - `webapp/lib/served-values.generated.ts`
  - `webapp/lib/__tests__/estimate-words.generated.json`, if its builder moves it
- **NOT in the set:**
  - the judge: `tests/journeys/`, `tests/edges/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
    `scripts/gatehouse/`, `scripts/gate.py`, `docs/developer/offline-run.md`
  - `scripts/complexity_ledger.py`
  - `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`, `CHANGELOG.md`: the lander applies them from your
    report.

**Shared with running chains:** r21's FILE SET shares no file with this one. h29b's files (`scripts/offline_run.py`,
`scripts/offline_world.py`, `tests/journeys/*`, `tests/edges/*`, `docs/developer/offline-run.md`) are all outside it.
If r21 lands first and moves `SERVED_CONTRACT`, regenerate on its tip and name the contract's old → new value from the
then-live one. A conflict in a generated file is resolved by regenerating, never by hand.

**No paid call. No new test function** (`tests/CLAUDE.md`: the default is none). The proofs are `tsc`, `gate.py` and the shots.

## Re-test, run first
1. Run `.venv/bin/python scripts/complexity_ledger.py` and print its `p_served` and `p_unread_fields` rows.
   - At base they read 33 and 1.
   - The 33 are: `ArmContrast.{se_clustered,se_naive}`, `ArmReading.launches_unreplayed`, `{Bench,NoiseFloor,Verify}Pass.measured_datasets`, `EditSpread.{edit_effect_sd,n_edits}`, `EnvironmentReading.{best_subject,signal_sd,snr,spread}`, `Evidence.{chain_points,lift_profiles,order_confound,rank_agreement,spread}`, `GuardMember.{bench_defaults_pin,left_comparison}`, `HeadToHead.{covers_selection,ratio_reference}`, `HeadToHeadRow.{incurred_usd_ratio,optimizer_incurred_usd_ratio,worked_ratio}`, `LiftProfile.lifted`, `MemberAddress.pass_role`, `NodeConfigParam.permitted_stated`, `OrderConfound.spend_vs_order`, `RankAgreement.mean_rank`, `RunStanding.candidates_tested`, `StampedEnvelope.sequence`, `UnreadPair.ranked_by`, `VerifySaturated.already_measured`.
2. Run each link's "Wrong" grep. **Stop-if:** a grep prints a reader. That field is already shown: drop it from its link, say so, and go on.
3. Run `.venv/bin/python scripts/gate.py --only offline-run`, which builds `.gate_cache/legs/`.
   - On the shot server (§ Screenshots), or through each read's terminal verb, print per shown field either `non-null on <leg>` or `null on every leg`.
   - The fields to check: an evidence subject's `ability`; `CellsResponse.ruler.state`; the four standing fields; `overlap_line.triggered`; an `Estimate` with `se`.
   - Print each command beside its output.

## Symptoms
Your report carries a **Symptoms** appendix: every shape that felt wrong in a file you read, one line each, `path:line`. Fix only what a link decides. Already seen while planning:
1. `MeasurementsPane.tsx:184-200` words its summary sentence in the browser ("no ruler: thresholds …", "ranked by …").
2. `WinnerStanding.tsx` words "{improved} promoted, {advanced} separated".
3. There are two k/v `Fact` renderers: `SearchpointDocument.tsx:254` and `shell/SpendBuckets.tsx:57`.
4. There are 19 ad hoc `<details>` (15 files) in `webapp/components` and no primitive.
5. `optimizers/potter/dispatch/injections/panels.py:809` formats θ ±se by hand (`:+.3f`).
6. `SampleSetControl.tsx:45-50,82` words its hover sentences in the browser.

## The keys
**Landing key `L`: not moved** (`2fe054c24283340f`).
- The models reshaped in Links 1-2 are unrecorded. They reach no record kind, member model or kept command answer, the three parts that `scripts/build_specs.py::landing_key_table` hashes.
- The computed fields of Links 4-5 sit on recorded models (`Estimate`, `AbilityReading`). A filed model drops its computed fields. r24a added `Estimate.point/band/text` this way with `L` unmoved (commit `1f25d3446`).
- A `Worded` table and a webapp file are not in that table either.
- Check at every link: `python scripts/build_specs.py` leaves `promptpotter/infrastructure/landing_key.json` byte-identical.

**`SERVED_CONTRACT`** (`presentation/api/served_contract.py:4`, at `db399d85cef94a93`).
- It moves in Links 1, 2, 4 and 5. `scripts/build_ts_types.py::_served_contract` hashes only `app.openapi()`'s paths and components.
- It stays at Links 3 and 6. Link 6's word table is emitted as a TS const by `build_ts_types.py::_word_tables`, never into openapi.
- Print old → new at each link.

**`equals-main` (`gate.py --against 5cd7c7af3`).**
- Expected: every leg's first verdict reads `UNMOVED` (decisions and requests).
- The second verdict is expected to read `derived UNMOVED`.
  - A filed model drops its computed fields, and `served.json` never held an `Estimate` (r24a, `1f25d3446`).
  - The controlled entry's `head_to_head.json` (`scripts/offline_run.py:1686`) is written and read by nothing in `scripts`, `tests` or `promptpotter` (`git grep -n "head_to_head.json"` prints only that line). It is not among `offline_run.py::derived_files`; confirm that.
  - A derived move is printed and named, never a stop. Do not add `--derived`.
- **Stop-if:** a first verdict moves, or `python scripts/offline_run.py --digests` differs from base. Either means an injection or a request dumps an `Estimate` or `AbilityReading` whole. Name it, and stop that link.

**Served bytes.** Print the largest `dashboard.json` read at base and at the tip.

## Order
Links 1 → 6, deletions first (common.md).
- Links 1 and 2 are each their own commit.
- A Q2 "keep" means the lander reverts those two commits, and their readings then need webapp readers.

## Link 1 [SERVED_CONTRACT]. The evidence read serves no reading that nobody reads
**Wrong:** these are served on GET evidence. Nothing reads them except the read that builds them and the terminal's whole-model walk (`promptpotter/application/views/render/evidence.py`). `git grep -nw` over `tests scripts` names none of them.
- `Evidence` (`application/evidence/read.py:123`): `chain_points` (`:130`), `order_confound` (`:145`), `environments` (`:146`), `rank_agreement` (`:147`), `lift_profiles` (`:148`), `spread` (`:153`).

**The decision:**
- **`Evidence` loses those six fields.**
  - `chain_points` and the order-confound reading become locals of the read (`read.py:440-463`) and are passed to `_said` (`:159`) as arguments.
  - The "chains" and "order_confound" sentences stay word for word. The webapp reads them at `EvidenceDetail.tsx:141,183`.
- **`OrderConfound` stays as an unserved model.**
  - It drops `spend_vs_order` and its writer (`comparison.py:149,388`).
  - `SubjectCycle.spend_usd` (`subjects.py:95`) and its writer (`read.py:723`) go too: `comparison.py:388` was its one reader.
- **These are deleted, since no reader is left:**
  - `EnvironmentReading` and `environments` (`comparison.py:154-163,394-417`)
  - `RankAgreement` and `rank_agreement` (`:166-173,423-438`)
  - `LiftProfile` and `lift_profiles` (`:176-181,442-447`)
  - `EditSpread` and `_edit_spread` (`read.py:116-120,792-794`)
  - `shared/statistics.py::friedman` and `FriedmanReading` (`:325-348`; `comparison.py:431` is the only caller)
  - each import that goes with them (`read.py:13-29`, `comparison.py:15`). Grep each before deleting.
- **Keep `sample_sd`.** `l4/proxies.py:338` reads it.
- **`evidence/CLAUDE.md:12`:** delete its environment-table sentence. Its `ArmReplicate` sentence stays.

**Dropped (28 fields):**
- `Evidence`: 6
- `OrderConfound`'s `level_vs_order`, `spend_vs_order`, `n_subjects`, `order_confounded`: 4
- `EnvironmentReading`'s `cell`, `held_out`, `n_subjects`, `spread`, `signal_sd`, `snr`, `best_subject`: 7
- `RankAgreement`'s `n_cells`, `n_subjects`, `statistic`, `p_value`, `mean_rank`: 5
- `LiftProfile`'s `key`, `n_cells`, `lifted`: 3
- `EditSpread`'s 2
- `SubjectCycle.spend_usd`: 1

**Parity:** `promptpotter evidence` loses these lines without an edit of its own (Q2).

**Proof:** `python scripts/gate.py --changed` green. One commit; push `wip/r24-acted-on-fields-shown`.

## Link 2 [SERVED_CONTRACT]. The head-to-head serves its own row
**Wrong:**
- `HeadToHeadRow.member: GuardMember` (`application/evidence/head_to_head.py:253`) serves the guard's engine input whole.
- The browser reads only `member.purpose` and `member.bench_set` (`HeadToHeadVerdict.tsx:134,136`).
- These are served and read by no one:
  - `HeadToHeadRow.{incurred_usd_ratio,optimizer_incurred_usd_ratio,worked_ratio}` (`:264-266`)
  - `HeadToHead.covers_selection` (`:301`) and `ratio_reference` (`:309`)
  - `ArmContrast.{se_clustered,se_naive}` (`:288-289`)

**The decision:**
- **`HeadToHeadRow` serves `purpose: Purpose` and `bench_set: BenchSet | None` in place of `member`.**
  - `GuardMember` stays the engine's input, carried on `_Entry` (`:327`) as `member`.
  - `g.row.member` at `:379`, `:449` and `:457` becomes `g.member`.
  - The construction at `:510-536` gives `member` to `_Entry`, and `purpose` and `bench_set` to the row.
  - `HeadToHeadVerdict.tsx:134,136` read `r.purpose` and `r.bench_set`.
  - `GuardMember`'s docstring (`:165`, "its row serves it whole") is rewritten to say what it is now.
- **The ratios go:** the three ratio fields, `_ratios` (`:465-476`), its call (`:399`), `base` (`:367`), `ratio_reference` (`:309,410`) and the `None` arms (`:549-551`).
- **`covers_selection` goes** (`:301,404`), and with it `head_to_head`'s `asked` parameter (`:361`) and the `wanted` argument at `read.py:447`.
- **`ArmContrast` loses `se_clustered` and `se_naive`.**
  - `design_effect` is still computed from the locals at `:598`.
  - `scoring/paired.py:274-275` keeps its own pair; `tests/rules/test_paired_reading.py:448` reads it.

**Dropped (15 fields):**
- `HeadToHeadRow`'s `member` and its 3 ratios: 4
- `GuardMember`'s `budget`, `stopping`, `determinism`, `bench_defaults_pin`, `optimizer_models`, `human_intervened`, `left_comparison`: 7. Its `purpose` and `bench_set` move up onto the row.
- `HeadToHead`'s 2
- `ArmContrast`'s 2

**Holders:** as listed above. `scripts/offline_run.py::head_to_head_read` and `tests/journeys/` name none of them.
`scripts/offline_run.py:1686,1726-1728` and `tests/journeys/served_leg.py:742-749` dump the table or its contrasts
whole and name no dropped field; they stay unedited. `tests/rules/test_paired_reading.py:373-415` builds
`GuardMember` (the engine input, kept) and stays green.

**Parity:** `promptpotter evidence` loses these lines (Q2).

**Proof:** as in Link 1.

## Link 3 [no key]. One fold primitive, and a winner's standing shown
**Wrong:**
- These `RunStanding` fields have no webapp reader:
  - `rounds_without_advance` (`domain/run_standing.py:283`)
  - `candidates_tested` (`:297`)
  - `search_usd` (`:298`)
  - `worked_s` (`:299`)
- They are served at `domain/hierarchy.py:224` and `:483` (a cycle's and an inner cycle's `facts.standing`) and at `domain/dashboard_fold.py:206` (`run_standing`).
- `git grep -nE "candidates_tested|rounds_without_advance|search_usd" -- webapp/components webapp/lib ':!*.generated.*'` prints nothing.
- The webapp's one source for a standing is `useViewedCycle()?.facts.standing` (`LeaderPane.tsx:39`). `WinnerStanding.tsx` shows only `rounds_closed`, `improved` and `advanced`.

**The decision:**
- **Add a new primitive, `webapp/components/ui/Details.tsx`**, with `Details.module.css`, exported from `ui/index.ts`. Every fold this chain adds is this one.
  - It renders a native `<details>`: a `summary`, then a `<dl>` of labeled facts.
  - A label is a JSX literal naming the field, as a `DataTable` column label is.
  - A value is a served word, or a number formatted by `lib/format.ts`. It is never a sentence composed in the browser.
  - Its initial `open` is `!useMediaQuery("(max-width: 880px)")` (`webapp/lib/hooks/useMediaQuery.ts`, the ui
    layer's one mechanism), read once at mount. 880px is the phone breakpoint the CSS uses. After that, a person's toggle stands.
- **`WinnerStanding.tsx`:** under its line, add a `Details` with summary `standing`. Its facts:
  - rounds without an advance
  - candidates tested
  - search spend: `fmtUsd(search_usd)`
  - worked: `fmtDuration(worked_s)`

  A null renders `PLACEHOLDER` (`format.ts:16`), never `$0`. The `rounds_closed === 0` early return stays.

**Shown (4).** Holders: `WinnerStanding.tsx` and its one mount, `LeaderPane.tsx:119`.

**Parity:**
- The terminal prints `rounds_without_advance` (`promptpotter/application/views/readout.py:529`).
- It words `search_usd` and `candidates_tested` in the climb (`run_standing.py::_climb`).
- The climb reads `worked_s` (`run_standing.py:238`). Name in the report what it prints; nothing is fixed here.

**Proof:** as in Link 1.

## Link 4 [SERVED_CONTRACT]. An estimate's se is served as a word and shown by one renderer
**Wrong:**
- `Estimate.se` (`domain/paired_reading.py:410`) has no word and no webapp reader. `git grep -nE "\.se\b" -- webapp/components webapp/lib ':!*.generated.*'` prints nothing.
- Each of these sites renders the served `text` by hand:
  - `OuterSignalPanel.tsx:55,111`
  - `measurements/columns.tsx:47,66`
  - `SearchpointDocument.tsx:175,188,206`
  - `VerifyReading.tsx:28,29,40,41,55`
  - `HeadToHeadVerdict.tsx:179`
  - `files/RoundFileView.tsx:23`
- `lib/format.ts::fmtUnit` cannot word an se. It prints a level, and theta's prefix makes an se read "θ 0.12" (`UNIT_FORMATS`, `paired_reading.py:338-349`).

**The decision:**
- **`Estimate` serves `se_text: str | None`**, a computed field placed beside `point`, `band` and `text` (`:431-457`).
  - Its value is `None` where `se` is `None`.
  - Otherwise it is `"se"`, NBSP, `_number(se, fmt, fmt.lift_digits, "")`, NBSP, `fmt.lift_word`. Unsigned, in the lift's digits and word: "se 3.1 pts", "se 0.120 logits".
  - Its description: `"SERVED: the standard error alone, in the unit's lift word; null where none was taken."`
- **Add a new primitive, `webapp/components/ui/EstimateText.tsx`**, taking `{ estimate: Estimate }`.
  - It renders the served `text`, then the served `se_text` in a muted span.
  - On a desktop the se sits inline. At ≤880px it is its own muted line under the text, via CSS `display: block`, never folded (Q3).
  - It renders no `<details>`, so it is valid inside `<p>`, `<strong>` and a table cell.
- **Every site above renders `<EstimateText>` in place of an `Estimate`'s `text`.** `tsc` names the type.
  - A template-string host (`SearchpointDocument.tsx:175,188`, `OuterSignalPanel.tsx:55`) becomes JSX around it.
  - A host that needs a string (a `title`, an `aria-label`, a chart label) keeps `text` and is listed in the report.
- **Sites that render `point` and `band` piecewise as compact marks keep their layout:** `EvidenceCharts.tsx:138-139`, `FactorGrid.tsx:46-47`, `HeadToHeadVerdict.tsx:79-92`, `SearchpointDocument.tsx:184`.

**Shown (1).**

**Parity:** the terminal prints `se` where it walks a model (`evidence`). Its readout lines print `text` alone. Say so; do not fix it.

**Proof:** as in Link 1, plus `equals-main`'s first verdict unmoved.

## Link 5 [SERVED_CONTRACT]. θ and its ruler shown
**Wrong:**
- `SubjectReading.ability: AbilityReading | None` (`application/evidence/subjects.py:132`) is served on GET evidence. `git grep -nE "\.ability\b" -- webapp/components webapp/lib` prints nothing. Its unread fields:
  - `AbilityReading` (`domain/ruler.py:306`): `theta`, `se`, `cells`, `ruler_span`, `round_span`, `calibration_model`, `caveat`, `unlinked`, `pinned_share`
  - `RulerStamp` (`:59`): `id`, `version`, `own` (`RulerOwn`, `:42`: `campaign`, `since`), `scope` (`RulerScope`, `:25`: `scorer`, `dataset`), `excluded`
- `CellsResponse.ruler: RulerStanding` (`domain/cell_rows.py:199`; `state`, `calibration_model`, `ruler.py:270`) has no webapp reader.

**The decision:**
- **`AbilityReading` serves `level: Estimate | None`**, a computed field.
  - Its value is `Estimate.normal(theta, se, unit="theta", form="level", n=cells)`. θ ± se is an estimate, so its words are `Estimate`'s, `se_text` included.
  - It is `None` where `ruler.py::withheld(caveat)` holds. `ThetaCaveat.withholds` is the domain's one rule: under such a caveat θ is not ability, "so no level or lift reads it".
  - The terminal prints the number and then a notice (`promptpotter/application/views/render/ansi.py:210-212`). The browser serves no level and no band for a θ that is not ability.
  - Its description: `"SERVED: θ as a level with its 95% band and se; null where the caveat withholds θ."`
- **`EvidenceDetail.tsx` gains a `Section`** (`:34`) titled "Ability (θ)", shown where any subject has an ability. It is a `DataTable` with one row per such subject, in served order. Its columns:
  - the subject's label
  - θ: `<EstimateText estimate={ability.level}>`. When `level` is null, this cell shows the caveat's `Said` instead.
  - cells
  - model: `calibration_model`, or `PLACEHOLDER`
  - caveat: `<Said tone={info.tone} label={info.label} detail={info.detail}/>` from `THETA_CAVEAT_INFO[caveat]`
    (`OuterSignalPanel.tsx:136` prints only the label as text)
- **Each row's last cell holds a `Details`** whose summary is `ruler <id> v<version>`.
  - Rows are measured, so a fold may grow one (`ui/Rows.tsx:85,193`).
  - Not `DataTable`'s `RowGroup` (`DataTable.tsx:17-22`): that groups rows of one column shape under a header, and a subject's ruler facts are not rows of this table.
  - Its facts:
    - scorer and dataset
    - own campaign and since; a null `own` renders `PLACEHOLDER`
    - excluded: the count, with the ids
    - ruler span and round span: `fmtLogits`, or `PLACEHOLDER`
    - unlinked
    - pinned share: `fmtUnit("rate", …)`, or `PLACEHOLDER`
- **`MeasurementsPane.tsx`'s summary** (`:184-200`) gains the ruler standing.
  - When fitted, it shows `δ ruler <calibration_model>`.
  - When not fitted, it shows `DELTA_STATE_LABEL.not_fitted` alone. That label is generated from `ruler.py:260` and already says "ruler".

**Shown (12):** the roadmap's 8 `AbilityReading` fields, `RulerStanding.calibration_model`, `RulerOwn.since`, `RulerScope.scorer` and `RulerStamp.excluded`.

**Riders (6):** `cells`, `RulerStamp.{id,version}`, `RulerOwn.campaign`, `RulerScope.dataset`, `RulerStanding.state`.

**Holders:** `EvidenceDetail.tsx` (mounted at `LeaderPane.tsx:72`) and `MeasurementsPane.tsx`.

**Parity:** `promptpotter evidence` prints `ability` whole. Say whether the cells verb prints `ruler`.

**Proof:** as in Link 4.

## Link 6 [no key]. An overlap's triggers shown
**Wrong:**
- `OverlapReading.triggered` (`domain/origin_panel.py:53`; each item a `TriggeredReading`, `:38`, holding a `trigger` `PanelTrigger`, `:20`, and a `reading` `PairedReading`) has no webapp reader.
  - It is served at `application/served_dashboard.py:263` (`overlap_line`), `domain/dashboard_rows.py:434` and `domain/round.py:166` (`origin_panel`).
  - The webapp reads `overlap_line` (`useCandidateBars.ts:27`) but never `triggered`.
- `PanelTrigger` has no words: `git grep -n "Worded\[PanelTrigger" -- promptpotter` prints nothing.
- The terminal says it at `promptpotter/application/views/render/primitives.py:36-51`: "triggered: {arm} {rate} (n=…)".
- The overlap picker that holds the overlap chip (`SampleSetControl.tsx:32`) renders only while `;samples=` is set, so it cannot host this.
- A triggered arm's rate already rides its overlap bar when it holds the whole panel (`origin_panel.py::line_by_individual` includes `triggered_rates`). What no screen says is which arms were triggered, and why. The new list carries that; it is not a second rate.

**The decision:**
- **`origin_panel.py` declares `PANEL_TRIGGER_INFO: Worded[PanelTrigger, PanelTriggerInfo]`**, where `PanelTriggerInfo` holds `label` and `detail`.
  - `N_MIN` gets the label `"triggered"` and the detail: "A proposal off the best-so-far line that walked its whole draw on at least the panel's minimum cells: it is read on the origin panel as a monitor, and no election reads it."
- **Add a new `webapp/components/candidates/OverlapTriggers.tsx`**, mounted in `CandidatesPane.tsx` beside `SampleSetControl` (`:280`) but outside the picker's guard.
  - It renders where `overlap.triggered.length > 0` and the bars are not cycles.
  - It is a `Details` with summary `triggered · <count>`, holding one fact per reading:
    - **the label:** the arm, `reading.b.address.arm.label`.
    - **a read pair:** `fmtUnit(headline.measurand.unit, headline.rate_b)` and `b.n` cells. These are served fields (`paired_reading.py:488-490,238`), the ones `origin_panel.py::_read_b_rates` reads.
    - **an unread pair:** `READING_STATE_INFO[state].label`.
    - **beside each:** the trigger's `PANEL_TRIGGER_INFO` label, with its detail through `ui/HoverCard`.

**Shown (1). Rider (1):** `TriggeredReading.trigger`.

**Parity:** the terminal already prints the triggered arms.

**For the lander, in your report under R24 (you edit neither file):**
- the R24 counts for `code-debt-cleanup.md:54,595`, set to the `p_served` that `complexity_ledger.py` prints at the tip
- the CHANGELOG line (§ CHANGELOG)

**Proof:**
- `gate.py --changed`, then at the tip `python scripts/gate.py --against 5cd7c7af3`.
- `p_served` reads 9 and `p_unread_fields` reads 1. Any other count is listed field by field.
- `git grep -nE "RankAgreement|kendall_w" -- promptpotter webapp ':!*.generated.*'` prints nothing.

## Stands (say each in the report, under R24)
These are the 9 fields left in `p_served`, plus one field outside it.
- **`ArmReading.launches_unreplayed`** (`domain/arm_reading.py:238`): the judge reads it (`tests/journeys/served_leg.py:480`). It can leave the wire only after a holdout change.
- **`{Bench,NoiseFloor,Verify}Pass.measured_datasets`** (`domain/verification.py:35`; engine-read at `:47-52` and `bench/line.py:232`) **and `VerifySaturated.already_measured`** (`domain/command_effects.py:65`; shown through the browser's fill of `VERIFY_WORDS`, `VerifyAction.tsx:173`).
  - verify-candidate keeps its answer (`commands/dispatcher.py::keeps_answer`).
  - The kept answer is the served one (`dispatcher.py::command_answer`), and it is hashed into the landing key (`build_specs.py::landing_key_table`, `"commands"`).
  - Leaving the served view needs a served answer apart from the kept one. That is its own root.
- **`MemberAddress.pass_role`** (`domain/paired_reading.py:229`): recorded, and read by address equality.
- **`UnreadPair.ranked_by`** (`:631`): recorded, and shown through the served `decided_on` (`dashboard_rows.py:608`).
- **`NodeConfigParam.permitted_stated`** (`pipeline_schema.py:782`): recorded and engine-read, and in r21's file set.
- **`StampedEnvelope.sequence`:** Q1. `p_unread_fields` stays 1.
- **Outside `p_served`: `DashboardFacts.defaults_drift`** (`roadmap.md:70`, "a masthead reader"). Its words are `records/run_wiring.py::DefaultsDrift.moved`, in r21's file set, so it waits on r21.

## Screenshots (the operator sees them before the landing; no deploy)
The repo has no tracked harness. `webapp/package.json:20` declares `@playwright/test`, and nothing runs it. A browser binary would be an install, which common.md forbids. Shoot once, at your tip:
1. **Check for a browser.** In `webapp/`, after `npm ci`, run `node -e "const {chromium}=require('@playwright/test');const p=chromium.executablePath();console.log(p,require('fs').existsSync(p))"` and print the output.
2. **If it prints `false`:** take no shots and install nothing. The SHOTS appendix lists each screen of step 4 with its view, its leg home and its state. The lander shoots them with the desk's harness.
3. **If it prints `true`:**
   1. Run `cd webapp && npm run build`, which writes `webapp/out/`.
   2. Write `/tmp/shoot.mjs` (never committed), using `require('@playwright/test').chromium`, and run it with `NODE_PATH=webapp/node_modules node /tmp/shoot.mjs`.
   3. **One server per leg home** (potter's straight home, the controlled home, the nested L4 home):
      - Copy the directory that holds `projects/` to `/tmp/h-<leg>`.
      - The nested home is `.gate_cache/legs/nested/potter/<key>/potter/data`. A straight or full leg's is `.../potter/<leg>/data` or `.../potter/data`. The controlled entry's is its `controlled/data`.
      - `find .gate_cache/legs -type d -name data -not -path "*/.inner/*"` lists them.
      - The script starts the server as its own child and kills it after that home's shots: `PROMPTPOTTER_HOME=/tmp/h-<leg> PROMPTPOTTER_ENV_FILE=/tmp/empty.env PROMPTPOTTER_AUTH=off .venv/bin/python -X utf8 -m uvicorn promptpotter.main:app --port 8014`, where `/tmp/empty.env` is an empty file.
      - So no process outlives a command.
   4. **Two contexts per screen**, each with `bypassCSP: true`:
      - phone: `{ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }`
      - desktop: `{ viewport: { width: 1440, height: 900 } }`
   5. **The URL:** `http://127.0.0.1:8014/#/<root>/<view>`.
      - `<root>` is a campaign's `facts.root` from `GET /api/v1/hierarchy?depth=0`.
      - The views are in `webapp/lib/address.ts::FAMILY_IDS` (`:9`).
      - View keys ride as `;name=value`.
   6. Wait until no `[aria-busy="true"]` remains, then shoot `fullPage: true`.
   7. On a phone, shoot each new fold twice: folded as loaded, and opened by a click on its summary.
4. **Screens:**
   - Link 2: the head-to-head verdict, on the controlled home.
   - Link 3: `leader` on the best subject.
   - Link 4: one screen per re-pointed component a leg serves. That is the searchpoint document; the verify reading, where a leg holds one; the head-to-head verdict; the outer signal panel, on the nested home; and the measurements table.
   - Link 5: `leader`'s evidence detail with ability rows, and the measurements pane with its ruler fact.
   - Link 6: `candidates` with a triggered reading.
   - A field that is null on every leg is shot as served and named "null on every leg: the lander mocks it". Never mock in the cloud.
5. **Where they go:** on the report branch `out/r24-acted-on-fields-shown-report`, under `shots/`, named `<link>-<view>-<phone|desktop>[-open].png`. Never put them on `arc/` or `wip/`. The SHOTS appendix maps each file to its screen, field, leg, and folded or open state.

## CHANGELOG (one line, Unreleased)
"The Leader pane shows a winner's standing (rounds without an advance, candidates tested, search spend, worked time) and each subject's θ with its se and ruler; every estimate shows its standard error; the Candidates pane lists the arms triggered onto the origin panel; on a phone each set folds into a details row. The evidence read no longer serves the environment table, rank agreement, lift profiles, edit spread, spend-vs-order, a head-to-head arm's guard inputs or its cost ratios, so `promptpotter evidence` no longer prints them."

## Not in this chain
- R24's other 17 bullets, classified under § WHAT IT CLOSES.
- The rows under § Stands.
- Symptoms 1-6.

## Report
On `out/r24-acted-on-fields-shown-report`, per common.md, in at most 400 words. Appendices:
- **Rows closed:** none whole. The RankAgreement fork was stale at base and its model is now deleted. The served-fields fork is narrowed from 33 to 9. The R24 counts are recounted.
- **Under R24:** each row of § Stands, with what you found.
- **Symptoms.**
- **SHOTS.**
- **Commands:** every command you ran, verbatim, beside its output line. Include, per link, `SERVED_CONTRACT` old → new, the `p_served` count and the ledger rows.

## Questions for the operator (not decided here; the chain is scoped around them)
- **Q1. `StampedEnvelope.sequence`: read it or drop it?**
  - Recommendation: read it. `useCycleEvents` resumes the tail from the last sequence it read, so a frame lost across a reopen is sent again instead of going missing without a word.
  - This chain leaves the field alone.
- **Q2. Links 1-2 delete 43 served fields, and `promptpotter evidence` stops printing them.** They are the environment table with its SNR, Friedman rank agreement, lift breadth, edit spread, spend-vs-order ρ, a head-to-head arm's guard inputs (budget, stopping, determinism, defaults pin, models, human intervention, acts that left the comparison), the cost ratios and the two contrast SEs.
  - Recommendation: delete them, per 12-11 ("drop the rest"). Nobody acts on them today. If dataset election needs per-environment SNR, it gets served then, with its own reader.
  - A "keep" means reverting those two commits at landing.
- **Q3. An estimate's se on a phone: a muted line under the estimate (built), or folded behind a tap?**
  - Recommendation: the line. It is one short token beside the value it qualifies.
  - A fold cannot sit inside the sentences and cells that carry estimates. The multi-fact sets (standing, ruler, triggers) do fold.
