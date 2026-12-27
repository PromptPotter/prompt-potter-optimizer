# rt-suite (R30): every other check costs what it guards

**Partly met.** Cold, pytest fell 44 %, mypy 42 % and eslint 20 %; no check reached half, and optimizer-plugin did not fall. `arc/rt-suite` = `75c0a687ec`, base `813f927c58`.

| check, alone, 4-core Linux | cold before → after | warm before → after |
|---|---|---|
| pytest | 53.4 → 30.0 s | same |
| mypy | 44.1 → 25.5 s | unread → 0.5 s |
| eslint | 23.9 → 19.1 s | unread → 0.9 s |
| surface-ledger's own count | 7.8 → 6.7 s | 1.7 → 1.8 s |
| engine-host | 12.7 → 11.5 s | same |
| optimizer-plugin | 19.8 → 20.7 s | 8.8 → 8.9 s |

**Links**

1. Census: below, no commit.
2. `f9d4d6e72`, +137 −303. `test_lines` 17,052 → 16,898, `test_facts` 237 → 236. Gone: `World.vanished`, `refused_mid_walk`, `every_checkpoint_pickles`, `pytest_terminal_summary`, `_pays_session_setup`. Come: `world.py::scripted`.
3. `5d9628e29`, +13 −14. mypy's two platform passes run side by side: the same processor time, twice the memory (1,310 MB Linux; Windows unread). Two eslint rules gone.
4. `75c0a687e`, +70 −82. One parse and one walk per file, where the ledger and `refusal-words` each took several. The ledger's kept facts survive a `BASELINE` edit. Its printed counts are identical.

**A user notices** nothing. `promptpotter/` is untouched.

