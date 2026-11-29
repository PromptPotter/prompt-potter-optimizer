# End-state map: every debt row to a move, and the sequence that empties the ledger

Code read at `3c3fde9bb` only (`git show` / `git grep <pat> 3c3fde9bb`). [Letters] name a command in the footer.
**Span** = a symbol's size, an upper bound, not a deletion. **Read** = lines I saw go. Aligned with `wave-plan.md`:
its chain numbers are quoted as (wp N); `git diff --shortstat a94f68ad0 3c3fde9bb -- promptpotter webapp scripts tests` is empty [A], so its spans hold.

## 0. Headline
- 136 rows [B]. **38** trace to a § 4 move's unlanded remainder, **48** to 7 NEW moves, **30** are BUGs, **20** WAIT.
- WAIT is a fourth class the brief did not offer: a row whose closer is a box read, a paid run, an operator
  answer or another repo. No shape move dissolves it. **The ledger reaches 20, not 0, by code alone.**
- Every § 4 move but N13 has landed as commits, yet 38 rows still trace to them: the moves relocated (wave-plan § 3).
- The round-0 move (**R0**) closes 0 of the 136; it files 1 and closes it. Its worth is one walk, not lines.
- Confidence: `sure` = I ran the row's re-test at the rev and it still stands; `likely` = root read in the row, not re-run; `open` = recon first.

## 1. Every row mapped
Format: `# | title | move | conf | the shape that dissolves it (or, if open, the cheapest recon)`.

**01 Records (4)**
- 1 | A close stores the run standing because narration folds one ledger | N7b | sure | narration reads the chain's fold; the close stamps two facts
- 2 | The data-root spec names dataclass fields, not wire keys | BUG | likely | root: the generator reads `WireRecord.of`
- 3 | The layering is fictional at runtime | N6r | likely | each store part types a protocol in its own module; `type_cycles` 18 → 0 [C]
- 4 | Names collide across layers | N14r | likely | one name per thing: rename one `hierarchy.py`, one `power.py`, `_CycleFacts`

**02 Store (12)**
- 5 | The feed's version spans a whole store | E4 | likely | a view keys on its campaign's stamp
- 6 | On Windows a replace is refused while a reader holds the file | WAIT | open | decided hold; recon: the hammer on the desk after any `io.py` change
- 7 | A landing waits on every live producer on another commit | BUG | likely | root: the wait keys on a record-schema digest, not `CODE_REVISION` (7 hits/3 files); the `update.sh` hunk asks
- 8 | `write_json` writes with `indent=2` | WAIT | open | decided "price both first"; recon: cProfile one world run, rank `json.encoder`
- 9 | `list_campaigns` drops an unreadable manifest into a log | BUG | likely | root: an unreadable manifest is a typed listing row (`list_campaigns` 22)
- 10 | A line's walks are a flat list every reader re-scans | N7a | open | its re-test passes at the rev (0 hits) but the filter moved: read `domain/pass_kinds.py:128` and `bench/held_out.py:198`
- 11 | A sandbox whose owner file does not parse is kept | BUG | likely | root: an unreadable owner is a typed storage-report row (`read_sandbox_owner` 10)
- 12 | A round's audit closes only at the next settle with content | N7a | likely | the audit is a view of `CycleState`; its end is the close
- 13 | A restated close seats no arms in the narration folds | N7b | likely | one narration, the fold's
- 14 | The dashboard is rewritten ≈63 times a cycle | N7a | open | count `dashboard.json` creates per cycle in one offline home (bb-fold moved writes to boundaries)
- 15 | An append into a deleted account re-makes its tree | BUG | likely | root: the workspace is an anchor of `io.py::_created`; `erases_filing` (3 hits) goes
- 16 | `run_scope.py` types six handles that import it back | N6r | sure | `RunScope` holds what no session holds (6 `TYPE_CHECKING` imports read)

