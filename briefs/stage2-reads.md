# Stage 2: the read side (BACKBONE § 9, rows 1 and 2)

Read at commit `2e984fe58` (the tree `wt-land-w7` now holds). Paths are under `promptpotter/` unless they
start with `scripts/`, `webapp/` or `docs/`. **(m)** = measured by me with the command given, run as
`git grep … 2e984fe58 -- <paths>` or `git show 2e984fe58:<path> | wc -l`. **(e)** = estimate. **(row)** = a
debt row's own figure that I did not reproduce. Moves here are **R1–R8**; N0–N14 and W are the backbone's.

---

## 1. Root

The door is already one catalogue: 38 `ReadKind` rows, each a `ReadParams` model, mounted by the REST
router, the CLI's `Verb.read`, `host_surface.py` (MCP), `embedded_run.py::answer_read` and the type
generator (m: `git grep -l "PARAMS_FOR_READ"`, 5 files). **Below the door there is no served subject.**
Each read joins a cycle from the same sources on its own, so a cycle has five builders
(`served_dashboard._serve`, `hierarchy.cycle_entry`, `hierarchy_subtree._Build._cycle`,
`evidence/head_to_head._read`, `views/readout.ReadoutProjection`), and the facts reach the wire per
screen. A surface that needs a fact its screen's shape lacks joins again: the browser in
`webapp/lib/derivations/` and `.facts.`, the CLI in its `*_human` functions, the admin bot in
`_render_install_spend`.

The backbone removes the second fold underneath (N7). This design removes the second join above it, then
serves one shape per subject so no surface joins at all.

---

## 2. Concepts

