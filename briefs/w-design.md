# w-design: move W at `935d07f6f` (tree `wt-crit`; paths under `promptpotter/`; every count is my own `git grep … | wc -l` there; `[U]` = not verified)

## 0. The premise is stale: W landed
- BACKBONE § 4 row W was written at `ff429d376`, 48 commits before this tree. Its four parts landed as four commits, not four chains:
  `4a04f471b` (rounds, passes), `9ce970a62` (money, group, status, refund), `1cc29107e` (the served round, the delta), `dc94032b2` (knob provenance). `9f71ce2f8` (one tombstone, `PassRefusal`) rode behind them.
- The wipe ("wipe 1 of 1") and re-key 2 are spent. `assets/behaviour_keys.json` reads `world "2"`, potter `f4764b49d7d0278d`, capo-pobb `0b6c3e33821a23ef`, estimator `fb614a67932c8f8a`.
- **There are no four chains to dispatch.** What stands is 3 links in one chain: one in (d), two riders. Parts (a), (b) and (c) hold 0.
- N13's two shapes that BACKBONE parked in W (`AdoptionRecord`, a second `Group.purpose`) are not built and stay N13's (§ 1c).

## 1. Each part: what went, what stands, what is persisted

### (a) Rounds: landed, 0 links; batch 6 does the round-0 part
| BACKBONE item | State | Evidence |
|---|---|---|
| One `Round` | done | `domain/round.py::Round` (line 164); `RoundResult\|RoundStatement\|RoundOutcome` 0 lines. `RoundEnding` (40 lines, 11 files) is an election's ending, a field's type, and stays |
| The close at the election | done | `settle_owed_outputs`, `_adapt_beside_overlap`, `ControllerAct`, `ElectionRecord` 0; `open_round` 7 |
| `run_standing` off the statement | done | `e947d9027`; `records/rounds.py:37` reads it off `cycle_state.py::StandingRounds.standing` |
| `summary()` off the statement | done | `git grep -nE "def summary\b" -- promptpotter` 0; `StandingRound`, `RoundSummary` 0 |
| `panel_precision` off the statement | **cut: it stays stamped** | below |
| Round 0 through the round walk | `935d07f6f` did the walk; b6-seat does the seat | below |

- **`RoundClosedRecord.panel_precision` stays** (`domain/records/rounds.py:53,76-78`; the filed row "`panel_precision` is stored on the close").
  - It pairs the leading arm's rows with the origin's, per-cell SEs included (`l4/proxies.py::panel_precision`, line 336). The close files addresses, never rows, so no fold of closes rebuilds it.
  - Its one reader is `domain/dashboard_rows.py::served_rounds` (line 560), called by the fold `domain/dashboard_fold.py:653`. A `domain` fold reads no archive.
  - It is a stamp of rows read at the close, as `Round.health` is (`round.py:176`: "stamped, never re-derived"). Taking it off the statement needs the dashboard fold to read the archive: a new edge downward for 5 lines.
  - What is left of the row is its type knot (`records/rounds.py` → `l4/proxies.py` → `stop.py`), and critique 3 § 5 cut the work that only lowers `type_cycles`. The row is rewritten to the knot alone when the next chain touches the doc.