**03 Runner, round, bench (13)**
- 17 | A resume's wait is unattributed | WAIT | open | time `probe_backend`, `served_pipeline`, capabilities, term push on the box
- 18 | A max-press resume replays on timing | E7 | open | three press-max runs of `capo/resumed` on the desk
- 19 | `BenchStatus.state` spans `read` | N8r | sure | the unread status is its own type
- 20 | A block race files an `ArmRecord` per arm per turn | N8r | likely | an arm's state is filed at the decision that moves it (RUN reshape)
- 21 | A resume's divergence check and its cut are one off-loop function | N10r | sure | check on the loop, cut off it; the row's grep is stale, the site is `open_cycle.py:396`
- 22 | A dataset-level measurement log grades under the unlocked criterion | WAIT | open | operator: which scorer a cycleless read serves
- 23 | A launch's readout grades under the unlocked criterion | N7b | sure | the readout reads the session's seated scorer
- 24 | A launch's config is carried twice | N9r | likely | the session's resolution is the launch's config
- 25 | A cold dashboard read races its facts' first write | N7a | open | reproduce: dashboard GET during a launch's first write on the cold world
- 26 | A line's spent rounds are spelled at three sites | BUG | sure | root: one function of the line's spans (`span.own` 3 files)
- 27 | A facts Line still builds the rounds snapshot | N7a | likely | a facts read goes through `LedgerIndex.live`
- 28 | Two narrations beside the fold | N7b | sure | one `Narration()` (3 now)
- 29 | The standing budget is folded twice | N7a | sure | one fold takes `StandingBudgetRecord`

**04 Scoring (11)**
- 30 | A walk ended outside `land` names nothing it bought | N8r | likely | the cell is named at its filing in `_acquire`
- 31 | A freed slot idles up to `HELD_POLL_S` | E5 | likely | the backend client wakes its phases
- 32 | The first verify after a pause started 38 s late | WAIT | open | time the three steps on a live cold verify
- 33 | The warm gate counts no se_δ | WAIT | open | operator/measure: δ by MML or the gate reads se_δ; either re-keys
- 34 | A connector's two-valued term reaches no scorer | N9r | likely | the scorer compiles with the campaign's connector
- 35 | A constant paired side reads the `1/(4n)` floor | WAIT | open | operator names floor or exact bound (`floored_se` 5)
- 36 | "Which benchmark a row measures" is spelled twice | N8r | sure | `BenchScope` (14) takes a benchmark name
- 37 | A hard-sample page resolves its own config | N8r | likely | a view is handed what its caller resolved
- 38 | An L4 panel averages θ over its cells' own rulers | BUG | likely | root: `InnerCellFacts` carries its calibration model; a mixed merge refuses
- 39 | An unread pair is built by hand beside `read_pair` | N8r | sure | an unread pair is `read_pair`'s answer (3 stamps)
- 40 | Held re-tests need world legs | E6 | likely | three world legs

**05 Spend (5)**
- 41 | The default host pin is a trial with no verdict | WAIT | open | paid twins' `spend by node:` block
- 42 | dbllmbench's cells send on the box's key | BUG | likely | root (shared with 68): the wallet's payer rule covers every provider a connector sends on
- 43 | A free account's refusal reads as a raw sentence | E1 | likely | a refusal is a served `Said` row with link doors
- 44 | A provider hold is filed twice under a nested run | N10r | likely | filed once, on the sender (3 `ProviderHoldRecord(` sites)
- 45 | An outer run's overshoot may read its own ledger alone | N10r | open | grep which Line the overshoot check reads (`LEDGER_SPEND` 16/7), then the L4 leg

**06 Jobs, launch, commands (15)**
- 46 | A group's budget is no hold | N10r | sure | deleted by decision ("ok c"): no group pot. See § 3 conflict
- 47 | A hold is re-spelled at each restatement | N10r | sure | `Hold.restated(bound)`; one `Hold.unspent(` (5 now)
- 48 | Admission takes its gate twice | N10r | likely | the stand is a step of the one admission
- 49 | Preflight is handed a selection beside the config | N9r | likely | each derives the selection from its config
- 50 | A check-in's cycle plan selects beside its landing's refusal | N9r | open | read `wiring.py::init_services`: can a `Session` bind a draft-held `ResolvedDataset`?
- 51 | A fork cannot narrow a dead param axis | BUG | likely | root: `ForkProposal` lacks the decided member (one `ConfigOverrides` edit)
- 52 | A command's settle and a retry's wait re-read on a clock | E5 | likely | the command log's end write wakes its waiters
- 53 | A promoted launch's stderr is discarded | BUG | sure | root: `JobRegistry.promote` spawns with `log=None` (1)
- 54 | A queued launch's ending files where an unasked one does | E1 | likely | a launch's ending is its command's
- 55 | Child-process facts idle the parent ~8 s | BUG | open | `-X importtime` on `domain/command_kinds.py` (1,523 lines)
- 56 | A fork's preview does not serve the refusal its launch meets | E1 | likely | the preview asks `launch_preflight`
- 57 | A launch released refused reads as Detached | E1 | likely | `ProducerReading` reads the release's refusal
- 58 | The run dock says a launch's refusal as a send that happened | E1 | likely | a preflight refusal carries its act's sentence
- 59 | A check-in offers Propose on a draft it would refuse | E1 | likely | a paid act reads its refusal off the draft read; a typed cause
- 60 | `NextAct.kind` is a hand Literal of seven kind strings | N12r | likely | an act names its kind by the command row