| # | Concept | One owning module | Replaces today | Reads the backbone through |
|---|---|---|---|---|
| 1 | **Served cycle**: a cycle joined once, at a moment or at its head | `application/served_cycle.py` (`CycleJoin` internal; `ServedCycle` on the wire after W) | The per-cycle join spelled in 3–6 read modules (m, counts per file over `views/`, `evidence/`, `served_dashboard.py`, `hierarchy*.py`, `cycle_reads.py`, `head_to_head_price.py`, `origin_listing.py`): run state 7 sites / 3 files; `admitted(` 3 / 2; run limits 8 / 3; spend lines 17 / 6; cycle index 15 / 6; resolved config 16 / 5; `ceiling_meter(` 4 / 3. Wire shapes folded into it: `HierarchyCycle` + `CycleEntryFacts`, `SubtreeCycle` + `SubtreeCycleEntryFacts`, `ServedDashboard`'s head, `HeadToHeadRow`'s cycle half, `WarmingDashboard` | `CycleState` and `Round` via `store/read_model.py` at a `Moment`; ONE `Resolution` from `pipeline_resolve.resolve(subject)`; money via `domain/money_fold.py`; limits via `jobs/holds.py`; status via `domain/phases.py` |
| 2 | **Served status**: the three axes, their words and their acts, as one field | `domain/phases.py` (axes, backbone concept 22) + one `ServedStatus` field on every served subject | Status served as several fields per shape (`HierarchyState`, `RunStatus`, the dashboard's `state`, `run_phase`, `producer`, `stop`). Which vocabularies go is the backbone's call (`DashboardState`, `StatusMark`, `JobStage`); this concept only gives the three axes one served home. The browser holds almost no status vocabulary of its own: its `.status` / `.stage` / `.state` literal tests are read-cache and upload states (m: `failed` 24, `ready` 16, `loading` 14, `idle` 5 lead the list), and only `JobsDock.tsx` and `CampaignRowLabel.tsx` read the `StatusMark` / `DashboardState` words (m: `git grep -lE "STATUS_MARK_INFO\|DASHBOARD_STATE_PAUSE_WORDS\|DashboardState\|StatusMark"` over `webapp/` minus the generated file) | `CampaignPhase`, derived `RunPhase`, `StopReason`; acts from `domain/command_kinds.py`'s one row per kind (`filable`, refusal as `Said`) |
| 3 | **Read row**: one row holds every per-read fact | `application/read_params.py` | Per-read tables beside `PARAMS_FOR_READ`: `routers/reads.py::_FRAMED` (13 rows, m), 6 `*_version` functions in 3 files + `feed_versions` (m), 7 `*_human` renderers in `presentation/cli/commands/reads.py` (m), 49 hand-written exports in `webapp/lib/api/reads.ts`, most of them one descriptor per read (m: 708 lines; the generated file has no kind → answer map, `ReadAnswers` 0 hits) | — (it is the door) |
| 4 | **Lineage fold**: "closer to", descent, main line, per candidate | `domain/lineage_fold.py`, pure, executed by `store/read_model.py`, whose fold snapshots persist across requests (`read_model.py:667-687`, m) | `hierarchy_subtree.py::earlier_measured` (O(n² log n) per read), `_descent` (O(n²) `SequenceMatcher` behind an lru of 4096), the whole top family built per request (row) | N7's rule: a fold of anything but rounds sits beside its family, in `domain`, run by the store. **Not a record kind**, so no wipe (decided along the root; the row's Action said "a record kind") |
| 5 | **Served group**: what a set of member cycles says, by the group's purpose | `application/served_group.py` (`ServedGroup`) | `evidence/head_to_head.py` (786 lines): `_read` joins a campaign's cycle again; `_read_apart` runs `pair_on_bench` per pair per GET; the head-to-head block of `Evidence` | `Group` (backbone concept 21) via `groups/{id}.json`; each member as a `ServedCycle`; bench readings from the one pass family (W chain b); measurand columns (N8) |
| 6 | **Upgrade ledger**: the group read of a retune group | `application/served_group.py` (the retune block of `ServedGroup`), shapes typed in `domain/upgrade.py` | new | `Upgrade`, `AdoptionRecord`, the group `Hold`, the model catalogue's entry (the backbone's fork F3) |
| 7 | **Text**: one home for every rendered line | `application/views/render/` | `views/evidence.py` (895 lines, a renderer outside `render/`), the CLI's 7 `*_human`, `admin_bot.py::_render_install_spend`, `cli/commands/launch.py`'s 14 `_checkin_line(` / `log_startup_summary(` calls on stderr (row) | Renders served shapes only; imports no store |
| 8 | **Generated contract**: types, read map, fixtures, one gate check | `scripts/build_ts_types.py` | `webapp/lib/test-fixtures.ts` (665 lines, 33 builders, imported by 29 files, m); `main()`'s hand list of three enums; no check that a served field has a reader | The served models; fixture values from `scripts/offline_world.py`'s served run |

Names were checked against `git ls-tree -r --name-only 2e984fe58 promptpotter` (m): no file is named
`served_cycle.py`, `served_group.py`, `lineage_fold.py`, `pair_guard.py`, `answers.py` or `group.py`.
`CycleJoin` avoids `hierarchy.py::CycleReads` and `cycle_reads.py`.

