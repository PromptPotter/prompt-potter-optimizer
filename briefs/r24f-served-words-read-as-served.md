# r24f-served-words-read-as-served: a number a person reads is worded once, by its served model; the browser's copy of Python's number format goes with the fact that held it; a served field has a reader

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/release/next` as you fetch it, once the WAITS-ON checks hold. **<REL>**
= <BASE> (no holdout is frozen for this chain).
Every `path:line` below was read at tree `12924fa1095102f46218083e103c8f805a07ad07` (r10b and r24e on
`818388667`; release/next stood at `e8083b394`, r10b landed, r24e next; r16b is NOT under it). Your census
re-reads each at <BASE> and reports any that moved.

`briefs/common.md` and `briefs/RUNNER.md` bind you; where they differ, this brief wins. **It differs in six ways:**
1. You file NO ledger row; `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` and `CHANGELOG.md` are the
   lander's. The report carries their lines verbatim.
2. `python scripts/gate.py --against <REL>` takes a revision. No xdist, no WSL gate, no paid call. The co-author
   line names the model you run as. Save every ~20 minutes: a `wip:` commit pushed to `wip/r24f`.
3. `scripts/complexity_ledger.py::BASELINE` and every generated file (`webapp/lib/api/types.generated.ts`,
   `webapp/lib/served-values.generated.ts`, `served_contract.py`, `docs/specs/*.generated.*`) you regenerate by its
   script, never by hand; the lander regenerates each after the cherry-pick.
   - **`p_served` never rises:** a word is read by name in the commit that adds it, and its float is read through
     it (link 6's rule, which is why link 6 runs first). `p_unread_fields` never rises.
   - **`package_lines` rises at links 2-4** by the words' lines (some forty words at four to five lines: about
     200, with the deletions in `webapp/` and `scripts/`). Each commit body states the row old → new and "served
     words replacing `webapp/lib/format.ts`'s copy".
4. **The holdout is not yours:** never edit `tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
   `scripts/leg_store.py`, `scripts/gatehouse/` or `scripts/gate.py`. Two hunks are yours by this brief and named
   in their commit bodies: `scripts/complexity_ledger.py::_served_unread` (link 6) and
   `scripts/build_ts_types.py` (link 5). One is the lander's: `scripts/gatehouse/graph.py:64,341-342` (link 5).
5. **r24g runs after you, never beside you** (it WAITS-ON this chain: both open
   `searchpoint/SearchpointDocument.tsx`, `files/RoundFileView.tsx`, `searchpoint/EvidenceCharts.tsx` and
   `application/evidence/read.py`). You never open `webapp/lib/ids.ts`, `lib/address.ts`, `lib/api/reads.ts`,
   `lib/state/`, `application/read_params.py` or `domain/command_payloads.py`.
6. **The files you edit are yours first.** `node-surface/MeasurementRun.tsx`, `node-surface/NodePane.tsx:414`,
   `node-surface/NodeConfigEditor.tsx:275-276` and `ingest/HeadToHeadArms.tsx:45` are this chain's lines; r10c
   (`node-surface/`) and r24h (`ingest/`) run after it.
   - **ONE file is shared with the money chain r16c, if it runs beside you:** `domain/spend_rollup.py`. Yours:
     computed words on `MeteredSpend` and its kinds (link 4). Theirs: the def `metered` and every fold. Its other
     files you never open: `domain/cycle_state.py`, `records/money.py`, `money_fold.py`, `spend_book.py`,
     `scoring/turns.py`, `backend.py`, `domain/scoring.py`, `telemetry.py`. `domain/spend.py`,
     `domain/records/provider.py` and `domain/money_text.py` are in none of its links' Owns: they are yours.
   - `total_incurred_usd`, the one spend sentence (`HeadToHeadVerdict.tsx:108-110`'s joins,
     `ansi.py:286-303`) and `SendWaiting.waits_on` are the draft `r24f-2`'s, not yours.
   - With r30i (`views/render/ansi.py:68`, `scripts/gatehouse/graph.py`), r19b (`application/inner/`), r10d
     (optimizer manifests) and the judge chains you share no file: you never open `ansi.py`.

**NOT LANDED:** `git grep -c "estimate-words" -- scripts/build_ts_types.py` prints 1 and
`git grep -c "function moneyPlaces" -- webapp/lib/format.ts` prints 1.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r24f origin/release/next`. If `origin/wip/r24f` exists,
continue from it. Push only `wip/r24f`, `arc/r24f`, `out/r24f-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you, named):**
- r24e is under it: `git grep -c "start-preview" -- promptpotter/application/read_params.py` ≥ 1 and
  `git grep -c "editOf" -- webapp/components/searchpoint/SteerForkPanel.tsx` prints nothing.
- Nothing of r16b is needed: the chain builds with or without `class SendWaiting` at <BASE>; say which you found.
- The census records at <BASE>: the landing key, `SERVED_CONTRACT`, and `complexity_ledger.py`'s `p_served`,
  `p_unread_fields`, `package_lines`, `test_facts`, `test_lines`.

**Every link ends the same way:** links 2-4 regenerate `types.generated.ts` and `served-values.generated.ts`
(`--served`, off the leg roots: webapp fixtures stand on them, and a required word the fixture lacks fails `tsc`)
before the gate; then `python scripts/gate.py --changed` green, one commit naming `r24f link N` (three one-line
bullets: probes before → after; the ledger lines the report carries; smells fixed), then
`git push origin arc/r24f:refs/heads/wip/r24f`. Link 5, the last, alone may end with `--changed` red on the one
`gatehouse/graph.py` path it orphans: say so in its body.

## ROOT IT CLOSES
R24 (`code-debt-cleanup.md` § R24 · One wire model per subject; a surface words nothing; a served field has a
reader), its row "A derivation the browser runs holds a fact that serving it would delete": "the server serves
the number, word or body … the fact pinning it goes when it is served" (`tests/CLAUDE.md` § When a test exists,
rung 2). The derivation is `webapp/lib/format.ts`'s `moneyPlaces`, `fixed` and `numberIn`: Python's
`money_places` and `_number` (`domain/paired_reading.py:354-372`) written again, held equal by
`lib/__tests__/format.test.ts` over a generated table. The root: **every scalar the browser formats in a
measurand's unit reads a served word, except the named survivors below**, and the browser's copy goes.

**It costs no key and no step.** A computed word is in no hashed schema (`scripts/build_specs.py:91-102` hashes
`model_json_schema()` in validation mode) and in no file whose door is `filed_dump` / `filed_json`
(`domain/strict_model.py:42-50`; records at `infrastructure/store/read_model.py:954,958`, round files at
`domain/round.py:40`, the dashboard projection at `infrastructure/projections/live_dashboard.py:37`). The
`potter` leg's whole `data/` tree holds none of today's computed keys. P moves; L does not.

**The word's two forms** (the runner chooses none: the table says which).
- **Computed:** where the float's model holds its unit (a literal or its own field), one
  `computed_field` `x_text`, built by the one formatter (`level_text`, `lift_text`, `usd_text`), as
  `Estimate.se_text` is.
- **Built:** where the unit lives on a parent, a plain served field `x_text: str | None` its builder fills with
  the same formatter (the form of `MeteredSpend.bill`, `rate_priced_line`, `buckets_line`,
  `domain/spend_rollup.py:306-332`). Allowed only on a model no file holds: census (b) proves it per class
  (`complexity_ledger.py:617` `_recorded_models()` does not reach it and no `write_*` door dumps it). A recorded
  class stops that field, named.
- **Null:** `x_text` is null where `x` is null (`Estimate.se_text`'s form), never `level_text(None)`'s `—`. The
  browser keeps its own null branch (`HeadToHeadArms.tsx:45` "Unpriced…", `NodeConfigEditor.tsx:276` `?`,
  `DatasetPickList.tsx:46` empty).
- The float stays served beside its word: it is the measured number (REST, `--json`, sorting, plots).
- A fixed label the browser sets beside a word ("in", "out", "of prompt", "per $") stays the browser's.

| Float | Model | Where its unit is | Form | Link |
|---|---|---|---|---|
| `MeasuredLift.rate_a`, `rate_b` | `domain/paired_reading.py` | its own `measurand.unit` | computed | 2 |
| `cell_effect_sd`, `subject_effect_sd`, `residual_sd` | `evidence/comparison.py:108` `EvidenceVariance` | the evidence's measurand, a parent | built | 2 |
| `lens_value` | `domain/hierarchy.py:417` | literal `score` | computed | 2 |
| `OriginEntry.origin_fitness` | `application/origin_listing.py:56` | literal `score` | computed | 2 |
| `pinned_share` | `domain/ruler.py:324` | literal `rate` | computed | 2 |
| `search_usd` | `domain/bench.py` / `run_standing.py` (census names the served class) | literal `usd` | computed | 2 |
| `lift_per_usd` | `domain/bench.py:363` `LiftCost` | handed beside it at `run_standing.py:255` | **no new word**: the browser reads the served `ClimbRate` word | 2 |
| `CellRow.fitness`, `Cell.fitness`, `DatasetItem.mean_fitness`, `HardSampleCell.fitness` | `domain/cell_rows.py:47,107,145,172` | `fitness_unit` on the response | built | 3 |
| a cell's and a span's `seconds`, `cost_usd`, `rate_priced_usd` | `domain/cell_rows.py`, `views/measurement_log.py` | literals | computed | 3 |
| `BackendWarningRecord.wait_s` | `domain/records/provider.py:19` (a record) | literal `seconds` | computed | 3 |
| `TokenAccount.input`, `output` | `domain/spend.py:22` (inside a record) | literal `tokens` | computed | 3 |
| `PrefixReading.share` | `domain/spend.py:125` | literal `rate` | computed | 3 |
| `input_usd_per_mtok`, `output_usd_per_mtok`, the card's token counts | the model-capability model (census) | literals | computed | 3 |
| `MeteredSpend.incurred_usd`, `metered_usd`, each kind's `metered_usd` | `domain/spend_rollup.py` | literal `usd` | computed | 4 |
| `LifetimeSpend.billed_tokens` | `domain/money_text.py:76` | literal `tokens` | computed | 4 |
| `cell_reserve_usd` | `application/served_dashboard.py` (look-ahead) | literal `usd` | computed | 4 |
| a draft price's `usd` | `application/head_to_head_price.py` | literal `usd` | computed | 4 |
| a subject's spend to its round | `application/evidence/subjects.py::SubjectReading` | literal `usd` | its own float, and a computed word over it | 4 |
| `MeteredSpend.replay_share` | `domain/spend_rollup.py` | — | **no word**: `replay_line` is served already | 4 |

**Rows in:**

| R24 row | Link | After this chain |
|---|---|---|
| Header probe: `p_served` 9, `p_unread_fields` 1 | 6 | `p_served` → the named survivors; `p_unread_fields` → 0 (r16b's `waits_on`, if under <BASE>, is r24f-2's) |
| Numbers and words: `lib/format.ts`'s unit formatters | 1-5 | the unit formatters are gone; one plot formatter and seven named survivors stand |
| The types builder reads a float's digits as a minted id (r16b's symptom; a row once r16b lands) | 5 | gone |

**Rows out** (each one line; the lander files or keeps them):
- **Seven formatters still standing in `webapp/`, none a measurand's unit formatter, to file under R24:**
  `fmtSigned` (`RoundFileView.tsx:65`: a formula's term, which has no served unit), `fmtPValue` (4 callers: a
  p-value's stars, worded nowhere in Python), `fmtCompact` (9: bare counts), `fmtBytes` (10: file sizes),
  `fmtDuration` (5) and `fmtSecs` (1) (elapsed time, which `shared/clock.py::duration_words` also words), and
  `HeadToHeadVerdict.tsx:199` `design_effect.toFixed(2)` (a unitless ratio). Root for each: its served model
  words it.
- **A cap-ended arm serves no end**: its own chain, after r16c. L moves: `Measured` gains the walk's end at
  `application/scoring/arm_states.py::conclude` (`:106-116`, where `keep_cut`'s `WalkEnd.BUDGET` is dropped), a
  recorded member (`domain/records/rounds.py:137`) with one landing step; it opens `scoring/turns.py`.
- The `lib/ids.ts` parsers, **A dataset-cells read holds its own address**, **A `Validated` hands its body what
  it located**, **A listed campaign's Delete is typed nullable**: chain **r24g** (WAITS-ON this chain).
- **The one spend sentence** (`MeteredSpend.replay_line`, `SpendRollup.billed_beside_incurred` and
  `render/ansi.py:286-303` word it three ways), `SpendRollup.total_incurred_usd`, `SendWaiting.waits_on`: draft
  **r24f-2** (WAITS-ON r16c landed).
- **An inner row names its outer arm by its id** (`domain/narration.py::on_enclosing_ray`), `SnippetLibrary.tsx`'s
  `FACET_LABEL`, **A leaf's kind is declared but never served**, **The draft wire restates the draft**, **A pair's
  config diff rides only pairs whose members read under the metric**: chain **r24h**, after this chain and r24g.
- `node-surface/L1Variants.tsx`'s quote join: **r10c**, after this chain.
- **A stream resumed past a shortened ledger is held by no leg**: judge chain **h24f**.
- Chain **r24i** (the terminal words nothing; after r10d, r10b and r30i): **EP 08 wording**, **A check-in says
  nothing on the terminal**, **The readout words a run's blocks beside the fold**, **Money and fitness are still
  formatted by hand**, **Machine status and install spend word their jobs shapes by hand**, **GEPA's minibatch
  gate is read on a composite no readout explains**, the Nit `views/render/evidence.py · _model_lines`, and the
  terminal lines that still format a worded field by hand: `ansi.py:67` (`InitClosed.origin_fitness`,
  `domain/phase_acts.py:300`), `ansi.py:185,341`, `render/sample.py:87`.
- Root E: the lander re-tests it when r24g and r24h have landed.

## Proof, tests and the holdouts
- **No new test.** Link 5 DELETES `webapp/lib/__tests__/format.test.ts` and its generated table with the code
  they pinned. Every word is Python's own, so nothing is left to hold equal.
- **No file gains a byte.** Under `--against <REL>` every leg's raw home (ledger lines, round files,
  `dashboard.json`) is byte-equal and every trace and `equals-main` read `UNMOVED`; only derived served files
  move, and only by the words. A moved raw file is a word that reached a file (about 60 bare `model_dump` calls
  stand in `promptpotter/`, unaudited): stop that word and name the dump.

## Symptoms at BASE (read before link 6)
1. `webapp/lib/derivations/paired-reading.ts:26`: `fmtLift(unit, lift.estimate.value)` words `lift.estimate.point`
   again. Link 1.
2. `searchpoint/SubjectHeadline.tsx:7,24`, `node-surface/MeasurementRun.tsx:123,216`, `files/RoundFileView.tsx:68`,
   `candidates/FitnessRankSummary.tsx:53`, `searchpoint/SearchpointDocument.tsx:168,224`: each takes an
   `Estimate`'s `.value` and prints it under a unit the browser names. `searchpoint/VerifyReading.tsx:32,46` do
   it through `fmtSigned` (`fitness_difference`, `composite_difference`: `Estimate | None`,
   `domain/verification.py:121-122`). The terminal does it at `views/render/primitives.py:205-206`. Link 1.
3. `webapp/lib/format.ts:72` `moneyPlaces`, `:116` `fixed`, `:126` `numberIn`: Python again by their own
   comments; `paired_reading.py:355` names the TS twin. `fmtPct1` has no caller. Link 5.
4. `format.ts:79` `fmtUsd` is `fmtUnit("usd", …)` under a second name; `:160` `fmtMetric` has one caller.
   Links 4 and 5.
5. `searchpoint/LeaderRoster.tsx:71`: the browser picks a subject's spend out of `cycle.spend_to_round` by the
   reading's round (`application/evidence/subjects.py:95`, built at `evidence/read.py:671-690`). Link 4.
6. `searchpoint/HeadToHeadVerdict.tsx:99`: the browser words a lift per dollar that `run_standing.py:251-256`
   already words as a `ClimbRate`. Link 2.
7. `scripts/build_ts_types.py:622-623` `_MINTED` and `_SHORT`: the left guard `(?<![0-9a-zA-Z])` admits a `.`,
   so six or more digits after a decimal point read as a minted id. Link 5.
8. `application/served_dashboard.py:605-610` cuts the closed series' stamp from `model_dump(mode="json")` of
   passes and bills, computed words included: an identity cut from a served dump, where `filed_dump` is the
   rule. Not yours; report whether link 2 or 4 moves it.

## The keys
- **L (landing key): unmoved at every link.** **Stop-if (every link):** the key moves → a word was added as a
  stored field; fix its form or stop.
- **T (treatment digests): unmoved**, `--digests` at base and tip line for line.
- **P (`SERVED_CONTRACT`): unmoved at links 6, 1 and 5; moves at 2, 3 and 4.** Name each value before → after.
- **B / decisions:** none moves. Raw homes byte-equal (§ Proof).
- **`p_served` per link:** 6: 9 → the survivors (2, or 3 with `measured_datasets`). 1-5: unmoved, the counter's
  list quoted in each of links 2-4's reports.

## What the planner and the critics trialled
The 49 formatter lines (27 files) were read and sorted: 8 re-word an `Estimate`, 9 are plotted points, 32 are
scalars. `complexity_ledger.py`'s two counters were made to print their lists (link 6's table), and each field
was read against the engine. Measured on leg homes: `potter`'s `dashboard.json` is 147,142 bytes and holds 210
scalars this chain words (`rate_a`/`rate_b` 108, `fitness` 46, `tokens` and `share` 54), about +5 KB;
`potter/crossed-l2`'s `served.json` is 331,667 bytes with 33, under 1 KB more. A `CellRow` is about 170-200
bytes and one `fitness_text` adds about 22, so a thousand-row page grows about 22 KB before compression.
**No cap is added.** Nothing was built.

## Order
**6, 1, 2, 3, 4, 5.** 6 first: its counter rule is what keeps `p_served` level under 2-4. 1 moves no contract.
2, 3 and 4 each serve one family's words and delete its `fmt*` calls; each is landable alone. 5 deletes the copy
and needs 1-4.

## Census (no commit; its output opens the report)
(a) The formatter lines at <BASE> (`git grep -n "fmtUnit(\|fmtUsd(\|fmtLift(\|fmtMetric(\|fmtSigned(" -- webapp
':!webapp/lib/format.ts' ':!*.generated.*' ':!*test*'`), each binned *estimate* / *scalar* (its row of the form
table) / *plotted* / *survivor*. A scalar the table lacks is placed in its model family's link, with its form
by the table's rule, and said.
(b) For each model the table words: is it recorded or dumped to a file (decides *built*'s permission); and every
terminal line that formats the same field: `git grep -n "level_text\|usd_text\|lift_text\|:\.[0-9][f%]" --
promptpotter/application/views promptpotter/domain/narration.py`. Each hit on a worded field is either in its
link's Owns (it reads the word) or named out to r24i or r24f-2. `render/answers.py:281-294` words a price's cell
by hand: place it.
(c) `p_served`'s and `p_unread_fields`' lists at <BASE> against link 6's table; whether the counter takes a
test file as a reading site.
(d) Whether the head-to-head read serves the `ClimbRate` word for `lift_per_usd` (link 2).
(e) Entry points: a word on a served model reaches the CLI, `/potter-run`, `embedded_run.py`, REST and the webapp
by the model itself. For each worded field, the terminal line that prints it: reads the word (yours), or still
formats by hand (named, with its chain).
(f) Chromium: `ls ~/.cache/ms-playwright 2>/dev/null`; missing → you shoot nothing and install nothing.

## Link 6 (first): a served field has a reader, and a word's reader reads its float
**Decision** (roadmap § Forks, R24, 12-11): an acted-on field is shown; an engine-read or recorded field leaves
the count by the door the counter already declares, never by leaving its model. And one counter rule: a served
property `x` whose sibling `x_text` on the same schema has an outside reader is read.

| Model.field | What reads it | This link |
|---|---|---|
| `VerifySaturated.already_measured` | shown already: `VERIFY_WORDS` filled at `searchpoint/VerifyAction.tsx:173`, `cli/commands/measure.py:93`; marked in `complexity_ledger.py:640` `_READ_UNSEEN` | no model or surface edit |
| `MemberAddress.pass_role` | `scoring/paired.py:172` tells two passes of one individual apart; recorded; marked at `complexity_ledger.py:642` | no model or surface edit |
| `UnreadPair.ranked_by` | worded by `paired_reading.py:647-650` `decided_text`, served as `decided_on` | one `_READ_UNSEEN` mark naming `UnreadPair.decided_text` |
| `BenchPass` / `NoiseFloorPass` / `VerifyPass` `.measured_datasets` | `verification.py:48-52` `by_dataset()` → `bench/line.py:232` decides whether a bench pass serves an own level | never dropped. Census: does any surface say why a bench pass serves no own level? None → that reason is served on the bench reading and printed in the browser and the terminal |
| `ArmReading.launches_unreplayed` | `arm_reading.py:323`; the holdout `served_leg.py:491` | shown, as what it says (`arm_reading.py:238-241`: launch lines no scored row answered replayed), on the Ability row's details and the terminal's arm line |
| `NodeConfigParam.permitted_stated` | `pipeline_schema.py:1035` builds the search narrowing | survivor: its browser reader is `node-surface/`'s, r10c's |
| `SpendRollup.total_incurred_usd` | `spend_rollup.py:253,323` | survivor: r24f-2's |
| `DatasetBasis.opened_from_origin` (`p_unread_fields`) | `application/datasets/ingest.py:130` compares the whole basis | `ingest.py:130` reads `dataset` and `opened_from_origin is None` by name |

**Owns.** `scripts/complexity_ledger.py::_served_unread` (`:529-542`): it reads the `_READ_UNSEEN` door
`_unread_fields` reads, and the word rule above; one hunk, yours. `_READ_UNSEEN`;
`application/datasets/ingest.py:130`; `domain/arm_reading.py` and `domain/verification.py` only for a shown
word; the one component and render def per shown field.
**Probes.** `p_served` 9 → the survivors, each named: `permitted_stated`, `total_incurred_usd`, and
`measured_datasets` if stop-if 2 fires. `p_unread_fields` 1 → 0 (2 → 1, `waits_on`, if r16b is under <BASE>).
**Stop-if.** (1) A field's drop or move would change L, a record, or an engine line that reads it
(`git grep -n "\.<field>\b" -- promptpotter`): it stays, named. (2) A shown field needs a new pane or table:
stop that field and list it for the operator.
**Shots owed:** each surface that gains a field, 390×844 first.

## Link 1: an estimate is read by its served `point`, on every surface
**Decision.** Where an `Estimate` is served, a surface prints `point` (or `text`), never its `value` through a
formatter, and never under a unit it names.
**Owns.** Symptoms 1 and 2's lines; `lib/derivations/paired-reading.ts::pairText`'s lift facet;
`views/render/primitives.py:205-206`.
**Change.** Each site reads `.point` off the estimate it holds (`own.fitness`, `own.composite`,
`lift.estimate`, `fitness_difference`, `composite_difference`); a null estimate keeps today's placeholder.
`FitnessRankSummary.tsx:53` prints both sides under `composite.unit` (link 2 gives `lens_value` its word).
**Words may move:** an own level's fitness is in its scorer's unit (`domain/fitness_fold.py:266`), so a
headline may read `62%` where it read `0.62`, and a verify difference `+5 pts` where it read `+0.05`, in the
browser and the terminal alike. Report each; CHANGELOG: "`### Fixed` A candidate's fitness, composite and
verify difference read in their own unit on every pane and in the terminal."
**Probes.** `git grep -cE "fmt(Unit|Lift|Signed)\(.*\.value\b" -- webapp/components webapp/lib/derivations`
files → nothing. `git grep -c 'fmtUnit("score"' -- webapp/components` 6 files → 2, named
(`FitnessRankSummary.tsx`'s `lens_value`, `ingest/DatasetPickList.tsx:46`).
`git grep -c "\.value, " -- promptpotter/application/views/render/primitives.py` falls by 2. `p_served` unmoved.
**Stop-if.** A site's value is a bare float at <BASE>, not an `Estimate`: it is link 2's; name it there.
**Shots owed:** the searchpoint headline and composite fact, the rank summary, a round file's arm, a verify
reading, at 390×844 and 1280×800; the terminal's round table.

## Link 2: a reading's numbers are worded
**Owns** (the form table's link-2 rows; model → the site that reads its word):
- `MeasuredLift` `rate_a`, `rate_b` → `paired-reading.ts:27`, `SearchpointDocument.tsx:208`,
  `candidates/OverlapTriggers.tsx:20`.
- `EvidenceVariance`'s three (built by its builder in `evidence/comparison.py`) →
  `searchpoint/EvidenceDetail.tsx:186,190,194`; `pinned_share` → `:256`.
- `lens_value` → `FitnessRankSummary.tsx:53`. `search_usd` → `searchpoint/WinnerStanding.tsx:30`.
- `OriginEntry.origin_fitness` → `ingest/DatasetPickList.tsx:46`.
- `lift_per_usd` → `HeadToHeadVerdict.tsx:99` reads the served `ClimbRate` word where the head-to-head read
  serves one (census d); else a built word on `LiftCost`'s parent, filled where `run_standing.py:255` is handed
  the unit. Never a word on `LiftCost`.
**Probes.** `git grep -c "fmtUnit(\|fmtLift(" --` over those eight webapp files: each count falls to its plotted
or money lines, named. `git grep -c 'fmtUnit("score"' -- webapp/components` 2 → nothing. `p_served` unmoved;
the counter's list quoted.
**Stop-if.** A *built* word's class is recorded or dumped to a file (census b): stop that field, named.
**Shots owed:** Leader's evidence detail, the head-to-head verdict, the winner's standing, the dataset pick
list; 390×844 first.

## Link 3: a measurement's numbers are worded
**Owns.** `domain/cell_rows.py` and `application/views/measurement_log.py` (the cells' `fitness` and
`mean_fitness` built where `fitness_unit` is known; `seconds`, `cost_usd`, `rate_priced_usd` computed) →
`measurements/MeasurementsPane.tsx:201,296`, `measurements/OpenedCell.tsx:21,75,91,95,116,154`,
`chat/HardSamplesPreview.tsx:97`, and `views/render/answers.py:162` (`mean_fitness:.3f` reads the word: `0.620
score` becomes the unit's form, a moved word to report).
`domain/records/provider.py::BackendWarningRecord.wait_s` → `pipeline/BackendRetries.tsx:24`.
`domain/spend.py::TokenAccount` → `SearchpointDocument.tsx:241`; `PrefixReading.share` →
`node-surface/NodePane.tsx:414` (`domain/narration.py:483`'s `prefix.share:.0%` reads the word).
The model card's prices and token counts → `node-surface/NodeConfigEditor.tsx:275-276`.
**Recorded classes.** `wait_s` and `TokenAccount` are on recorded classes (`domain/records/llm_calls.py:51`
holds a `TokenAccount`): a computed word is in no file (`read_model.py:958` files by `filed_dump`), and § Proof's
byte-equal homes hold that. If either moves a raw file, that field stops, named.
**Probes.** `git grep -c "fmtUnit(" --` over those seven webapp files → nothing. `p_served` unmoved; the
counter's list quoted.
**Size.** Report one leg's `dataset-cells` body before and after, read in-process on the leg's data root (no
leg's `served.json` holds it; the planner's estimate is +22 KB per thousand rows). No cap is added.
**Stop-if.** As link 2.
**Shots owed:** the measurement log, an opened cell with spans, the hard-samples preview, the node pane's
prefix line and model card; 390×844 first.

## Link 4: money is worded
**Owns.**
- `domain/spend_rollup.py::MeteredSpend` and its kinds (house rule 6: computed words only) →
  `shell/SpendBuckets.tsx:21,104,113`, and `HeadToHeadVerdict.tsx:109-110`'s two money numbers, which read the
  same words; `:110`'s replay prints the served `replay_line`. The sentence's joins stay as they are (r24f-2's).
- `domain/money_text.py::LifetimeSpend.billed_tokens` → `shell/sidebar/AccountSpend.tsx:27,29`.
- `application/served_dashboard.py`'s look-ahead `cell_reserve_usd` → `shell/remote/SamplesInFlight.tsx:45`.
- `application/head_to_head_price.py`'s `usd` → `ingest/HeadToHeadArms.tsx:45`.
- `application/evidence/subjects.py` and `evidence/read.py:671-690`: **`spend_to_round` leaves `SubjectCycle`**;
  `SubjectReading` holds its own spend to its round (a float) and the computed word over it →
  `LeaderRoster.tsx:71`.
- `webapp/lib/format.ts::fmtUsd` (deleted).
**Terminal.** `views/render/ansi.py:289,302-303` call `usd_text` on `incurred_usd` and `rate_priced_usd`: the
same word computed at a second site. They are r24f-2's (its one sentence replaces them) and `ansi.py` is not
yours: name them in "Words added".
**Probes.** `git grep -c "fmtUsd" -- webapp` files → nothing. `git grep -c 'fmtUnit("usd"\|fmtUnit("rate"' --
webapp` → nothing. `git grep -c "spend_to_round" -- promptpotter webapp ':!*.generated.*'` → only
`evidence/read.py`'s builder. `p_served` unmoved; the counter's list quoted.
**Stop-if.** A money chain's commit under <BASE> removed or renamed a field named here: apply the decision to
what stands and say what moved. A word would need a line of `metered` or a fold: stop that word, report it.
A leg's invariant reads `spend_to_round` (`git grep -n "spend_to_round" -- tests/journeys scripts`): the map
stays, the word is still added, and the row is reported.
**Shots owed:** the spend buckets, the head-to-head Spent cell, Leader's roster, the in-flight panel, the
account's spend line, the Start form's price; 390×844 first.

## Link 5 (last): a plotted point keeps one truthful display formatter; the copy and its fact go
**Decision.** No scalar passes through the browser's unit formatter after links 1-4. What is left prints
plotted points, where a word cannot ride. It claims nothing of Python's bytes, so it holds no fact; it never
prints a small value as zero.
**Owns.** `webapp/lib/format.ts`; `lib/__tests__/format.test.ts` and `estimate-words.generated.json` (deleted);
`scripts/build_ts_types.py::_estimate_words`, `_WORDS_PATH`, `_WORDED_VALUES`, its row at `:825`, and
`_MINTED` / `_SHORT` (`:622-623`); `domain/paired_reading.py:355`'s docstring cite; the plotted callers:
`candidates/CandidatesPane.tsx:317`, `candidates/Forest.tsx:95,102,144,353,357`,
`lib/derivations/candidate-views.ts:24`, `searchpoint/EvidenceCharts.tsx:58`,
`account/AccountActivityTab.tsx:85`.
**Change.** `moneyPlaces`, `fixed`, `numberIn`, `fmtLift`, `fmtMetric`, `signedIn` and the dead `fmtPct1` are
deleted. One formatter for a plotted point stays, named for what it prints: the served `UNIT_FORMATS` row's
prefix, scale and suffix; its `digits` through `toFixed`; where `digits` is null (money) three significant
digits under one (`toPrecision`), so `$0.0004` never reads `$0.00`; a compact unit keeps the k / M step
(`fmtCompact`'s). Plain JS, no tie rule, no `−0` rule, no comment naming Python. `_MINTED` and `_SHORT` refuse
a match that follows a `.` or a digit.
**Probes.** `git ls-files webapp/lib/__tests__ | grep -c "format\|estimate-words"` 2 → 0.
`git grep -c "moneyPlaces\|function fixed\|numberIn\|fmtMetric\|fmtLift\|fmtPct1" -- webapp` → nothing.
`git grep -c "fmtUnit(" -- webapp/components webapp/lib/derivations` → nothing (the plot formatter has its own
name; its nine lines named). `test_facts` and `test_lines` fall; `served-values.generated.ts` is regenerated
and any hunk it moves is a float's digits no longer read as an id, quoted. `p_served` unmoved.
**Stop-if.** A scalar caller is still standing (census a): it is a link 2-4 site; serve its word first.
**The lander's hunk (report, verbatim).** `scripts/gatehouse/graph.py:64` `_ESTIMATE_WORDS` and its two uses.
**Shots owed:** a Candidates plot hover, the forest's node labels, an evidence chart hover, the account
activity lane (one sub-cent value in view); 390×844 first.

## Lander's checks (on the desk; never the runner's)
1. Every "Shots owed" above, 390×844 first.
2. `scripts/gatehouse/graph.py`'s `_ESTIMATE_WORDS` hunk (link 5), after r30i lands (the file is r30i's);
   `npm run build` after the fast-forward.
3. Regenerate BASELINE and every generated file after the cherry-pick; merge none of the chain's hunks of them.
4. Ledger: strike only "`lib/format.ts`'s unit formatters"; set the header probe to the reported survivors;
   file the "Rows out" lines, the seven survivors and "A cap-ended arm serves no end"'s chain among them.
5. A green prefix short of link 5 leaves the formatter row open, cut to the links not landed.

## Report (`report.md`, pushed to `out/r24f-report`, at most 400 words + appendices)
Opens with the census (a)-(f) and this checklist, each `run` or `NOT RUN: <why>`: link 1's moved words; link 3's
two body sizes; raw homes byte-equal per leg; shots or "Shots owed"; `--against <REL>` per leg with each moved
entry; `--digests` both sides; L, `SERVED_CONTRACT` and `p_served` per link. Then common.md's body. Appendices:
**Words added** (model, field, form, browser reader, the terminal line that reads it, the terminal line still
formatting it by hand and its chain); **Ledger lines for the lander**; **CHANGELOG lines**; **BASELINE rows
moved** (the whole `complexity_ledger.py` diff per link); **Fields of link 6**; **Symptoms** (owed even if
empty: "none met" per link).
