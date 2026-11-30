# SEQUENCE v2: one order for the six designs (integrator, read-only, 2026-11-30)

**The one root.** The three folded logs get one appender (`Log[R]`) and every door one opened `Account`; then Money's
book, the box log and the worker entry land on them, in that order. Everything else hangs off those.
**v2** folds in `SEQUENCE-attack.md` and the coordinator's eleven decisions. Measured with `git grep` at `238b538e1`
(origin/release/next; the local tree is `adfdae41d`). **(m)** measured, **[U]** not verified. 48 links, 6 waves.

## 1. The boundary ledger (type that crosses, one owner, the name decided)

| Between | Crosses | Owner, home | Name decided |
|---|---|---|---|
| Records → all | the appender of a folded log | Records, `infrastructure/store/log.py` | **`Log[R]`**, with conditional append and per-row durable from the start. Instances: `CycleEventLog`, `CommandLog`, `ChargeBook`; later the box log (H1), `activity.jsonl` (K4), the account and identity logs (A6, A7). Leaf appenders keep `io.append_jsonl`. No handle on `data_root.Kind` (it ranks above the stores) |
| Control → all | a refusal | Control, `shared/errors.py` | **`REFUSALS`**, a row is `(code, status, acts)`; the words stay at the raising site. 119 codes (m). `inner/spawn.py::_REFUSALS` → `_STOP_CATEGORY` (K1b). `domain/refusal.py::Refusal` stays the value on `LaunchEnded` |
| Host → Accounts | the home and the install | Host, `store/root.py` | `Root`; **`Install`** = `Root` + frozen settings (E1, E2) |
| Accounts → all | who asks, which home, which sandbox | Accounts, `infrastructure/store/account.py` | **`Account`** (`asker`, `root`, `inside`; `descend(hop)` at A3), opened in `account.py`, never in `root.py` (a module cycle). `AccountHandle` and the two downcasts go at A4 |
| Accounts → Runs | the sandboxable files | Accounts | **`Workspace(account)`** (A4); the `.workspace` ledger and `open_workspace` go at K4 |
| Accounts → Pipelines | a dataset | Accounts, `store/datasets.py` | `Datasets(account)` → `ResolvedDataset` |
| Host → Runs, Control | a launch's standing | Host, `domain/records/box.py`, fold `domain/job.py::BoxState` | **`LaunchAsked`, `LaunchClaimed`, `LaunchTaken`, `LaunchLanded`, `LaunchStarted`, `LaunchEnded`** (the `LAUNCH_MOVES` words). Control's "launch event" is `LaunchLanded`; Runs names none. `stages.py::Launched` dies (R6) |
| Host → Money, Runs | who is alive, who holds a cycle | Host | `BoxView.live_jobs: frozenset[str]`, `BoxView.holder_of(hop)` |
| Money → Runs | the admission's grant | Money, `domain/money_admission.py` | **`HeldBudget`**: `admit()`'s answer. Today written nowhere, it rides `JobSpec.budget` on stdin (m). M4a puts it on the job's hold line; H4's worker reads it by job id; **`LaunchSpan.held` and `lay_budget` die in H4/R6** |
| Money lines | the book | Money, `domain/records/money.py`, writer `ChargeBook` | Verbs now: `hold`, `restate`, `settle`, `release`, `lapse`, `refund`. M4b renames the lines **`Held`, `Charged`, `Released`, `CouponSet`, `Refunded`** ("grant" stays Accounts' `GrantGiven`); `Released` has no `why` |
| Runs fold | where the loop stands | Runs, `bench/cycle.py` | no `Seat` (it is `domain.l4.cells.Seat`); the frozen view is `Cycle.of(state, rows)`. The scorer is a derived property of `(resolution, drawn)`, `filed_basis` a fold clause (R2) |
| Pipelines → Runs | an optimizer | Pipelines, `optimizers/<kind>.py` | kinds `race`, `panel`, `archive`, `rewrite`; instance name = yaml node name. `Race` exposes one switch, `test` |
| uncontested | Records→Runs `CycleRecord`, `StandingRounds`, `MeasuredCell` · Control→Runs `RunMode`, `Controls` · Host→Records `data_root.Kind` · Accounts→Records `ArchiveHome` · Host→Pipelines `worker: str` · Control→browser `SERVED_CONTRACT`, `RefusalCode` | each design | unchanged |

**Files per subject:** `account.jsonl` (who it is; the one confirm-to-wipe log) · `activity.jsonl` (commands + the
workspace ledger's rows) · `charges.jsonl` (Money) · `jobs/box.jsonl` (Host) · `identity/log.jsonl` (A7).

## 2. Conflicts, each decided once (re-checked against the attack; C11, C14, C15 rewritten)

| # | Conflict | Decision |
|---|---|---|
| C1 | H4 and R6 both rewrite `runner/entry.py`; M4 gated them | **M4a → H4 → R6**, one wave earlier. M4a is only "the hold carries the grant". H4 owns `run_job`, `JobSpec`, `worker.py`; R6 owns the four run defs → `run`, and `stages.py`. M4b (tree, renames) follows R6, so no rename lands under the worker rewrite |
| C2 | K7 ↔ R6 each "easier after" the other | H4 → R6 → K7 |
| C3 | Money and Host on `application/jobs/` | M1′–M3 first (`holds.py` deleted), then H1. M4b waits on H1 (`holder_of`, the claim's ownership half) |
| C4 | H5 duplicates M3/M4 | H5 dissolved: `reap_dead_runs` dies in M3; `LaunchMove.ADMIT`, `admitted_at`, `Job.admitted` die in H1 |
| C5 | A dead job's hold: swept `Released{expired}` or derived at read | Derived: `MoneyFold` takes `live: frozenset[job_id]`. **Invariant the attack asked for:** a hold is appended only for a job already live, under the admission gate, so no hold reads released before its job registers. A normal end still appends `Released` |
| C6 | The bag split has three owners, none for Records' part | One link A4, wave 6's close. A4 re-points each `Stores` reader once, to the piece it then holds |
| C7 | A2 reshapes `LaunchedAs`; H4 deletes it | A2 drops only its two tier-root fields; H4 deletes the type |
| C8 | A5 ↔ H8 wait on each other | One link E1; E2 takes the `settings` global |
| C9 | `account.jsonl` claimed three ways | Three files, § 1 (against SPINE's one log, by decision) |
| C10 | Health: account log (K4) or box log (Host) | H1 owns `health.py`; K4 cedes it |
| C11 | R9 "reverses" `adfdae41d` | **Not a reversal.** The span's copy is the carrier SPINE § 2 names. It dies in H4/R6: the worker reads `HeldBudget` from the book by job id and each round reads the position. No R9 link; the defs are in R6's done-when |
| C12 | "`treatment:*` digests equal" | Invariant for all: every leg UNMOVED, derived UNMOVED, `estimator` equal. `treatment:*` re-keys **twice in all**: at O1, and once when the O2–O7 stack lands. Declared `decisions` moves: O5, O7 |
| C13 | Migrations in A2, A6, A7, H1, H7, M4 | Dropped: "any data may be wiped" (operator, 2026-11-30). `CLAUDE.md`'s survivor line and `docs/decisions.md` § 0011 are the stale side; **wave 1's landing amends both**. The four `v0_8_21` tests go with their migrations |
| C14 | K1b's 61 files include six of other wave-1 chains (`command_log.py`, `turns.py`, `session.py`, `origin.py`, `holds.py`, `landing.py`) | K1b closes wave 1 alone, on the merged tree. **A1b is dropped** (41 of its 53 files are A4's) |
| C15 | K2 and M1 both own `wallet_store.py` | Void: one chain L, K2′ → M1′ |
| C16 | References to links no design has | "`HeldBudget` is a fold of the book" = M4a · "nested hold" = M4b · "limit fold" = M5 · `Workspace.descend` = `Account.descend`, A3 · "Records' archive link" = A4 · "data root and survivors" = H1 |
| C17 | The three status collisions (attack 4) | `host_bearer_refused` → 401 · `data_root_unlanded` → 503 · `campaign_roster_unreadable` → 409. The rows carry them in K1a′; the three sites move in K1b, each with a test red before |
| C18 | Shared files inside wave 2 (m): M2's callers `runner/entry.py:98`, `bench/line.py:643`, and M3's 16 importers, sit in R's and A's files | M2 and M3 keep the called signatures; **M3b**, a mechanical close, re-points them on the merged wave |
| C19 | The O stack runs across waves beside R3/R4 on `bench/node_context.py` | The stack owns no file outside `optimizers/**`, `optimizer_{contract,manifest}.py`, the yamls, `gate.py::_MEMBER_FENCE`, `offline_run.py::unrun`, the example plugin. It rebases on each wave's landing; a needed `node_context.py` edit waits for R4 |

## 3. The sequence

Owned by the landing, rebased in order: the 13 `tests/*.py`, `complexity_ledger.py::BASELINE`, the generated files,
the `CLAUDE.md` probe rows, `code-debt-cleanup.md`, `behaviour_keys.json`. Past wave 1 the lists are at design grain:
re-run the exact intersect (`git grep -l` per done-when, `comm -12`) before each wave's briefs. Diff. is after earlier
waves, asserted, not measured.

| W | Chain | Link: goal | Owns | Diff. | Easier after |
|---|---|---|---|---|---|
| 1 | L | **K2′** `Log[R]` for the three folded logs → **M1′** one writer of the book | § 5 | 2, 2 | first |
| 1 | A | **A1′** `Account` and `Stores.account` | § 5 | 1 | first |
| 1 | O | **O1** `race`: one class, three yaml instances | § 5 | 3 | first |
| 1 | R | **R1** the entered round and the human act read the fold | § 5 | 3 | first |
| 1 | Kt | **K1a′** a refusal is a `REFUSALS` row | § 5 | 1 | C17 |
| 1 | close | **K1b** 160 literal `code=` sites raise by row; the landing amends the survivor rule | 61 files; `CLAUDE.md`, `docs/decisions.md` | 2 | K1a′ |
| 2 | R | **R2** the scorer is derived, `filed_basis` a fold clause, `SessionState` and `Launch.identity` go → **R3** a round's open work rides `RoundContext` → **R4** `Cycle` is a frozen view | R2's 20 (m): `bench/{cycle,difficulty,held_out,line,node_context,resume}.py`, `evidence/ab_replay.py`, `initialization/{open_cycle,scoring_scope}.py`, `inner/spawn.py`, `mask/load.py`, `origin.py`, `runner/{entry,measure,round}.py`, `scoring/{closed_rounds,sample_measurement,walk}.py`, `session.py`, `views/readout.py`; + `wiring.py`, `cycle_state.py` | 4, 3, 5 | O1, R1; R4 needs R2's holder |
| 2 | M | **M2** one position → **M3** one admission, `holds.py` (981) deleted → **M4a** the job's hold carries the admission's grant | `spend_book.py`, `money_fold.py`, `money_admission.py`, `wallet_store.py`, `served_dashboard.py`, `jobs/holds.py`, `spend_rollup.py`, `launcher/admission.py` | 3, 4, 2 | M1′ |
| 2 | A | **A2** tier roots on `Root` → **A3** one opener, `Account.descend` | `domain/job.py`, `held.py`, `stores.py`, `config/paths.py`, `dataset_access.py`, `datasets/{authored,startability}.py`, `exhibit.py`, `root.py`, `application/account.py`, `deps.py`, CLI commands | 2, 3 | A1′ |
| 2 | close | **M3b** importers and callers re-pointed (C18) | 16 files | 1 | M3 |
| 2–3 | O | **O2** `panel` → **O3** `archive` → **O4** the hub leaves potter → **O5** `rewrite` → **O6** `kind` in yaml → **O7** generic names; **one branch, one landing** | C19's list | 2, 3, 3, 4, 4, 2 | O1 |
| 3 | H | **H1** the box log, `Job` its fold; ADMIT and health move → **H2** side files are events → **H3** the lease is the worker | `records/box.py`, `domain/job.py`, `infrastructure/box.py`, `jobs/{registry,reaper,interlock}.py`, `holders.py`, `health.py`, `producer_lock.py`, `docker_host.py`, `landing.py`, `reset.py`, `main.py` | 3, 2, 3 | K2′, M3 |
| 3 | Kr | **K3** a cycle is joined once → **K5** the browser is a generated door | `served_cycle.py`, `served_dashboard.py`, `hierarchy_*.py`, `evidence/`, `cycle_reads.py`; `webapp/lib/{api,derivations}/`, `routers/commands.py` | 3, 3 | M2, K1 |
| 3 | Ka | **K4** one fold engine; `activity.jsonl` | `command_log.py`, `read_model.py`, `account_trail.py`, `application/account.py`, `ledger.py` | 2 | K2′, A3 |
| 3 | R | **R5** resume is the first iteration | `bench/resume.py`, `open_cycle.py`, `runner/{entry,loop}.py` | 3 | R4 |
| 4 | W | **H4** one worker entry, no carrier → **R6** one run entry; `stages.py`, `LaunchSpan.held`, `lay_budget` go; an inline run opens its ports once | `application/worker.py`, `held.py`, `spawning.py`, `command_events.py`, `runner/{entry,loop,round}.py`, `stages.py`, `session.py`, `commands/launching.py`, `embedded_run.py`, `queued_launch.py`, `inner/spawn.py`, `cli/commands/launch.py`, `preflight.py` | 3, 4 | M4a, A3, H3, R5 |
| 4 | E | **E1** no environment read inside: all 26 reads in 15 files (m) move to `entry_root() -> Install` | `store/root.py`, `landing.py`, `registries.py`, `grants.py`, `sealing.py`, `main.py`, `health.py`, `docker_host.py`, `outbound.py`, `visit_records.py`, `llm/{pricing,model_catalogue,capabilities}.py`, `connectors/harbor.py`, `config/paths.py` | 3 | A3, H3 |
| 4 | H | **H7** bulletins are box events | `domain/bulletin.py`, `application/bulletins.py`, `bulletin_acts.py`, `bulletin_board.py` | 1 | H1, K4 |
| 5 | M | **M4b** one tree on the book; lines renamed → **M6** no `Bill` copy and no `Hold` on the cycle ledger (today `holds.py:118`) → **M7** each budget axis has one writer: money on `Held`, rounds and wall clock on `StandingBudgetRecord` → **M5** one fold; the limit leaves `User` | `records/money.py`, `money_fold.py`, `money_admission.py`, `cycle_state.py`, `campaign_store.py`, `launcher/{admission,opening}.py`, `llm/{telemetry,spend_book,wallet}.py`, `spend_rollup.py`, `offline_run.py::bought`, `account_spend.py`, `quota.py` | 3, 2, 3, 2 | H1, R6; one wipe for all four |
| 5 | K | **K7** a handler decides, the dispatcher appends (every kind) | `commands/*.py` less `launching.py`, `dispatcher.py`, `domain/command_{kinds,effects,events}.py` | 3 | R6, M3 |
| 5 | A | **A8** `Caller` goes; a door hands `Account` | `caller.py`, `deps.py`, `mcp/server.py`, `admin_bot.py`, `host_surface.py` | 1 | H4 |
| 5 | close | **E2** the `settings.X` module global (53 sites, 28 files (m)) becomes `Install` values handed in | the 28 files | 3 | E1 |
| 6 | R | **R7** a fork is its two records → **R8** L4 is the same run, descended | `bench/fork.py`, `launcher/opening.py`, `open_cycle.py`, `runner/entry.py`, `run_handles.py`, `inner/` | 3, 3 | R6, M4b, A3 |
| 6 | H | **H6** a cycle's hold is a lease in the box fold | `producer_lock.py`, `run_phase_control.py`, `campaign_store.py`, `run_state.py`, `layout.py`, `holders.py` | 4 | H3, H4, R5 |
| 6 | A | **A6** the account's log and fold → **A7** the host's identity log | `user_store.py`, `application/account.py`, `domain/account_state.py`, `grants.py`, `tokens.py`, `accounts.py` | 3, 2 | K4, M5 |
| 6 | close | **A4** the bag dissolves; the handle and both downcasts go → **S1** `RunScope` (11 fields, one ContextVar) keeps only what a send cannot derive from `Account` and the fold → **K6** no `io.write_*` outside `infrastructure/store/` | 82, then `run_scope.py` and its binders, then 23 files | 3, 4, 2 | every deletion before it; S1 needs A4 and R6 |

**Edges.** K2′→M1′→M2→M3→{M3b, M4a, H1, K3, K7} · K1a′→K1b · A1′→A2→A3→{K4, H4, R8, E1} · O1→{R2, O2…O7} ·
R1→R2→R3→R4→R5→{R6, H6} · H1→{H2, H3, M4b, H7} · H3→{H4, E1, H6} · **M4a→H4→R6→{M4b, K7, R7, R8, S1}** ·
M4b→M6→M7→M5→A6 · K3→K5 · K4→{H7, A6} · H4→A8 · E1→E2 · everything→A4→S1→K6. No back edge.
**Moved from v1:** R2 W1→W2 · A1b gone · K2+M1 one chain · M4 split, M4a W4→W2, M4b/M6/M5 W4→W5 · H4→R6 W5→W4 ·
E1 W5→W4 · K7, A8 W6→W5 · O2–O7 one landing · new: M3b, M4a, M7, E2, S1.

**Wipes, counted and named in each commit** (`ls .promptpotter/projects/*/campaigns` first). W1: origins banked under
`treatment:{capo,capo-pobb,gepa,potter}`. W2: none. W3: H1's job files and side dirs (the quota refill is accepted);
K4's command log and workspace ledger, tombstones included; the O stack's one re-key and the campaigns whose
`decisions` move. W4: `bulletins.json` (accepted). W5: `charges.jsonl`, `grant.json` and every cycle ledger, once.
W6: the live box's user list, tokens and grants, last, as one confirmed wipe (the operator's step).

## 4. Each wave's measure

Before, at `238b538e1` (m): package 113,785 lines, 1,609 classes, 455 files; tests 28,929 lines, 80 classes.
`type_cycles` 7, `deferred_imports` 6, `ladder_edges` 11 are **ceilings in `BASELINE`**: each merged wave prints the
real rows with `python scripts/complexity_ledger.py`, and none may rise.

| After | Lines [U] | Named old code at 0 (hits/files today, m) | Structure, or only a name? |
|---|---|---|---|
| W1 | **+150 to +300** (the table, `Log`, `Account`, `Race`) | `code="…"` 160/61 · `BlockRace\|next_block` 10/4 · `(charges\|book)\.append\(` in `application/ infrastructure/` 10/3 · `state\.(resumed_from_round\|human_intervened)\|def _next_round` 12/6 | all structural; classes rise |
| W2 | ≈ −600 | `state\.scoring\|filed_basis` 62 reads/20 files (not the class name: a renamed holder would pass) · `jobs\.holds` 16/16 · `def (_out\|spend_counts)` · `tenant_stores\(\|local_stores\(\|registered_or_default_identity\(` 32/16 · `restate_rounds\|replay_priors` | `jobs\.holds` falls by a move: count `holds.py`'s 981 lines against what its new homes gained |
| W3 | ≈ −2,650, ≈ −1,300 TS | `producer_id` 24/5 · `admitted_at\|LaunchMove\.ADMIT` · `open_workspace\(` 4/4 · `compile_prompt\(` under optimizers 6 · `optimizers/{capo,gepa,levi}/` · `consults` 22/6 | O7's kind strings fall by renaming alone |
| W4 | ≈ −450 | `JobSpec` 9/3 · `LaunchedAs` 9/3 · `QueuedLaunch` 15/7 · `HeldLaunch` 33/6 · `\bLaunched\b` 39/4 · the five run defs 38/15 · `lay_budget\|run_budget\(` 17/9 · `os\.environ\|os\.getenv\|home_from_env\(` outside `root.py`, `config/` | structural |
| W5 | ≈ −450 | `hold_on\(\|cycle_share\(\|GrantStore\|class Lapse` 22/10 · `money: Bill \| CallPrice` · `Replaying\|replay_of` · `Caller\(\|import Caller` 14/10 · `\bsettings\.[A-Z_]{3,}` 28 files | the money line names fall by renaming alone |
| W6 | ≈ −650 | `\bStores\b` 522/82 · `AccountHandle\|held\(bound_account` 6/4 · `ForkCut\|onto_fork` 32/7 · `Spawner\|InnerSpawnContext` · the six cycle and pass lock defs · `write_(json\|text\|bytes\|yaml)\(` outside `store/` 33/23 | `\bStores\b` stays flat until here: report the count of non-`account` fields still read off the bag per wave instead |

Total ≈ −4,400 Python [U] (the designs' nets, less wave 1's rise). **Also printed per wave:** the real ledger rows; the
files touched by two or more links of the wave (wave 1 (m): `wallet_store.py`, and K1b's six of C14); the `[U]`
done-whens closed (open today: K5's, R3's `Lineage.rounds`, O1's `Turn.moved`, H6's jobless hold); test lines and
classes by `git grep -c '' <rev> -- 'tests/*.py'` and `git grep -cE '^\s*class \w+' <rev> -- 'promptpotter/*.py'`.
**The scatter** scores feat/fix commits, so it is re-scored after each wave on those landed since
(`.claude/jobs/2f9e3f92/tmp/w/c9c/{gather,kinds,score}.py`), never ahead. "Recipe sites" is dropped: it was asserted.

## 5. Wave 1 in full (five chains, one sweep; the ten pairwise intersects are empty (m, the attack's))

**Every chain.** Base `238b538e1`. Each link first writes the test named in § 6, sees it green (red only where the
row says behaviour moves), then changes code. Checks: `python scripts/gate.py --changed`, `python scripts/gate.py
--only equals-main --against <base home> --derived` (every leg UNMOVED, derived UNMOVED), `python
scripts/offline_run.py --digests` (`estimator` equal). One full gate on the merged wave. An edit outside the list is a stop.

**L · K2′ → M1′.** Goal: `store/log.py::Log[R]` (row adapter, lock, tail, folds, conditional append, per-row durable)
under `CycleEventLog`, `CommandLog`, `ChargeBook`; then every money line is built inside `ChargeBook`'s verbs `hold`,
`restate`, `settle`, `release`, `lapse`, `refund`. Files: `store/log.py` (new), `infrastructure/ledger.py`,
`store/{command_log,read_model,wallet_store}.py`, `jobs/holds.py`, `llm/spend_book.py`, `maintenance/landing.py`.
Pinned: `CycleEventLog.open`, `CommandLog(account, jobs_dir)`, `ChargeBook(account)`. Done when: `append_line\(`
outside `store/{io,log}.py` = 1 (`readout.py`); `appending\(` outside them = 1 (`measurement_archive.py`);
`append_jsonl\(` in `ledger.py`, `read_model.py` = 0; `(charges|book)\.append\(` in `application/ infrastructure/` = 0.
Out of scope, named: the `Hold` at `holds.py:118` on the cycle ledger is M6's; `grant.json` is M4b's. Wipes: none.
Stop: `Log` needs a per-log branch; a verb needs a new line shape; `data_root.py` or a leaf appender needs an edit.

**A · A1′.** Goal: frozen `Account(asker, root, inside)`, constructed in one function of `store/account.py`;
`Stores.account` built with it. Files: `store/account.py` (new), `store/stores.py`. `build_stores`' signature,
`RunScope`, `wallet.py`, `docker_host.py`, `run_handles.py`, `root.py` are untouched. Done when: `git grep -c
"Account(" -- promptpotter/infrastructure/store` shows one constructing site; `Stores` carries `account`. Wipes: none.
Stop: `Account` needs a store field; a second minter appears (`sandbox_store` waits for A3's `descend`).

**O · O1.** Goal: one `Race`, instanced as `paired_t`, `minibatch_gate`, `pobb`; yaml untouched. Its one switch is
`test`; `against` and the row knobs are fixed by the kind. Each instance keeps its filing site (`cut`, `ruling`,
`judge`) and iteration order. The raceless path keeps an inline all-rows `Decision`. Files: `optimizers/race.py`,
`optimizers/row_policy.py` (new), `optimizers/__init__.py`, `potter/{race,pobb,row_policy,members,knobs}.py`,
`capo/members.py`, `gepa/members.py`, `scoring/{race_protocol,turns}.py`, `bench/node_context.py`,
`scripts/offline_run.py::unrun`. Done when: `BlockRace|next_block` in `promptpotter scripts` = 0; `class
(PairedTRace|_GateRace|PoBBRace)|class (PairedT|MinibatchGate|PoBB)\(` = 0; `unrun` lists no file outside
`optimizers/` for any treatment. Wipes: the four treatments' banked origins, named old → new. Stop: any leg MOVED; a
yaml edit; `ladder_edges` rises; `estimator` moves for a cause other than an inner ledger stamping the re-keyed digest.

**R · R1.** Goal: `resumed_from_round` and `human_intervened` are clauses of `CycleState`. Files: `session.py`,
`initialization/open_cycle.py`, `domain/cycle_state.py`, `bench/resume.py`, `runner/{entry,loop}.py`,
`scoring/walk.py`. Done when: `state\.(resumed_from_round|human_intervened)|def _next_round` = 0 (12 sites, 6 files
(m)). Falsifier: `test_archive.py`'s rewind, re-entered round and gate-halted origin tests; legs `resumed/`,
`diverged/`, `rebased/`, `gated/`. Wipes: none. Stop: the fold needs a second field to answer before and after a rewind.

**Kt · K1a′.** Goal: `REFUSALS`, 119 rows of `(code, status, acts)`, with C17's three statuses; `RefusalCode` in
`types.generated.ts`; `errors.ts`'s hand list goes. Files: `shared/errors.py`, `scripts/build_ts_types.py`,
`webapp/lib/api/errors.ts`. Done when: `RefusalCode` is generated; a test holds that every code a door answers is a
row. `x-served-contract` moves once, named. Wipes: none. Stop: a fourth code with two statuses.

**Close · K1b**, alone, on the merged wave: every literal `code=` site raises by its row; the three C17 sites change
status; `_REFUSALS` renamed. Done when: `git grep -cE 'code ?= ?"[a-z_]+"' -- promptpotter` counts `shared/errors.py`
only. **Landing task:** amend `CLAUDE.md`'s survivor bullet and `docs/decisions.md` § 0011 to the 2026-11-30 rule.
**Not in wave 1, checked by exact intersect (m):** M2 calls into `runner/entry.py:98` (R1's) and `bench/line.py:643`;
A2 edits `scripts/offline_run.py` (O1's), `held.py` and `build_stores`' signature (pinned by A1′). Both open wave 2.

## 6. The test each link writes before it changes code (attack § 7)

| Link | The fact, as a test | Before → after |
|---|---|---|
| K2′, M1′ | a `Hold` and a `Refund` are fsynced before return and a `Bill` is not; `settle` lands bills and close in one locked write; a duplicate key refuses inside the write under two writers (409 `idempotency_key_acting`) | green → green |
| A1′, A3 | an L4 sandbox's sends draw the owner's book and keys, checked by file placement | green → green |
| O1 | `Turn.moved` is false on capo and gepa legs; potter's treatment key covers only its own files and the toolkit files it instances | green → green |
| K1b | each C17 site answers its decided status at every door | **red → green** |
| R2 | every `Session` copy grades with the locked scorer after `origin.py:178` | green → green |
| M2, M3 | the refusal order and each 409/422 per door; the free tier's refusal; `launch_room_gone` under contention | green → green |
| M3, H1 (C5) | a hold whose job is registering is never read released by a second admission | green → green |
| M4a, H4, R6 | a spawned worker's budget equals the admission's `HeldBudget`, at the REST spawn and the queued promotion too (no offline leg walks them today [U]); an inline launch calls `init_services` once | green → green; the inline count **red → green** if it is 2 today [U] |
| H1 | the daily launch count before and after the landing's wipe | green → green, the wipe named |
| H3, H6 | after a kill -9 the next launch on that cycle is admitted exactly once | green → green |
| R5 | a resume after `--from N` enters the round the fold names, at the same spend position | green → green |
| M7 | a set-limits act moves the money axis on the book alone and rounds on the cycle ledger alone | **red → green** |
| E1, E2 | a process whose environment changes after entry answers as before | **red → green** |

## 7. Decisions on record

**Operator, 2026-11-30, all five forks as recommended:** the user wipe last, confirmed once · both money wipes
accepted, grants re-set by hand · a third party's manifest is a workspace folder, the entry point for node kinds only
· paper-node call records gain their injection breakdown · shares stay stated here, derived in a link after.
**Coordinator and operator, same day:** the eleven decisions this v2 applies (wave 1, the three statuses, R2's
holder, the M4 split, one O landing, no one-value switch, no accepted regression, E2 / S1 / M7, tests first, the
measure, the wipe rule).
**Decided here (veto any):** layers stay · all four optimizers become yaml, potter-only kinds stay kinds, no
parent-picking fold · one `REFUSALS` table · K7 covers every kind · three logs per account · health on the box log ·
`Priced` is a field · the kernel lock proves a death; one box log, 7-day compaction · the API admits money before it
answers · a dead job's hold is derived at read (C5) · H5 dissolved, A5 + H8 = E1, A4a/b/c = A4, no `Seat` type ·
M7 keeps rounds and wall clock on the cycle ledger · K6 needs no `Kind` handle · H6 lands, last.
**Not decided, for the coordinator:** which wave's landing takes the O stack (it needs R4's `node_context.py`; wave 3
if green) · E2's and S1's file lists are not intersected [U] · whether R1's ~9 sites that R5–R7 delete are worth
landing first or belong inside R5 (kept in wave 1: R2 reads its fold clauses).