No state without a reporter: the design adds one reported state family (an upgrade target's, § 2b) and
requires one record from N13 (Skip, § 6b). It removes two unreported ones: a follower's stale exhibit
(R6) and a launch whose start-up facts are on stderr only (R8).

### 2b. The retune ledger's read side

**One read, two rows, for every group.** `ReadKind.GROUPS` (`/groups`: the dated events, newest first,
filtered by purpose) and `ReadKind.GROUP` (`/groups/{group_id}`: one group's ledger). A head-to-head is a
`Group` whose purpose compares members with each other; a retune is a `Group` whose purpose compares each
member with its own origin. `evidence/head_to_head.py::_read` already reads, per campaign, origin pass and
selected pass on the bench, spend and launch windows (lines 566–610, m), so the retune ledger is that
read with a different contrast block. Today the head-to-head is a block of `Evidence`; it leaves
`Evidence` for the group row, so a group has one door and `Evidence` keeps what a set of subjects
jointly says (fork F3).

**The three presses at each door.** The commands are N13's rows (`adopt`, `skip`); the read serves them
as acts. A `changes` row's `key` (the locus, `node/leaf`, as `loci()` spells it) is the key `adopt`'s
`selection` takes, so a terminal can spell a subset.

| Door | Reads the ledger | Adopt all | Adopt selected | Skip |
|---|---|---|---|---|
| REST | `GET /groups/{id}`, mounted from the row | `POST /commands/adopt` | the same, with `selection: [key…]` | `POST /commands/skip` |
| CLI | a `Verb(read=GROUP, render=…)` row | the derived `adopt` verb | `adopt … --selection key …` (the payload's `cli_spelling`) | the derived `skip` verb |
| `/potter-run` | drives the CLI verbs; its `SKILL.md` gains their names (the skill file was not read) | same | same | same |
| `embedded_run.py` | `answer_read(GroupParams(...))` (`embedded_run.py:79`, m) | `host_dispatcher().dispatch(...)` (`:74`) | same | same |
| webapp | the generated read map; the ledger panel | the act's button | checkboxes over `changes`, then the act | the act's button |

MCP gets the read and the commands from `HOST_TOOLS`, which is derived from every single-answer
`ReadKind` and every `CommandKind` with `host` set (`host_surface.py:199-202`, m), so N13 must set `host`
on its kinds. The admin bot relays a fixed set (`_RELAYED`, `admin_bot.py:36-46`, m) and does not carry
the ledger; it is an operator-admin channel, not one of the five.

`ServedGroup` for a retune:
- **event:** the model's name and release date (the catalogue entry), the date the retune ran, bench size.
- **budget:** the group hold as asked / spent / left, a `Hold` line read through `domain/money_fold.py`.
- **targets:** one row per member, each:
  - `address` (the campaign's subject), connector label, kind (pipeline or skill, from the connector);
  - `status` (`ServedStatus`) and `state` (table below);
  - `deltas`: one `PairedReading` per measurand column, selected against origin on the bench:
    right answers (`rate`), cost (`usd`), time (`seconds`). The units exist
    (`evidence/metric_catalogue.py:152,167,179`, m); N8 makes them columns of one reading;
  - `changes`: per step, `key`, `node`, `leaf`, `from`, `to`, built from `CandidateDelta` by `loci()`
    (a W rider);
  - `selection`: the keys of the adopted or measured subset;
  - `acts`: `adopt` (all), `adopt` with a selection, `skip`; each served with `filable` and its refusal as
    a `Said` row, and the selected arm's price where the press buys a held-out pass.

Every state a target can be in, and the fact that derives it:

| State | Derived from |
|---|---|
| waiting (origins first) | its job's stage and the group hold's draw-down order |
| measuring origin / searching | `CycleState`: round 0 open / a later round open |
| not reached | the group hold spent before this member's launch was admitted (its refusal, filed as run data) |
| failed or refused | the cycle's `StopReason` |
| no gain found | `RunStanding`: the selection is the origin, or its lift pair is not above |
| upgrade waits | the selection differs from the origin and its bench pair is read |
| selection measuring / measured | the submitted arm's held-out pass record, open / graded |
| adopted, publishing | `AdoptionRecord` filed, no read-back yet |
| adopted | `AdoptionRecord` with the connector's read-back ack |
| exported | `AdoptionRecord` naming the export file (a connector without `publish`) |
| skipped | **a filed fact: required of N13** (§ 6b) |

Predecessors: W (record shapes), N8 (measurand columns), N13 (commands and records), R4 (`ServedCycle`),
and the catalogue file for the event's date and name.

---

## 3. The end-state module tree

Sizes today are (m) (`git show 2e984fe58:<path> | wc -l`); end sizes are (e).

```
application/
  read_params.py                  928 → ≈1,050  (framing, version and renderer on the row; cells and group rows)     [R1, R7]
  served_cycle.py                 new   ≈450    (the one join; ServedCycle)                                          [R2, R4]
  served_dashboard.py            1102 → ≈500    (the live series and the look-ahead controls only)                   [N10 −80, R2, R4]
  hierarchy.py                    650 → ≈380    (the listing; N7 renames it, closing the pair with domain/hierarchy.py) [R1, R2, R4]
  hierarchy_subtree.py            814 → ≈450    (a view of the lineage fold)                                         [R2, R3]
  cycle_reads.py                  421 → ≈320    (round read, export, stream frames; versions leave)                  [R1, R4]
  served_group.py                 new   ≈520    (compare and retune over one Group)                                  [R3, R7]
  evidence/head_to_head.py        786 → 0       (the guard, ≈220, stays as evidence/pair_guard.py)                   [R7]
  evidence/read.py                991 → ≈730    (its cycle facts come from served_cycle; no head-to-head block)      [R2, R7]
  exhibit.py                       51 → ≈40                                                                          [R6]
  pipeline_responses.py           448 → ≈560    (takes the served shapes N9 moves out of pipeline_resolve; node flags) [N9, R5]
  head_to_head_price.py           318 → ≈250    (the group launch's price; N10/N13 own it)
  views/cells.py                  new   ≈600    (scoring/measurement_log.py 634, sent here by N8)                    [N8]
  views/readout.py                683 → ≈460    (a view of CycleState; the header)                                   [N7, R8]
  views/evidence.py               895 → 0       → views/render/evidence.py ≈700                                      [R1, R7]
  views/render/answers.py         new   ≈260    (the CLI's 7 renderers, install spend)                               [R1]
  views/render/group.py           new   ≈250    (a group's ledger as text)                                           [R7]
domain/
  hierarchy.py                    672 → ≈520                                                                         [R4]
  dashboard_rows.py               536 → ≈430                                                                         [W, R4]
  lineage_fold.py                 new   ≈220                                                                         [R3]
  upgrade.py                      (N13) + ≈120 of served shapes                                                      [R7]
presentation/
  api/routers/reads.py            261 → ≈170    (four framings, no per-read table)                                   [R1]
  cli/commands/reads.py           345 → ≈150                                                                         [R1]
  admin_bot.py                    298 → ≈250                                                                         [R1]
scripts/build_ts_types.py         649 → ≈760    (ReadAnswers, fixtures, the reader check; no hand enum list)         [R1, R5]
webapp/lib/
  api/types.generated.ts         6977 → generated
  api/fixtures.generated.ts       new, generated                                                                     [R5]
  api/reads.ts                    708 → ≈350                                                                         [R1]
  derivations/ (23 modules)      1743 → ≈600    (layout and text segmentation stay; engine facts go)                 [R5]
  derivations/__tests__ (14)     1630 → ≈500                                                                         [R5]
  test-fixtures.ts                665 → ≈80                                                                          [R5]
```

---

## 4. Deletions, largest first

Python and TypeScript are separate totals. All (e) unless marked.

| # | What goes | Lines |
|---|---|---|
| D1 | The browser's copies of engine facts: `derivations/` `node-config.ts` 334, `search-point.ts` 199, `lineage-candidates.ts` 185, `candidate-views.ts` 122, `run-phase.ts` 74, `hierarchy.ts` 73, and nine smaller (m per file), with their tests | TS ≈ −1,140 and tests ≈ −1,130 |
| D2 | `evidence/head_to_head.py` as a second cycle join and a per-GET pair read | Py −786, +≈540 back in `served_group.py` and `pair_guard.py` |
| D3 | Hand-written fixtures of served types | TS ≈ −585 |
| D4 | The per-cycle join in `served_dashboard.py` (beyond what N10 takes) | Py ≈ −520, +450 in `served_cycle.py` |
| D5 | Hand-written read descriptors in `reads.ts` | TS ≈ −360 |
| D6 | `hierarchy_subtree.py`'s per-request lineage rebuild | Py ≈ −360, +220 in `lineage_fold.py` |
| D7 | `hierarchy.py`'s cycle entry join and version functions | Py ≈ −270 |
| D8 | Adapters in components over flat shapes (`useCandidatesModel.ts` and the `.facts.` sites: 113 hits / 46 files, m) | TS ≈ −400 |
| D9 | `evidence/read.py::_cycle_facts` and its carriers | Py ≈ −260 |
| D10 | `views/readout.py`'s own round rebuild (with N7) | Py ≈ −220 |
| D11 | CLI renderers and router framings moved to one home | Py ≈ −285, +260 back |
| D12 | Wire shapes merged into `ServedCycle` (`domain/hierarchy.py`, `dashboard_rows.py`) | Py ≈ −250 |

**Python: ≈ −1,400 net before the retune read, ≈ −1,050 with it** (range −700 to −1,500).
**TypeScript: ≈ −3,200 net of a ≈ +400 ledger panel** (range −2,200 to −4,000).
The row "root E" claims about 4,500 TypeScript lines (row). At this commit `derivations/` and the
fixtures total 4,038 lines (m: 1,743 + 1,630 + 665), and layout code stays, so 4,500 is not reachable
from those files alone.

---

## 5. Moves

Check for every move marked "shape kept": `SERVED_CONTRACT` is unchanged. It hashes the OpenAPI document's
`paths` and `components` (`scripts/build_ts_types.py:244-249`, m), so it moves when a wire shape does, and
also when a served field's description does; a move that edits a docstring names that as the cause.

| Move | Root | Whole file set | After | Wipe / re-key / contract | Size | Shares files with |
|---|---|---|---|---|---|---|
| **R1** | One row per read holds every per-read fact; text has one home. | `read_params.py`, `presentation/api/routers/reads.py`, `presentation/cli/commands/reads.py`, `presentation/cli/main.py` (render names), `presentation/admin_bot.py`, `hierarchy.py` / `hierarchy_subtree.py` / `cycle_reads.py` / `jobs/machine_status.py` (version functions only), `jobs/install_spend.py`, `views/evidence.py` → `views/render/evidence.py`, `views/render/answers.py`, `scripts/build_ts_types.py` (`ReadAnswers`), `webapp/lib/api/reads.ts`, `types.generated.ts` | N12 | no / no / shape kept (the generated file gains one map) | M (≈ −350) | N12 (`cli/main.py`, `admin_bot.py`): N12 first. N8 (`read_params.py`): R1 first. N3 does not touch these |
| **R2** | A cycle is joined once. Internal only: every reader takes a `CycleJoin`; the wire is untouched. | `served_cycle.py`, `served_dashboard.py`, `hierarchy.py`, `hierarchy_subtree.py`, `evidence/read.py`, `evidence/head_to_head.py`, `origin_listing.py`, `cycle_reads.py` | R1 | no / no / shape kept | L (≈ −600) | **Lands before N7, N8, N9, N10**, each of which edits these files (`served_dashboard.py`, `hierarchy.py`, `hierarchy_subtree.py`, `cycle_reads.py` in N7; `hierarchy.py`, `evidence/read.py` in N8; N10 takes `fork_remainder` and `spend_counts`). Disjoint from N3 and N4 (their file sets name none of these), so it runs beside the trunk |
| **R3** | A value is its aggregate plus the live round: lineage is a fold; the closed series' version is a field of `CycleState`; "read alike" is read off banked pass records. | `domain/lineage_fold.py`, `store/read_model.py` (registers the fold), `store/lineage_queries.py`, `store/family_ray_queries.py`, `hierarchy_subtree.py`, `served_dashboard.py` (`series_held`), `cycle_reads.py` (`snapshot_frame`, the ray), `evidence/head_to_head.py` (`_read_apart`, second commit) | N7, R2; its second commit after W | no (derived; fold snapshots re-build) / no / shape kept | M (≈ −300) | N7 (`read_model.py`, the two query files): N7 first. W (`hierarchy_subtree.py`): R3's first commit before W |
| **W, read side** | Not a move of mine: what W's chain (d) must edit here. After R2 it is `served_cycle.py`, `domain/dashboard_rows.py`, `views/readout.py`, the generator and two components, not five readers. Riders asked of W in § 6b. | — | — | W's | — | — |
| **R4** | One served shape per subject: `ServedCycle` on the wire at two depths (head; head + rounds), `ServedStatus` on every subject, acts served with their refusals; the round read serves unfiled arms from the fold's own method. | `served_cycle.py`, `served_dashboard.py`, `hierarchy.py`, `hierarchy_subtree.py`, `cycle_reads.py`, `domain/{hierarchy,dashboard_rows,phases}.py`, `read_params.py`, `views/render/*`, `types.generated.ts`, `webapp/lib/api/types.ts`, the webapp's readers of the merged shapes | W, R2 | no (served-only shapes; the banked ones moved on W) / no / **contract moves** | L (≈ −400 Py) | Everything W touched on the read side; nothing lands with W, so R4 is the first landing after it |
| **R5** | The browser derives nothing (root E). (a) Fixtures generated from the offline world's served run, and a gate check that every served field has a reader, baseline falling. (b) Candidates card and charts. (c) Node surface: `/pipeline?at=` serves each flag and count; the prompt-edit command banks its superseding versions. (d) Words and locked acts' reasons as `Said` / `Worded` rows. (e) The freed derivations and tests go. | `scripts/build_ts_types.py`, `scripts/gate.py`, `scripts/offline_world.py` (the tests chain owns it), `webapp/lib/{derivations,test-fixtures.ts,api}`, `webapp/components/{candidates,node-surface,shell,account}`, `served_dashboard.py`, `served_cycle.py`, `pipeline_responses.py`, `domain/arms.py` words, one command payload in `domain/command_kinds.py` | R4; (c) also N9 | no / no / **contract moves** per link | XL, five links (TS ≈ −3,600) | N9 (`pipeline_responses.py`): N9 first. The tests chain (`offline_world.py`) |
| **R6** | A follower reads a `Stores` narrowed to the exhibit's campaign. | `exhibit.py`, `infrastructure/store/stores.py`, `cycle_reads.py` (feed subject), `read_params.py` (`ActiveSession`: one shape, the follow read its own row), `hierarchy.py` (`entries_version`) | N6; the area-13 access chain | no / no / contract moves once | M | N6 (`stores.py`): N6 first |
| **R7** | The group read, and the upgrade ledger on it. | `served_group.py`, `evidence/head_to_head.py` → 0, `evidence/pair_guard.py`, `evidence/read.py` (`Evidence` loses its head-to-head block), `domain/upgrade.py`, `read_params.py` (two rows), `presentation/cli/main.py` (verb rows), `views/render/{evidence,group}.py`, `scripts/offline_run.py` and `tests/test_scoring.py` (the two other importers of `evidence.head_to_head`, m), `webapp` (the ledger panel; the evidence panel's head-to-head block), `types.generated.ts` | W, N8, N13, R3, R4 | no / no / contract moves | L (Py ≈ −250 then +350; TS +400) | N13 (`domain/upgrade.py`, the five entry points): built as N13's read chain, one landing |
| **R8** | A launch's start-up facts are the readout's header. | `views/readout.py`, `presentation/cli/commands/launch.py`, the projection's registration (`initialization/wiring.py`) | N4 (it deletes `run_observers.py`), N10 (`launch.py`) | no / no / shape kept | S | N7 (`readout.py`): N7 first |

**Order.**

```
N12 ── R1 ── R2 ──(N7, N8, N9, N10 land on top)── R3a ── W ── R4 ──┬── R5a … R5e
                                     R8 after N4, N7, N10          ├── R3b
                           R6 after N6, with the access chain      └── R7 (inside N13)
```

---

## 6. Forks for the operator

**F1. A served field with no browser reader: is a text reader enough to keep it?**
The row counts 157 of 926 field names unread by the webapp (row; not reproduced). Many are statistics
the CLI's evidence text prints. *Recommend:* the check counts a reader at any door; a field no door
reads is deleted server-side; the browser is not made to show a number only to satisfy the check.

**F2. How often the browser's contract may move after W.**
The backbone says `types.generated.ts` moves once, at W (§ 6b, claim 1). R4, R5's links, R6 and R7 each
change a served-only shape. *Recommend:* banked shapes move once, at W; served-only shapes move per
read-side landing (about eight), each a webapp rebuild and no wipe. The alternative is one large
served landing after W, which holds root E's five links hostage to each other.

**F3. Does a compare group leave the Evidence read?**
Today a head-to-head is a block of `Evidence`. This design serves every group, compare or retune, from
one `group` read and removes the block. *Recommend:* yes, one door per group; the evidence panel links
to the group. The alternative keeps the head-to-head in `Evidence` and makes the retune ledger a second
shape of the same read.

Settled without a fork: the ledger gets no file of its own on disk. The folder rule allows "or in a CLI
verb", and the `group` verb and the export are that form.

---

## 6b. Backbone claims this subsystem contradicts or must add to

1. **"`types.generated.ts` moves once, at W" (§ 9, surfaces row) cannot hold for this subsystem.**
   Evidence: the row "root E" sizes itself "a link per served fact"; `ServedDashboard`'s docstring says
   "Nothing here reaches disk" (`served_dashboard.py:411-417`), so its shape needs no wipe and has no
   reason to wait for one. The claim does hold for the backbone's own moves if N7, N9 and N10 keep
   `SERVED_CONTRACT`: that is the check to add to each.
2. **W's file set omits `scripts/build_ts_types.py`, `webapp/components/shell/JobsDock.tsx` and
   `webapp/components/shell/sidebar/CampaignRowLabel.tsx`.** The generator's `main()` hand-lists
   `DashboardState` (lines 600–625) and the generated file exports `STATUS_MARK_INFO` and
   `DASHBOARD_STATE_PAUSE_WORDS`; the two components are the only webapp readers of those vocabularies
   (m). Concept 22 deletes both.
3. **W must fix `AdoptionRecord`'s shape with the ledger's states in hand.** It needs: the decision
   (adopt or skip), the selected keys, the measured arm's address, the publish ack with its read-back,
   an export file's name. **Skip must be a filed record**, or a skipped target is a state the system
   enters and cannot report. N13's row says its shapes "landed in W".
4. **Riders asked of W:** `SampleStartedRecord.auto` (the readout row); a typed
   `ProjectionEnvelope.payload` (today `dict[str, Any]`, `domain/projection_envelope.py:45`).
5. **N13 lists "`views/` (the event ledger)".** The ledger is a `ReadKind` row and `served_group.py`;
   `views/` only renders its text. N13's kinds must set `host` for MCP.
6. **N8 sends the cells read to `views/cells.py` while `domain/cells.py` still exists** (N14 lands after
   N8). Two `cells.py` for that window; N14's rename should precede N8 on that one file.
7. **If R2 lands first, the file sets of N7, N9 and N10 gain `served_cycle.py`** and lose their separate
   edits to the cycle join in `hierarchy.py`, `hierarchy_subtree.py` and `evidence/read.py`.
8. **The row "The host door's import closure loads the LLM client" (area 12) is N10's**: its root is
   `jobs/mint.py` importing `bench/task_context.py`, and N10 deletes `jobs/mint.py`. § 8 does not list
   it because it sits in `## 12`.

---

## 7. Rows

26 open rows at `2e984fe58` (m: 10 leads in `## 11`, 16 in `## 12`). Three more rows (a focus ring
restated in domain CSS, a provider key removed on one tap, a started check-in re-reading its draft)
appeared in a mid-regroup copy of the doc and are absent at this commit (m: 0 hits); not mapped.

| § | Row | Closed by |
|---|---|---|
| 11 | Head-to-head re-reads every pair's bench per GET | R3 (second commit), file gone in R7 |
| 11 | The live reads re-serve history per poll | R3, on N7 |
| 11 | The lineage subtree sorts every candidate per candidate | R3 |
| 11 | The account feed never re-asks an exhibit's reads | R6 |
| 11 | `ActiveSessionResponse` carries two shapes | R6 |
| 11 | A follower reads with the host's whole `Stores` | R6 |
| 11 | `cycle_reads.py` copies the live round's candidates | R4 |
| 11 | A wiped campaign answers two failure kinds | residual: held, unreproduced |
| 11 | Readout words every look-ahead press as expiring | W rider (`SampleStartedRecord.auto`); the wording in R8 |
| 11 | The node surface re-words what `domain/` serves | R5 (d) |
| 12 | The host door's import closure loads the LLM client | N10 (§ 6b, 8) |
| 12 | A locked act's reason is written in the browser | R4 (acts with refusals), R5 (d) |
| 12 | A terminal launch's start-up summary is on stderr only | R8 |
| 12 | The admin bot keeps its own spend sums | R1 |
| 12 | Adapters over a flat served shape | R4, R5 (b) |
| 12 | The browser recomputes engine facts | R5 (e) |
| 12 | A hand-kept mirror of the served shapes | R5 (a) |
| 12 | Served fields the browser never reads | R5 (a), per fork F1 |
| 12 | The MCP door's connector is unproven on the box | residual: the operator's step |
| 12 | Unverified, for the next change to each file | residual: the anti-rot pass |
| 12 | The served contract is generated and the browser derives nothing (root E) | R5 |
| 12 | The Candidates card derives what its reads should serve | R5 (b) |
| 12 | The Candidates charts re-decide what their reads serve | R5 (b) |
| 12 | The node surface decides a run's chips and a snippet's version | R5 (c) |
| 12 | Candidates and node-surface keep words and fallbacks | R5 (d) |
| 12 | The node surface diffs config in the browser | R5 (c), on N9 |

23 close with a move (two of them with a backbone move), 3 stay residual.

---

## 8. Weakest point, and what to measure

1. **R2 assumes the five cycle joins are one join.** They differ in ways I did not diff: a replay (`at`)
   serves live run state beside folded history; the hierarchy reads the head's status under any moment
   (`hierarchy.py:323`); the head-to-head reads the campaign's live cycle. `CycleJoin` may need a
   moment and a head side by side. *Measure:* have the offline world dump every `ReadKind`'s answer
   for its cycles, at head and at two offsets, before and after R2; the bytes must match and
   `SERVED_CONTRACT` must not move. This is the instrument § 9's tests row asks for, extended from
   derived files to served answers.
2. **R2 lands before N7 on files N7 owns.** If R2 slips, N7 edits five readers and R2 rebases on an XL
   move. *Measure:* R2's diff against N7's file list at brief time; if N7 is already in flight, R2
   follows it and W's read-side edit grows back to five files.
3. **The TypeScript total is an estimate over files I sized but did not read.** Which `derivations/`
   modules are engine facts and which are layout was judged from names and the rows. *Measure:* the
   non-test line count of `webapp/lib/derivations` after each R5 link, against the −1,140 here.
4. **The upgrade ledger's deltas need cost and time per bench cell for origin and selection.** The units
   exist in the metric catalogue; whether every connector reports them per cell was not checked.
   *Measure:* on the offline world's bench pass, the share of cells carrying `usd` and `seconds`.
5. **The lineage fold replaces a record kind the row asked for.** The store keeps fold snapshots, so the
   fold is not re-run per request; but if "closer to" needs prompt text the fold's records do not carry
   in full, it is not a pure fold of the ledger, and the record kind becomes a W rider that must be
   asked for before W is briefed. *Measure:* run `_descent`'s inputs through the records of one offline
   cycle and diff the subtree's answer.