**07 Config (7)**
- 61 | Params are not one fold | N9r | sure | starting prompts and the output contract are `ParamLayer`s (4 call sites)
- 62 | A resolved dataset is resolved again past the seam | N9r | sure | `ResolvedDataset` carries its read definition (5 re-reads)
- 63 | The L2 steer is a layer of no fold | N9r | open | three questions in the row; read `potter/records.py::L2Memory` (40) and decide the steer's roster
- 64 | A stamp per knob path is three hand-kept maps | N9r | likely | one typed laid part, one stamp map
- 65 | An origin finding with an unknown row is dropped unserved | BUG | likely | root: `raised_commands` (33) serves a dropped finding in `degraded_cause`
- 66 | The node document is typed two ways | N9r | likely | one typed node document, knobs a view (`dict[str, Any]` 474/134)
- 67 | The MCP door's host guard reads the CORS origins | WAIT | open | operator: `.com` or `.dev` for the box's public host (`ALLOWED_ORIGINS` 4 hits)

**08 Connectors (9)**
- 68 | A remote backend's cells ask the bound account | BUG | likely | root: same as 42
- 69 | `Endpoint.setting` restates its env block's key | BUG | sure | root: the refusal derives the name (2 `Endpoint("`)
- 70 | The docker host's producer claim is a process global | BUG | likely | root: the claim is keyed by jobs dir
- 71 | TermNorm serves no rewrite field | WAIT | open | TermNorm repo serves `rewrite_field`
- 72 | PromptPotter does not read TermNorm's served wire contract | WAIT | open | TermNorm master serves `GET /version`; the probe is built on `hold/w11-termnorm-version`
- 73 | TermNorm words a warning's step into its message | WAIT | open | TermNorm `xconn` → master
- 74 | `SendBudget` stops at the relay's door | WAIT | open | TermNorm `xconn` merge; count resends
- 75 | The box keeps 21 dead producers' locks | WAIT | open | `machine-status` orphans step on the box
- 76 | The live Signup Intake stores `account_count` as text | WAIT | open | micro-services' guarded PUT