- **Left of (a) after b6-seat lands** (its 5 links take `seat_campaign_origin`, `standing_origin`, `try_inherit_fork_origin`, `CampaignOrigin`, `Cycle.{seat,seat_plan,plan}`, `open_line_bench`, `is_origin`): nothing for W.
  - Stays by decision: `Cycle._seated` (11 lines; 14 readers need a round during round 0's walk), `bench/line.py::bench_origin` (8 lines), `runner/round.py::run_init` (8 lines).
  - `round_num == 0|round == 0|round_num > 0` reads 10 lines (19 → 14 → 10): wording (`results_health.py:458`), asserts (`round.py:244`, `difficulty.py:253`), served standing (`hierarchy_subtree.py:434`), one member read (`potter/members.py:274`). None is a second walk.
  - `Cycle.start`'s `DifficultyView.open` and `PreparedRun.origin` hold the launch-resolved arm until the first `open_round` (seat-design § 2, `[U]` there). If it stands after batch 6, it is the launch lane's row.
- Persisted shapes: none change. SURVIVOR: none.

### (b) Passes: landed, 0 links
- One family: `domain/records/passes.py` declares `SampleStartedRecord`, `SampleScoredRecord`, `RaceStandingRecord`, `PassGradedRecord`, `BenchScoredRecord`. `RaceCatchUpRecord` 0.
- Catch-up as a record is deleted. What reads `catch_up` now (4 lines, 3 files) is the race prior's method on the member face (`scoring/race_protocol.py:135`, `potter/race.py:142`, called at `scoring/turns.py:695`): a catch-up is its prior's `sample_scored` cell. That is the end state.
- An arm's state is filed where it moves: `records/rounds.py::ArmRecord` (line 142).
- Persisted shapes: none change. SURVIVOR: none.

### (c) Money and group: landed, 0 links
- Ceiling and share are `Hold` lines: `domain/records/money.py::Hold` (line 52), filed through `jobs/holds.py::hold_on`.
- A nested hold names its kind in `Hold.resource`, read by `spend_book.py::nested_kind` (line 361). `_ENCLOSED|enclosed_as` 0.
- `groups/{id}.json` with a purpose: `domain/campaign.py::Group.purpose: Literal["compare"]` (line 255); `data_root.py:598` files it `Fate.RUN`.
- `AdoptionRecord`: 0 hits. **Decided: N13 builds it with its writer.** A new record kind is additive: no ledger holds one, so no wipe. The same holds for a second `purpose` value. Building either now is a shape nothing writes.
- **The charge book is not a SURVIVOR.** `data_root.py:373` declares `CHARGES` `Fate.RUN`. Only `Kind.durable` (line 242) names it beside the survivors, for fsync. It holds `Hold`, bill and `Refund` lines, folded by `read_model.py::charge_book_fold`. A landing keeps the book and appends each refund to it (`maintenance/landing.py:609`).
- No link here reshapes a charge line, and b6-launch reshapes none (`launch-design.md` § 3: "`Hold.resource` gets the same kind"). **No migration is owed.**
- The rule every later brief on `domain/records/money.py` carries: a reshaped charge line makes every account's book unloadable, and a RUN kind that does not load is dropped `[U: landing.py:452-457 files it in neither `caches` nor `unloadable`; the drop itself not traced]`. Such a change ships a one-shot migration under the landing, as a survivor's does.
- Not W: `jobs/holds.py` is 975 lines against ≈480 (N10r); `LedgerSpan.enclosed: bool` (11 lines in `read_model.py`, `cycle_line.py`, `money_fold.py`, `account_spend.py`) is a flag on a span, N7r's to judge.

### (d) Status: landed, 1 link stands
- **12 vocabularies → 3 axes: done as a sort, not a deletion.** `StatusMark`, `DashboardState`, `JobStage` are 0; nine enum names stand. The axes as the code names them:
  - where the loop is: `phases.py::CampaignPhase` (8);
  - why it stopped: `phases.py::StopReason` (28), with `StopOutcome` (4) and `StopCategory` (6) as tables off it, and `PauseCause` (6) beside it;
  - what the run is doing, derived at the read: `phases.py::RunPhase` (8), with `ProducerState` (7) served beside it.
  - `LifecycleStatus` is the campaign's. `LaunchState` (`domain/job.py:92`, a property, never stored) is the launch lane's.
- **The refused-send field split: done.** A walk's end is `phases.py::WalkEnd` (7 values), asserted disjoint from `StopReason` (`phases.py:98`). The row is gone from `code-debt-cleanup.md`.
- **`CycleIndex` restates no ending: done.** `domain/cycle_index.py::CycleIndex` holds no stop, outcome or phase field. It holds `rounds` and `standing`; index.json's `Fate` was not found (`[U]`), so "a derived view may hold them" is my reading.
- **`cycle_final` still restates three values: stands.** `domain/cycle_result.py::CycleFinal.{rounds_to_separable,rounds_to_improved,n_rounds_after_origin}`. The first two are `run_standing.py::round_clocks` over the cycle's closes (`runner/entry.py:166-168`); the third is `sum(len(span.own))` over the line's spans (`entry.py:141-142`). 19 lines name them across `promptpotter`, `tests` and `scripts`; the webapp reads none. Link 1.
- `resumed_from_round` stays on `CycleFinal`: it is the launch's (`session.py:112`), and no record was found stating it `[U]`.
- **Persisted shape that changes (link 1):** `cycle_final` loses three keys; `CycleFinal` is strict: RUN wipe of every finished cycle. The served event schema moves (`docs/specs/events-asyncapi.generated.json:1972,2038,2049`).
- **SURVIVOR:** none. `Job.stage` is typed `LaunchStage | RunPhase.RUNNING` (`domain/job.py:137`) and is not touched.

## 2. The riders
| Rider | State at `935d07f6f` | Evidence |
|---|---|---|
| `sp_hash` from the `config_key` chain | done | `pipeline_schema.py:1277`: `config_key(self.node_configs(...))[:ID_HEX]`. b5-node link 2 then deletes the delegate `JobSearchPoint.sp_hash` and re-points 9 call lines (`node-design.md` § 2); bytes unmoved |
| `ValidationFailure.axis` optional | done | `domain/failures.py:78`: `axis: str \| None` |
| "wound" renamed | done in the engine (`9ce970a62`: `l1_wounds` → `l1_failures`); 3 doc lines and the offline leg stand | `git grep -nwi wound -- promptpotter` 3; `scripts/` 23; `docs/developer` + `tests/CLAUDE.md` 3. Link 3 |
| The L2 steer as a layer | **stands** | `\.steered\(\|steered_layout\|steered_onto` 9 lines, 6 potter files. The one row marked "Rides with: W". Link 2 |
| `CandidateDelta` from `loci()` | done (`1cc29107e`) | `opt_search_point.py::candidate_delta`, 5 callers |
| The knob-provenance mint field | done (`dc94032b2`) | `pipeline_responses.py:800,889` read the fold's stamp (`campaign_config.py::node_knob_layers`) |
| `inner_campaign_id` | done (`9ce970a62`: "inner ids move by content") | `inner/spawn.py:111`. b6-seat link 1 re-keys `cell_key` once more |
| `SampleFoldRow.cells` | done (`4a04f471b`, CACHE refold) | `store/archive_queries.py:199` |
| `Election.deciding_pair` | done | `domain/round.py:112`; set at `potter/election.py:278`, `runner/round.py:236` |
- **What batches 5–6 do to W's surface:** `935d07f6f` did (a)'s walk. b6-seat does (a)'s seat and one more L4 cell re-key. b5-node finishes the `sp_hash` rider's call sites and names the steer as not its own (`b5-node.md:105`). b5-refusal2 link 4 deletes `StopReason.NOT_ADMITTED` (28 → 27, its own RUN wipe). No batch 5–6 brief owns the steer, `CycleFinal` or the "wound" words.

## 3. The residue: one chain, three links

**Chain `w-rest` (Opus), BASE = batch 6's landing.** After b6-seat (link 2 builds on `runner/round.py::round_context`, its link 3) and after b5-node (it owns the `NodeConfig` readers in `optimizer_manifest.py`).

1. **A final states no round count.** Decided: the three values are `domain/stop.py::CycleResult`'s, computed at the close from the closes and spans `runner/entry.py` already holds; a reader of a banked cycle computes them from the fold.
   - Goes: three fields of `CycleFinal`, their lines in `entry.py:149-168`.
   - Re-pointed: `views/render/phase.py:257,322-323`, `inner/transcript.py:103`, `l4/proxies.py:204`, `scripts/offline_run.py:1744-1745` (the trace reads `final.rounds_to_*`), `views/readout.py::_handle_cycle_final`.
   - Done when `git grep -nE "rounds_to_separable|rounds_to_improved|n_rounds_after_origin" -- promptpotter/domain/cycle_result.py | wc -l` is 0 [3].
   - Owns `domain/cycle_result.py::CycleFinal`, `domain/stop.py::CycleResult`, `entry.py`'s `CycleFinal(` build, `render/phase.py::render_cycle_final`, `cycle_state.py::CycleFacts` (its `final` read only), the regenerated `events-asyncapi.generated.json`.
   - Size: `cycle_result.py` ≤ 55 [61].
   - Data: RUN wipe (`cycle_final`). The trace's two paths move: named old → new.
   - **Stop and report** if `readout.py` cannot reach the cycle's closes where it renders the final (`[U]`; `dc94032b2` says it renders off the fold).
2. **The steer is the last layer of the optimizer's nodes.** Decided:
   - The steer is a contract slice, `optimizer_contract.py::Steer(StateSlice)` holding `nodes: dict[str, ManifestNodeOverlay]`, the shape `L2Memory.steer` has today (`potter/records.py:55`). A steering member `put`s it. `Steer` is free (0 hits).
   - It is laid on the round's selection only, never into `cycle.config`. So `Treatment.digest`, `optimizer_manifest.py::resolved_overrides` (line 1151) and the resume drift check read what they read today. **If any of them moves, stop.**
   - `Cycle.optimizer` (`bench/cycle.py:191`, read on 32 lines) stays the config's selection. The steered selection is the round's: `round_context(cycle, round_num)` lays `Steer.nodes` as the last layer of `config.optimization.nodes`, selects, and `RoundContext` carries it. `NodeContext.knobs`, `Calls.levers` and the call settings read the round's.
   - **Link 2a is a read-only partition of those 32 lines:** which read inside a round's walk and must see the steer. It reports before any edit. A reader that must see the steer and cannot reach the round context stops the link.
   - Timing: L2's `land` puts the steer in round N's ADAPT, which opens round N+1 (`4a04f471b`), so round N+1's context is built after it (`[U]`: not traced).
   - The roster is `OptimizerPhase.steers` (`optimizer_contract.py:536`). Potter's L2 declares `{temperature, n_variants, layout}` (`members.py:385` holds two today). The manifest's check (`optimizer_manifest.py:736-746`) admits a key the target declares in `outer_levers`; `layout` is one (`dispatch/injections/registry.py:71`).
   - The cap is a knob: `L1GenerateKnobs.n_variants_steer_cap` (0 hits), default 3, optional. An install's `optimizers/*/pipeline.yaml` is a SURVIVOR (`data_root.py:276`) and loads unchanged.
   - Goes: `L2Memory.{steer,steered,steered_layout,steered_onto}` (`records.py:55-82`, 28 lines), `l1.py::variants_this_round` (4), `_generate`'s `temperature=` and `llm_call`'s `temperature` parameter, `dispatch/prompts.py::node_layout`'s steered branch, the reads at `members.py:441-442,458,475`.
   - Done when `git grep -nE "\.steered\(|steered_layout|steered_onto" -- promptpotter | wc -l` is 0 [9] and `git grep -nw variants_this_round -- promptpotter tests | wc -l` is 0 [4].
   - Owns `potter/{records,members,l1}.py`, `potter/dispatch/prompts.py`, `potter/dispatch/injections/layer_state.py:111`, `optimizer_contract.py::{Steer,OptimizerPhase.steers}`, `optimizer_manifest.py::steered_axes` and its check, `round_context`'s selection, `assets/optimizers/potter/pipeline.yaml`'s knob.
   - Sizes: `potter/records.py` ≤ 120 [147]; `potter/l1.py` ≤ 555 [561]; `optimizer_contract.py` ≤ 1,146 [1,134], named growth.
   - Data: RUN wipe (potter's `optimizer_state`). Re-key: potter `f4764b49d7d0278d` → new; any other fingerprint that moves is named old → new with the bound name that moved it. Decisions unmoved on every leg; `potter/rebased` (it scripts `l1_overrides` on every L2 answer) proves the steer.
3. **"wound" is gone** (after fork F1; no data).
   - Domain: `results_health.py:108,114` say "failure map", "Failure 1–4"; `failures.py:181` says "sibling-failure".
   - Offline run: `WOUNDS` → `UNHEALED`, `WOUNDED = "wounded"` → `"unhealed"`, `--wound` → `--unhealed`, `ByCallIdentity.wounds` → `.unhealed`, `wounded_leg`, `wound_marks`; `docs/developer/offline-run.md:46,72`, `tests/CLAUDE.md:17`, and the two debt rows naming `*/wounded`.
   - Done when `git grep -nwiE "wound|wounds|wounded|wounding" -- promptpotter scripts docs/developer tests | wc -l` is 0 [29].
   - Owns those lines only. `offline_run.py`'s leg bodies are shared with b6-gate's pool: this link edits names, never `run_child`.

**Order.** 1 is disjoint from 2 and goes first. 2 follows b6-seat link 3. 3 goes last, on scripts and docstrings. Links 1 and 2 wipe; they reach main before the operator's next box update, beside b6-seat's wipe, so the box lands its data once.

**The landing's proof.**
- The offline run, every optimizer: decisions unmoved on every leg but link 1's two trace paths; `potter/rebased` forks once.
- `python -m promptpotter land-data --dry-run` on a copy of a pre-landing home: it lists every finished cycle's campaign as dropped, each account's refund (`landing.py::Refunded`), and **0 unloadable survivors**.
- Digests, named old → new in the commit body, printed from the commit's own tree: potter's fingerprint (link 2); the estimator and capo, capo-pobb, gepa, levi only if they move.
- `gate.py --changed` per link; one full gate on the landing.

## 4. N7 first? No
- BACKBONE ordered W after N7 so that W's reshapes would meet one reader. W landed before N7 collapsed: `4a04f471b` precedes `359413540`, `e947d9027` and `6dabfedf6`, and `domain/cycle_state.py` is still 1,359 lines with 24 classes against ≈520.
- The price is paid. It was W's reshapes edited in several folds, and it is why N7r still stands (`_HoldsFold`, `_RunLimitsFold`, `_Timeline`, `StandingRoster`).
- The residue reads no round fold. Link 1 touches `CycleFacts.final`'s one read; link 2 reads `optimizer_state` through the contract; link 3 reads nothing.
- **If N7r runs beside `w-rest`,** the one shared def is `cycle_state.py::CycleFacts`. Link 1 lands first, or N7r's brief names it.

## 5. Unverified, in one place
- No command was run: no gate, no offline run, no `land-data`. Every "done" above is a grep of defs and a commit body, never a green leg.
- `[U]` The readout reaches the closes (link 1). `[U]` Link 2's timing, its 32-reader partition, and which fingerprints move.
- `[U]` An unloadable charge book is dropped at a landing (§ 1c). `[U]` index.json's `Fate`.
- `[U]` The box lands data at its restart on new code (`landing.py::land_at_entry`), not at the push: read from the def's name and the repo rule, not traced.