**Proof.** `gate.py --against 813f927c58`: 32 checks green, `equals-main` included (24 on greens kept from this content's run just before). Digests equal; no decision or request moved.

**Deviations**

- `--against /tmp/hb`, as `common.md` writes it, is refused: "names no commit". I passed the base commit.
- `wip/rt-suite` holds the unfolded history; the fold could not be pushed there without force.
- Link 2 also cut inputs: 40 → 24 rows by default, 40 → 24 sends in the burst fact, 200 → 60 share histories.

**Decided in-run**

- `mypy -n` and `--native-parser` are faster (11 s a pass), but experimental and untried on Windows: not taken.
- Restoring mypy's cache on CI was built, then removed: `extras` refuses a CI cache it does not list, and that check is not mine to edit.

**Owed**

- CI's own seconds, and mypy's peak on Windows.
- The owner's word on CI's mypy cache (Rows to file, 1): the largest saving left on CI.

## Deleted guards and what holds them

| gone | the loss | now |
|---|---|---|
| `test_gepas_gate_pairs_no_prior` | a gate built holding a prior pays catch-up cells | `gepa`'s straight leg fails (`KeyError`) |
| the ε loop in `test_race.py` | none: it showed why the e-process is offered beside ε | the known-answer table beside it stays |
| `every_checkpoint_pickles`, a checkpoint each line | none: an unpicklable fold is logged and refolded on a cold read | by reading, not broken on purpose; legs run at the production cadence |
| the killed child of `test_reaper.py` | a kill lets the lock go | `potter/gate-lost`; `test_a_keyed_lock_excludes_another_process_until_its_holder_dies` |
| `no-deprecated`, `no-misused-promises` | a deprecated call; a promise where none is awaited | nothing. Neither fired nor was suppressed in the v0.9.0-v0.9.3 trees; landed trees are always green, so that is weak evidence |

## Broken on purpose, in a scratch copy

| break | red |
|---|---|
| gepa's gate built with the parent as a prior | the `gepa` straight leg: `offline run: gepa ended crashed` |
| `e_process_clears` drops its family factor | `test_race.py`: 97 of 400 equal walks stopped, over 0.15 |
| `declare_ended` ends a cycle whose producer is not silent | `test_reaper.py`: `declare_ended` answered True |
| a launch's cap never filed | `test_campaign_ceiling.py` |
| eight breaks of the money share | six red; "part never restated" and "fork drops part" pass, as they did at base |
| planted type errors, and planted refusals | mypy names both platforms' errors; `refusal-words` finds the same four as at base |

**Not covered, before or now:** a gate that takes on priors *after* it is built. The deleted fact passed over it, and the `gepa` leg's trace, bill and derived values do not move, since it races one arm a round.

## Census: the 40 dearest facts

Seconds with the fact's own setup, suite run in two halves. "Now" was read one edit before the tip. A session fixture is charged to the first fact asking for it (`line`: rows 1 and 2; `ran_24`: rows 3 and 6).

| # | fact | wall | cpu | waiting | now | guards | held above |
|---|---|---|---|---|---|---|---|
| 1 | `edges/test_fork.py::test_an_applied_scenario_forks_at_its_round_keeps_the_holdout_and_carries_its_criterion` | 3.52 | 3.49 | 0.00 | 2.53 | a fork keeps its holdout and criterion | none |
| 2 | `edges/test_measurement_archive.py::test_a_cell_banked_under_one_formula_reads_under_another_as_a_fresh_walk_would` | 3.43 | 3.40 | 0.00 | 2.46 | a banked cell re-graded under another formula reads as a fresh walk | none |
| 3 | `edges/test_admission_holds.py::test_a_relaunch_can_send_what_its_ceiling_and_its_account_have_left` | 2.73 | 2.69 | 0.00 | 1.93 | money: a relaunch holds only what ceiling and account leave | none |
| 4 | `edges/test_campaign_ceiling.py::test_a_launch_sweeps_no_ceiling_its_cycle_declared` | 2.42 | 2.39 | 0.00 | 0.95 | money: a declared cap survives a relaunch | none |
| 5 | `rules/test_race.py::test_equal_arms_read_after_every_block_stop_within_alpha_on_the_bound_and_past_epsilon_on_p_best` | 2.26 | 2.26 | 0.00 | 0.26 | false stops within alpha; its ε loop pinned only why the bound is offered | ε loop: no loss, deleted |
| 6 | `edges/test_account_spend.py::test_no_burst_of_sends_records_spend_past_its_ceiling` | 2.07 | 2.04 | 0.00 | 1.83 | money: concurrent sends never pass a ceiling | none |
| 7 | `edges/test_reaper.py::test_the_reaper_takes_a_producer_only_once_it_no_longer_holds_its_cycle` | 2.05 | 0.30 | 1.76 | 0.16 | a live producer is never ended, a dead one is | its real kill: `gate-lost` leg and the keyed-lock fact |
| 8 | `edges/test_closed_rounds.py::test_a_run_a_refusal_ended_files_nothing_once_it_returns` | 1.99 | 1.96 | 0.00 | 1.50 | a call outliving its run files late | none |
| 9 | `edges/test_admission_holds.py::test_of_two_set_limits_raises_the_second_reads_the_wallet_after_the_firsts_reserve` | 1.81 | 1.79 | 0.00 | 0.29 | money: two raises read one wallet | none |
| 10 | `edges/test_spend_outlives.py::test_deleting_a_spent_stub_fork_keeps_its_money_on_the_account_and_the_ceiling` | 1.68 | 1.63 | 0.00 | 0.14 | money: a deleted fork keeps its bill | none |
| 11 | `rules/test_money_admit.py::test_a_share_is_a_function_of_the_ceiling_and_the_parts` | 1.67 | 1.67 | 0.00 | 0.83 | money: a share is path-independent | none |
| 12 | `edges/test_measurement_log.py::test_each_campaign_scope_reads_and_a_deleted_campaigns_cells_are_served_ungraded` | 1.62 | 1.60 | 0.00 | 0.99 | a cell no campaign claims is served ungraded | none |
| 13 | `edges/test_ceiling_admission.py::test_forks_launched_side_by_side_hold_one_ceiling_between_them` | 1.41 | 1.38 | 0.00 | 0.49 | money: side-by-side forks hold one ceiling | none |
| 14 | `edges/test_admission_holds.py::test_a_budget_change_leaves_the_axis_it_did_not_touch_alone` | 1.36 | 1.34 | 0.00 | 0.38 | money: one axis moved leaves the other | none |
| 15 | `edges/test_wiring.py::test_a_moved_panel_is_banked_as_moved_while_the_measured_roster_stands` | 1.30 | 1.20 | 0.00 | 0.75 | a moved panel is filed as moved | none |
| 16 | `edges/test_optimizer_members.py::test_gepas_gate_pairs_no_prior` | 1.15 | 1.13 | 0.00 | gone | gepa's gate is built with no prior | `gepa` straight leg: deleted |
| 17 | `edges/test_admission_holds.py::test_a_raised_ceiling_divides_what_the_calls_out_leave_of_the_coupon` | 0.95 | 0.94 | 0.00 | 0.16 | money: a raise divides what calls out leave | none |
| 18 | `edges/test_launch_refusals.py::test_a_refused_bank_is_never_graded_and_the_same_bank_less_that_row_is` | 0.91 | 0.90 | 0.00 | 0.54 | a refused bank is never graded | none |
| 19 | `edges/test_mcp_door.py::test_the_mcp_door_over_http_serves_a_session_to_the_bearer_that_opened_it_alone` | 0.68 | 0.68 | 0.00 | 0.53 | trust: a session answers its own bearer alone | none |
| 20 | `edges/test_queued_grants.py::test_a_delegates_queued_launch_is_refused_once_its_grant_no_longer_holds_it` | 0.64 | 0.63 | 0.10 | 0.56 | trust: a revoked grant refuses its queued launch | none |
| 21 | `edges/test_landing.py::test_a_wipe_keeps_the_accounts_charges_coupon_and_own_dataset_byte_for_byte` | 0.63 | 0.62 | 0.00 | 0.34 | data: a wipe keeps accounts and charges | none |
| 22 | `edges/test_spend_outlives.py::test_a_reset_over_a_reshaped_ledger_drops_it_and_keeps_the_accounts_charges` | 0.60 | 0.59 | 0.00 | 0.34 | data: a reset keeps charges | none |
| 23 | `edges/test_command_log.py::test_a_command_whose_act_still_runs_reads_filed_and_a_retry_answers_that_act` | 0.54 | 0.54 | 0.00 | 0.20 | money: a retry never acts twice | none |
| 24 | `edges/test_host_coupon.py::test_every_paid_door_admits_its_declared_ceiling_and_holds_what_the_coupon_has_left` | 0.53 | 0.47 | 0.00 | 0.36 | money: each paid door holds its ceiling | none |
| 25 | `edges/test_account_spend.py::test_an_outer_whose_inner_sends_pass_its_ceiling_halts_at_it` | 0.52 | 0.50 | 0.00 | 0.29 | money: L4 halts at its ceiling | none |
| 26 | `edges/test_search_point.py::test_a_cell_is_keyed_by_what_its_session_loads_and_no_other_cells` | 0.50 | 0.50 | 0.00 | 0.55 | measurement: a cell's key is what its session loads | none |
| 27 | `edges/test_mint.py::test_an_inner_treeed_mint_moves_no_account_label` | 0.45 | 0.44 | 0.00 | 0.17 | an inner mint moves no account label | none |
| 28 | `edges/test_landing.py::test_a_mint_torn_before_its_manifest_goes_as_a_delete_takes_a_campaign_its_spend_banked` | 0.44 | 0.43 | 0.00 | 0.21 | data: a torn mint keeps its spend | none |
| 29 | `edges/test_rates_refresh.py::test_a_launch_prices_off_what_upstream_lists_and_leaves_no_refresh_running` | 0.44 | 0.43 | 0.00 | 0.32 | money: a launch prices off listed rates | none |
| 30 | `edges/test_api_perimeter.py::test_a_stranger_reaches_only_the_routes_mounted_public_by_method` | 0.42 | 0.43 | 0.00 | 0.61 | trust: only public routes answer a stranger | none |
| 31 | `edges/test_bearer_tokens.py::test_a_token_is_kept_as_its_hash_and_served_once_and_never_outranks_its_account` | 0.38 | 0.38 | 0.00 | 0.39 | trust: a token is kept as its hash | none |
| 32 | `edges/test_exhibit.py::test_a_followers_exhibit_reads_the_exhibit_and_nothing_else_of_the_host` | 0.37 | 0.36 | 0.00 | 0.20 | trust: a follower reads the exhibit alone | none |
| 33 | `edges/test_send_bound.py::test_a_cell_cancelled_mid_episode_reserves_its_bound_and_holds_only_what_is_out` | 0.37 | 0.37 | 0.00 | 0.06 | money: a cancelled cell keeps its bound | none |
| 34 | `edges/test_n8n_cell.py::test_an_n8n_harness_that_answered_nothing_is_a_hole_never_a_wrong_answer` | 0.36 | 0.35 | 0.00 | 0.19 | measurement: no answer is a hole, not a miss | none |
| 35 | `edges/test_bearer_tokens.py::test_a_bearer_reads_as_its_account_and_commands_only_within_its_scopes` | 0.34 | 0.34 | 0.00 | 0.33 | trust: a bearer acts within its scopes | none |
| 36 | `edges/test_landing.py::test_a_root_another_key_wrote_is_refused_on_run_data_that_does_not_load_and_a_dry_run_writes_nothing` | 0.32 | 0.32 | 0.00 | 0.37 | data: a foreign root is refused, a dry run writes nothing | none |
| 37 | `edges/test_measurement_archive.py::test_a_deleted_campaigns_cells_stay_the_memory_of_the_next_campaign_on_its_dataset` | 0.30 | 0.29 | 0.00 | 0.28 | measurement: deleted campaigns' cells stay in memory | none |
| 38 | `edges/test_priceless_bound.py::test_a_cycles_row_says_the_bound_its_priceless_bills_hold_never_a_bare_bill` | 0.30 | 0.28 | 0.00 | 0.17 | money: a priceless bill is said as its bound | none |
| 39 | `edges/test_exhibit.py::test_a_follower_reads_the_hosts_exhibit_and_acts_on_none_of_it` | 0.30 | 0.30 | 0.00 | 0.19 | trust: a follower acts on nothing | none |
| 40 | `edges/test_landing.py::test_a_file_no_row_names_refuses_a_landing_and_a_reset_moves_it_but_beside_a_survivor` | 0.30 | 0.30 | 0.00 | 0.16 | data: an unnamed file refuses a landing | none |

All 168 facts: 50.1 s → 29.0 s.

| fixture at base | built | wall | cpu | waiting |
|---|---|---|---|---|
| `session:line` | 2 | 4.71 | 4.67 | 0.00 |
| `session:ran_24` | 2 | 2.76 | 2.74 | 0.00 |
| `session:cold_start` | 2 | 2.10 | 2.07 | 0.00 |
| `module:refused_mid_walk` | 1 | 1.99 | 1.96 | 0.00 |
| `function:unread` | 2 | 0.46 | 0.46 | 0.00 |
| `function:exhibit` | 2 | 0.46 | 0.46 | 0.00 |
| `function:spent_campaign` | 2 | 0.38 | 0.38 | 0.00 |
| `function:full_box` | 1 | 0.31 | 0.31 | 0.00 |
| `function:declared_launch` | 4 | 0.26 | 0.26 | 0.00 |
| `function:filed_cycle` | 1 | 0.24 | 0.24 | 0.00 |
| `function:minted_root` | 3 | 0.18 | 0.18 | 0.00 |
| `function:offline` | 54 | 0.16 | 0.16 | 0.00 |

## Causes in `promptpotter/`, not edited

- `application/optimizer_manifest.py:1246` `select_optimizer`: 178 calls take 14.1 of the suite's 78.8 profiled s. Within it `shared/strict_model.py:24` `model_json_schema` is rebuilt 9,788 times (11.1 s). Keeping each knob model's schema once would mend it.
- `application/pipeline_resolve.py:377` `laid_config` and `application/datasets/authored.py:187` `selected_config`: 127 calls, 7.6 profiled s.
- `optimizer-plugin`: 11 of its 20 s build the example's leg and 4.6 s run its journeys; both are `rt-legs`' files.
- `ts-types` (3.3 s of engine-host): FastAPI builds the whole OpenAPI document.

## Rows closed

- `gate-readings.md`, "A child's cold import is 9 % of the suite's wall": the dead-run children are gone. One dspy child is left, started beside the first facts.

## Rows to file

1. **CI checks mypy cold on every run** (R30). `.gate_cache/mypy` is no store `declared_extras.py::ci_restated` lists. The mend is one more cached path in `ci.yml`'s `check` job, skipped on main, and that path in `kept`. **Re-test:** a branch's `mypy` on CI under 10 s.
2. **An unqueued `eslint` never warms the next one** (R30): `web_tools.py::eslint` lints on a copy of `.eslintcache` and drops it, so `gate.py --only eslint` twice reads 19.1 and 18.9 s. **Re-test:** the second under 3 s.
3. **`common.md`'s `--against /tmp/hb`** needs a commit.

## Symptoms

- `surface-ledger --check` in a branch that edits the counting code recounts the merge-base with the old script: 15.8 s cold here.