**09 Optimizers (4)**
- 77 | potter's L1 reads its parent's params twice | BUG | likely | root: `Parent.point` stands in for the parent individual (lands in R0's lane)
- 78 | CAPO's settled race path runs in no offline leg | E6 | likely | a leg reaches `settled`
- 79 | "slot" survives in the text an LLM reads | WAIT | open | a paid comparison lands with the prompt edit
- 80 | `l1_critique` on minimax runs to `max_tokens` | WAIT | open | paid re-ask of the banked inputs

**10 L4 (4)**
- 81 | The paid L4 browser walk's stop was sized for one inner round | WAIT | open | one measured depth-2 run
- 82 | The outer's edit menu offers fields of inner nodes that never fire | BUG | likely | root: decided, a node ran where its ledger holds a call
- 83 | No L4 fixture buys an outer cell ahead | E6 | likely | an L4 leg pressed past one outer cell
- 84 | The estimator has no golden corpus | E6 | likely | decided: the L4 leg's outputs, committed

**11 Served reads (11)**
- 85 | A population column reads the overlay as the arm | BUG | sure | root: the column is `loci_text` of the individual (after N7b: `ansi.py`)
- 86 | Head-to-head re-reads every pair's bench per GET | E3 | sure | "read alike" is a banked record (`pair_on_bench` 2 hits)
- 87 | The live reads re-serve history per poll | E3 | likely | a value is its aggregate plus the live round
- 88 | The lineage subtree sorts every candidate per candidate | E3 | sure | descent folded once per candidate (`earlier_measured` stands)
- 89 | The account feed never re-asks an exhibit's reads | E4 | likely | the feed's subject includes the exhibit's
- 90 | `ActiveSessionResponse` carries `hop` and `said` together | E4 | likely | the follow read is its own row
- 91 | A follower reads with the host's whole `Stores` | E4 | likely | a `Stores` narrowed to one campaign
- 92 | `cycle_reads.py` copies the live round's candidates | N7a | likely | the round read serves unfiled arms from the fold
- 93 | A wiped campaign answers two failure kinds | WAIT | open | unreproduced; capture the stale tab's `at`
- 94 | Readout words every look-ahead press as expiring | BUG | sure | root: `SampleStartedRecord` lacks `auto`
- 95 | The node surface re-words what `domain/` serves | E2 | sure | the browser renders served words (7 hits)

**12 Surfaces (16)**
- 96 | The host door's import closure loads the LLM client | BUG | sure | root: the framing `mint.py` reads lives in `bench/task_context.py` (4 fns, 40 span)
- 97 | A locked act's reason is written in the browser | E1 | sure | `filable` serves its refusal as a `Said` row (2 hits)
- 98 | A terminal launch's start-up summary is said on stderr only | BUG | sure | root: the readout header does not render them (14 calls)
- 99 | Adapters over a flat served shape | E2 | sure | served rows carry what adapters join (`.facts.` 113/46)
- 100 | The browser recomputes engine facts | E2 | sure | `lib/derivations` falls by the served facts
- 101 | A hand-kept mirror of the served shapes | E2 | sure | fixtures generated from the offline world
- 102 | Served fields the browser never reads | E2 | likely | a gate check holds each field to a reader
- 103 | The MCP door's claude.ai connector is unproven on the box | WAIT | open | the operator's connector step
- 104 | Unverified, for the next change to each file | BUG | open | read `CriticalAlertBanner`, `cycle_files.list_cycle_files`, `useRegistry.ts` once
- 105 | The served contract is generated and the browser derives nothing (root E) | E2 | sure | it is E2
- 106 | The Candidates card derives what its reads should serve | E2 | sure | the reads serve fork round, replay count, standing (16 hits)
- 107 | The Candidates charts re-decide what their reads serve | E2 | likely | each reads its served field
- 108 | The node surface decides a run's chips and a snippet's version | E2 | likely | the audit read serves them; the server banks versions
- 109 | Candidates and node-surface keep words and fallbacks | E2 | sure | words are `Worded` rows (34 hits)
- 110 | The node surface diffs config in the browser | E2 | sure | `/pipeline?at=` serves flags and counts (3 hits)
- 111 | A read verb is still written beside its row | N12r | likely | the read grammar is a domain table (`_read_verb` rows)

**14 Gate, tests (25)**
- 112 | The rebased leg is unjudged and shows no unlock | E7 | likely | the judge judges every leg
- 113 | The judge reads two derived-file noises as moves | E7 | likely | canonical fork ids; addresses by name
- 114 | An L4 transcript fact opens its own outer | E7 | likely | the shared L4 fixture hands its sandbox
- 115 | The paper harness tracks no named tree | BUG | likely | root: the harness names no release
- 116 | Two wounded legs move under load | E7 | open | does `read_model.py::shielded` catch `_holding`'s `TimeoutError`? read both
- 117 | Smells the test-shape split left | E6 | likely | a round costs its cells (one `fsync` per send is the suspect)
- 118 | `held_cycle.delete_refused` asserts inside itself | BUG | likely | root: the fixture owns an assertion
- 119 | The capo offline bench turns on one seed | BUG | likely | root: one seed read
- 120 | `tests/test_spend.py` holds the walk's tests | E6 | sure | an offline leg or a pure rule (7 `execute_round(` in tests)
- 121 | An operator's act is atomic in the offline world | E6 | likely | the world steps a command by event
- 122 | No door yields a dataset with a moved panel | E6 | likely | `World.campaign(connector=)`
- 123 | A knob layer's tiers have no world example | E6 | likely | `campaign(knobs=)` per tier
- 124 | 19 parked facts wait for a world door | E6 | likely | a leg per door, or a named mutation deletes the fact
- 125 | The suite runs ~3.6 s over `7dce00a96` | E6 | open | re-time `test_archive.py` (2,622 lines, 74 tests) after E6
- 126 | Vitest's start meets load from outside the gate lock | BUG | open | built; run the five-builder re-test on the Windows desk
- 127 | A vitest test's 5 s budget pays a fresh module graph | BUG | open | built; read the file's slowest test in one full gate
- 128 | A playwright spec went red once and green on rerun | BUG | likely | root: the gate keeps no failing spec's name across a rerun
- 129 | The touch walk drives a phone with a mouse | BUG | likely | root: the touch project calls `click()`, not `tap()`
- 130 | A child's ran-lines differ between two runs | N8r | open | two offline runs, diff ran-lines for the 3 named children
- 131 | `test_identity.py` holds identity-key facts, not guards | E6 | likely | tables only the measured guards (145 tests)
- 132 | capo's skip twin moved once on the Windows desk | E7 | open | five desk runs of the leg
- 133 | No door holds a world cycle mid-walk | E6 | sure | the world holds a cycle mid-walk (9 `state=Running()`)
- 134 | A torn-bill fact takes 3.08 s | BUG | open | re-time on the Windows desk (0.02 s on Linux)
- 135 | Nothing checks that an offline run reproduces the keys it wrote | E7 | likely | the check proves the key file a fixpoint
- 136 | A rule the suite reaches only through a round | E6 | sure | each rule a pure function with a table

**Counts** [D]. Class: MOVE 38 · NEW 48 · BUG 30 · WAIT 20 = 136. Confidence: sure 34 · likely 66 · open 36.
Per move: N6r 2 · N7a 7 · N7b 4 · N8r 7 · N9r 9 · N10r 6 · N12r 2 · N14r 1 · R0 0 (+1 to file) · N13 0 ·
E1 7 · E2 11 · E3 3 · E4 4 · E5 2 · E6 14 · E7 7.

## 2. NEW moves
| Id | End-state shape | Rows | Files | Measured size |
|---|---|---|---|---|
| **R0** (W(a)'s unlanded part) | A round's values (draw size, whether arms race, parent or none) are fields of the member face, so round 0 is a round. | 0 of 136; files and closes "Round 0 walks beside the round walk" | `optimizers/**` (41 files), `bench/{cycle,node_context,line}.py`, `runner/{loop,round,measure,entry}.py`, `origin.py`, `optimizer_contract.py` | **−212 span** [E]: four walk fns 102 (48+28+18+8), holders 104 (`_origin_round` 26, `seat_origin` 14, `reopen_origin` 9, `walk_origin` 11, `bench_origin` 44), `run_init` 6. Adds: unbuilt; both reports estimate net ≈ 0. Three values become face fields; the touch set is 11 member methods [F] (4 `draw`, 3 `race`, 2 `parent_cells`, 2 `select`) plus the loop's 13 round-0 steps. `bench_origin` has 4 readers outside `runner/` [F], so it may stay. Rows tested and left out: 63 (the steer is a config layer, not a round value), 77 (the parent individual: only if R0 types the face's parent as the individual), 26 (same files, no face change). |
| **E1** | An act's refusal and a launch's ending are one served value, read at every door before the press. | 43, 54, 56, 57, 58, 59, 97 | `domain/phases.py`, `command_reading.py`, `jobs/{registry,launcher/admission}.py`, `commands/{opening,origin_resolving}.py`, `initialization/mint.py` (`declares`), `free_tier.py`, `shared/errors.py`, `webapp` run dock, `useFiles.ts` | Holders **133 span** [E] (`ProducerReading` 43, `job_status` 24, `NextAct` 32, `NoApiKeyError` 15, `outside_free_tier_refusal` 12, `launch_preflight` 7): reshaped, not deleted. Read deletions: `jobs/refused/` (1 site), 2 browser sentences. Net ≈ 0; its worth is a state the system reports. |
| **E2** (the ledger's root E) | The browser renders served values and derives none. | 95, 99–102, 105–110 | `webapp/lib/derivations/**`, `webapp/lib/test-fixtures.ts`, `webapp/components/{candidates,node-surface}/**`, `scripts/build_ts_types.py`, the served models behind each fact | **−767 span named by the rows, + fixtures 664** [G]. The directory is 1,743 lines (23 files) + 1,630 of tests (14); the ledger's figure (44 files, 3,827) is stale. By exports, not bodies: the rows name `node-config` 334, `search-point` 199, `prompt-segments` 92, `run-phase` 74, `candidate-search-point` 39, `spend` 29 = 767; presentation that stays (`pipeline-layout` 213, `time-ray` 53, and five small files) = 358; 618 unclassified. The tests' share was not split. Adds: a served field per fact and a fixture generator. `tests/factories.py` (1,383) is the Python twin, not counted. |
| **E3** | A lineage fact (descent, "read alike", a series) is banked once and served, never recomputed per GET. | 86, 87, 88 | `evidence/head_to_head.py`, `hierarchy_subtree.py`, `served_dashboard.py`, `domain/records/`, `domain/cycle_state.py` | **−74 span** [E] (`_descent` 58, `earlier_measured` 9, `_read_apart` 7); adds a record kind and its fold. Net positive: a speed move. |
| **E4** | A read is keyed by its subject: one campaign's stamp, a `Stores` narrowed to it. | 5, 89, 90, 91 | `exhibit.py`, `cycle_reads.py`, `hierarchy.py`, `infrastructure/store/{stores,io}.py`, `presentation/api/routers/reads.py`, `webapp/lib/api/reads.ts` | **−77 span** [E] (`exhibit_stores` 23, `read_stores` 7, `entries_version` 16, `_store_stats` 14, `feed_versions` 17). Adds the narrowed `Stores`. |
| **E5** | No wait reads a clock: a waiter is woken by the write it waits on. | 31, 52 | `infrastructure/backend.py`, `llm/send_pacing.py`, `scoring/turns.py`, `host_surface.py`, `commands/dispatcher.py`, `store/command_log.py` | 3 constants, **12 hits / 5 files** [H]. Two links with different mechanisms (in-process, cross-process). Adds a wake each. |
| **E6** | Every state the engine can enter has a world door, and every rule a pure function with a table. | 40, 78, 83, 84, 117, 120–125, 131, 133, 136 | `tests/**` (28,095 lines, 12 files), `scripts/offline_world.py`, `scripts/offline_run.py` (legs); pure rules in `runner/round.py`, `scoring/closed_rounds.py`, `inner/spawn.py` | Hand seats to delete: 9 `state=Running()`, 7 `execute_round(` [H]. The ledger's "≈ −550" for the guard tables is its figure, not re-counted. Adds legs. |
| **E7** | Two runs of one tree are byte-identical and the judge judges every leg. | 18, 112–114, 116, 132, 135 | `scripts/offline_run.py` (3,262), `scripts/offline_world.py` (1,202), `tests/world.py` | Adds only. 18, 116 and 132 have no known root: recon first. |

No larger deletion was found for E1, E3, E4, E5: each is a missing fact, not a second layer. The only whole-layer deletions left are E2 (`lib/derivations`) and R0 (round 0's walk).

## 3. What is left of the § 4 moves
| Move | Shape in the tree? | Rows still tracing | Remainder |
|---|---|---|---|
| N0 | full (`type_cycles` 18, `ladder_edges` 14 held [C]) | — | — |
| N1, N5, N2+N3 | full | — | — |
| N4 | partly: `PreparedRun` 10, `OpenedCycle` 16, `_CycleOutcome` 10 alive | — (its carriers go in N9r link 1) | N9r link 1 |
| N6 | partly: the hub's parts still import it back | 3, 16 | **N6r**: wv-scope, then a protocol per store part |
| N7 | partly: moved, not collapsed (`RoundAudits` 74, 3 × `Narration()`, two budget folds) | 1, 10, 12, 13, 14, 23, 25, 27, 28, 29, 92 | **N7a** (wp 2a), **N7b** (wp 2b) |
| N8 | partly: `_OriginPanelPairs` 97, `ReferencePairs` 45 alive | 19, 20, 30, 36, 37, 39, 130 | **N8r** (wp 1, plus the six rows it does not name) |
| N9 | partly: `Resolution` 26, `schema_as_run` 24, `DraftPipeline` 19, `LaidConfig` 6, `FoldedParams` 4 alive | 24, 34, 49, 50, 61–64, 66 | **N9r**: wv-config, then the node document |
| N10 | partly: `admit_and_share` 71, five `Hold.unspent(` | 21, 44–48 | **N10r**: wv-holds, then 21, 44, 45 |
| N11 | partly: a directory move; the scope cut is N6r | — (16 is counted under N6) | N6r |
| N12 | partly | 60, 111 | **N12r** |
| N14 | partly | 4 | **N14r**, after wv-subtree |
| W | partly: (a) round 0 kept; riders left: the L2 steer (63) | 63, plus R0's row | **R0**; 63 in N9r |
| N13 | barely: `domain/campaign.py::Group` landed with W; `Upgrade`, `retune`, `AdoptionRecord` absent [F] | — | whole |

**Conflict to settle.** wv-holds deletes row 46 on the operator's "no group pot" for a head-to-head. § 4's N13 and
roadmap item 9 still say retune runs "under one group hold". Deleting 46 whole drops the three build notes N13(a) needs
(re-draw at each origin bench, the budget on the `Group` record, `_HoldsFold` keyed by `hold_id`). Move them into `n13-group.md` first.

## 4. The remaining sequence
Dependencies only. ∥ marks steps on disjoint files.
1. **wv-judge** (E7 link 1). First: every later step is judged by it. ∥ everything.
2. ∥ **wv-config** (N9r link 1) · **wv-audit** (N7a) · **wv-holds** (N10r link 1) · **wv-subtree** · **wv-scope** (N6r link 1).
3. **N8r** after wv-config (`runner/entry.py`, `measure.py`). ∥ **N7b** after wv-audit (`cycle_state.py`, `read_model.py`).
4. **R0** after N8r (`measure.py`, `bench/line.py`). BUGs 26 and 77 chain with it (same files, their own roots).
5. **N9r rest** (61, 62, 34, 66, then 63 after R0: both edit the member face). ∥ **N10r rest** (44, 45; 21 after wv-config: `open_cycle.py`).
6. **N6r rest** (store-hub protocols; closes 3 when `type_cycles` is 0). ∥ **N14r** (4) after wv-subtree. ∥ **N12r** after wv-subtree (`command_kinds.py`).
7. **E1** after N10r and N12r (`admission.py`, `shared/errors.py`). ∥ **E4** after N6r and wv-audit (`stores.py`, `cycle_reads.py`). ∥ **E3** after wv-audit, wv-subtree, N7b (`served_dashboard.py`, `hierarchy_subtree.py`).
8. **E5** after N8r (`turns.py`). ∥ **E7 rest** (135; 18, 116, 132 after their recon).
9. **E2** after E1, E3, E4: its served fields are theirs. Its browser-only links (words, generated fixtures) can start at step 2.
10. **E6** after R0 and E7: the pure rules live in `runner/round.py`; the doors need a judge that reads them.
11. **N13** after N10r, N12r, E1 (an adopt refusal is an E1 value), with the group-hold conflict settled.
12. **BUGs** not placed above ride the step that owns their file, or run ∥ as one-file fixes: 2, 7, 9, 11, 15, 38, 42+68, 51, 53, 55, 65, 69, 70, 82, 85 (after N7b), 94, 96 (after wv-config: `mint.py`), 98 (after N7b: `readout.py`), 104, 115, 118, 119, 126–129, 134.
13. **WAIT (20)** each closes on its named external: box read (17, 75, 103), paid run (32, 41, 79, 80, 81), operator answer (8, 22, 33, 35, 67), TermNorm or n8n (71–74, 76), unreproduced or held (6, 93).

After step 12 the ledger holds the 20 WAIT rows. It reaches 0 only when step 13's externals are answered.

## 5. What `endstate_topdown.md` should add
It describes ranks G–A7 and stops; BACKBONE § 9 lists the rest as "stays outside" with one constraint each.
- **Served reads.** State the rule E3 and E4 reach: a served value is banked once, keyed by its subject, and a read folds nothing. Name the three holders (`served_dashboard.py` 1,030, `hierarchy_subtree.py` 798, `head_to_head.py` 777).
- **Surfaces and parity.** A refusal and an ending are served values at all five entry points (E1). The CLI says nothing that is not on disk (98). The read grammar is a table beside the command table (N12r).
- **The webapp.** One sentence is missing whole: the browser derives nothing (E2); `lib/derivations` holds presentation only and no hand fixture exists; every served field has a reader or a stated reason.
- **Gate and tests.** A fact goes through a world door; a rule is a pure function; two runs of a tree are byte-identical (E6, E7). The judge is part of the end state, not a tool beside it. Budgets (2 s per fact, the suite wall) are stated there.
- **Connectors.** The wallet is the only payer rule (42, 68). What another repo owns (TermNorm, n8n) is listed there, not here: 5 of the 20 WAIT rows are that.
- **Config and identity.** The node document is one type (N9r). The install's facts are stated once: public host (67), the record-schema digest a landing waits on (7), the wire-key spec (2). Area 13 has no row and no end-state text; say whether that is "done" or "unexamined".
- **Waits.** No wait reads a clock (E5) is a backbone-grade rule with no home in the statement.

## 6. Cloud lanes
A lane is a chain; lanes run in parallel. Shared files are named where two lanes meet.
| Lane | Chain inside the lane | Meets |
|---|---|---|
| **A · run** | wv-config → N8r → R0 (with 26, 77) → N9r rest (63 last) | B at `bench/line.py`, `bench/cycle.py` (row 27): A edits after wv-audit lands |
| **B · fold and served** | wv-audit → N7b (then 85, 98) → E3 | D at `hierarchy_subtree.py`: E3 after wv-subtree |
| **C · money and launch** | wv-holds → N10r rest → E1 → N13 | A at `open_cycle.py`, `mint.py` (21, 96 after wv-config); D at `shared/errors.py` (E1 after N12r) |
| **D · names and tree** | wv-subtree → N14r → N12r | C at `shared/errors.py`; N12r after wv-subtree at `command_kinds.py` |
| **E · scope and stores** | wv-scope → N6r rest → E4 | wv-scope edits import lines in 27 reader files [I]: land it first or last, never mid-wave; B at `cycle_reads.py` |
| **F · judge and tests** | wv-judge → E7 rest → E6 | A at `runner/round.py` (E6's pure rules after R0) |
| **G · webapp** | E2 browser-only links → E2 served links | B, C, E: each served link follows the lane that owns its model |
| **H · waits and connectors** | E5; BUGs 42+68, 69, 70 | A at `turns.py` (after N8r) |

**The six briefs against the moves.**
- **wv-audit** fits N7a. Add rows 10, 14 and 92 to it (it owns `read_model.py`, `live_dashboard.py`, `cycle_reads.py`), or name them as not closed. Row 27 lists `bench/cycle.py`, `bench/line.py`, `export.py`, which its Owns lack.
- **wv-config** fits as N9r's first link. Not absorbed by R0, but it must land before R0 (`runner/entry.py` calls `open_origin_round`).
- **wv-holds** fits. Settle the group-hold conflict (§ 3) before it deletes row 46.
- **wv-subtree** fits; no row. It can take row 4's `hierarchy.py` pair, since it owns both files.
- **wv-scope** is the first link of N6r, not the whole move: its own brief says 18 → about 12. Row 3 stays until the hub's parts follow.
- **wv-judge** fits as E7's first link. Row 135 (the key fixpoint) is the same file and could join it.
- No brief should be absorbed whole. R0 is the one larger move, and it follows wv-config and N8r instead of replacing them.

## Commands
- [A] `git diff --shortstat a94f68ad0 3c3fde9bb -- promptpotter webapp scripts tests` (empty)
- [B] `git show 3c3fde9bb:docs/specs/code-debt-cleanup.md | grep -c '^- \*\*'` (136); per area: awk between `^## ` headings
- [C] `git show 3c3fde9bb:scripts/complexity_ledger.py | grep -nE '"(package_lines|type_cycles|ladder_edges)"'` (114512, 18, 14)
- [D] `grep -cE '^- [0-9]+ [|] ' endstate-map.md`; per class, id and confidence: `awk -F' [|] ' '/^- [0-9]+ /{print $3}' endstate-map.md | sort | uniq -c` ($4 for confidence)
- [E] `.venv/Scripts/python.exe -I tmp/w/span.py 3c3fde9bb <names…>` (ast `end_lineno − lineno + 1`)
- [F] `git grep -lw <symbol> 3c3fde9bb -- promptpotter tests scripts`; members: `git grep -nE "def (draw|race|parent_cells|select)\b" 3c3fde9bb -- promptpotter/application/optimizers`; N13: `git grep -nE "class Group\b|AdoptionRecord|class Upgrade\b|def retune|\bretune\b" 3c3fde9bb -- promptpotter` (1 hit, `campaign.py:249`)
- [G] `git ls-tree -r --name-only 3c3fde9bb -- webapp/lib/derivations | … git show 3c3fde9bb:<f> | wc -l`, tests split on `__tests__|\.test\.`
- [H] `git grep -cE "<pattern>" 3c3fde9bb -- <path>` summed; each row's own re-test pattern, with the rev added
- [I] `git grep -lE "import.*\brun_scope\b|from .*\brun_scope\b import" 3c3fde9bb -- promptpotter | wc -l` (27)
