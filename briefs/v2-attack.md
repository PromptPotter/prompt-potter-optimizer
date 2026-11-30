# SEQUENCE-attack: where the sequence breaks (adversary, read-only, 2026-11-30)

Tree `238b538e1`, measured with `git grep` and Read; scripts in `.claude/jobs/2f9e3f92/tmp/w/adv/`. **(m)** measured,
**[U]** not verified. **Verdict: wave 1 does not stand as written.** Four of six chains hit their own stop or another
chain's file (A, R, Kt, Kl); M hits a stop on one verb; O breaks the treatment fingerprint unless it owns two more
files (attack 10). A corrected wave 1 is § 3: five chains and one sweep.

## 1. Attacks, ranked by cost if missed

| # | Attack (m) | Cost if missed | Fix |
|---|---|---|---|
| 1 | **A1 cannot remove the downcast without a store field or other chains' files.** `RunScope.account` is bound to a `Stores` at `runner/entry.py:206` (R's file) and `admission.py:279,320` (no chain's). `account_stores()` readers need stores, not an asker: `wallet.py:289-299` (`api_keys`, `read_coupon`), `backend.py:256`, `judges/call.py:36` (`judge_reuse`), `send_pacing.py:545` (`.tenant_id`), `scripts/offline_world.py:461`, 16 `scoped(account=…)` sites in tests. An `Account(asker, root, inside)` serves none of them, so A1 trips "`Account` needs a store field" or builds stores per send in `wallet.py` (a second minter of the bag). | Chain A stops, or lands a second door into `Stores`; R and A conflict on `entry.py` | A1 lands `Account`, its opener and `Stores.account` only. The handle and both downcasts go where Money's and the keys' files open from `Account` (A4). |
| 2 | **A1b is a sweep that A4 repeats.** 131 sites in 53 files (m); 41 of the 53 are in A4's 82 `Stores` files (m). `stores.tenant_id` → `stores.account.asker.tenant_id` is a longer spelling of the same bag read; nothing between A1 and A4 needs the five fields gone. `shared_root` and `tenant_id` are already forwarding properties (`stores.py:70-76`), so "no forwarding property stands in between" is not a new state to avoid. A1b also shares 25 files with K1b (m). | 41 files edited twice; a wave close that changes no structure | Drop A1b. A4 re-points each reader once, to the piece it then holds. |
| 3 | **R2's real set is 20 files, not 11, and its premise is false today.** `session.state.scoring` has 62 reads in 20 files (m): `bench/node_context.py` ×6 is O's, `views/readout.py` is Kl's, and `bench/{cycle,difficulty,held_out,line}.py`, `runner/{round,measure}.py`, `inner/spawn.py`, `mask/load.py`, `evidence/ab_replay.py`, `sample_measurement.py` are nobody's. The done-when greps the class name only, so a renamed holder passes. `RoundFileProjection` holds the `state` object and reads the scorer at each close (`closed_rounds.py:137,159`): an alias that relies on mutation. The scorer has three writers (`open_cycle.py:84`, `scoring_scope.py:98`, `origin.py:179`, a re-seat after the scoring lock). `origin.py:178` does `replace(session, …)` and relies on the shared mutable `state` so every older `Session` copy sees the new scorer. On a frozen field, a copy held across the lock grades with the unlocked scorer, silently (which copies are held there: `[U]`). `filed_basis` (`walk.py:173-175`) is an identity check per scored cell. | A stale-scorer bug no leg names; O/R/Kl conflicts | R2 leaves wave 1. Decide the holder first: the scorer as a derived property of `(resolution, drawn)`, `filed_basis` as a fold clause. Run it as the head of wave 2's R chain, after O1, with the 20 files listed. |
| 4 | **K1a hits its own stop three times.** Codes raised with two statuses (m): `campaign_roster_unreadable` 409 `session.py:143` / 422 `measurement_log.py:297`; `data_root_unlanded` 409 `landing.py:533` / 503 `deps.py:42`; `host_bearer_refused` 400 `account.py:661` / 401 `accounts.py:246`. 119 distinct codes by the done-when's regex, not 121 (m). 16 codes are raised at 57 sites (m), each with its own f-string (wordings not compared, `[U]`), and 28 `next_acts=` sites: "one row holds the Said words" makes K1b a template conversion, not a mechanical sweep. | Kt stops mid-wave on three user-visible choices | Decide the three statuses before launch. A row is `(code, status, acts)`; the words stay at the raising site. K1b is then mechanical. |
| 5 | **K2's wiring is against the import order, and its scope converts code later links delete.** `data_root.py` imports 12 store modules and ranks above them (`gate.py::_LADDER`); no store imports it (m). "A `Kind` carries its handle" makes each store import `data_root`: a cycle per store (`type_cycles`/`deferred_imports` rise, a stop). A `Kind` is a glob over a scope, not a path. Lock, fsync-by-path and tail-cut are already one function (`io.py::append_line`; `append_jsonl` is "THE appender"), so `Log` adds a class around it for the seven leaf appenders. Shapes that differ (m): conditional append under the lock (`command_log.py:445`, `measurement_archive.py:432`; the done-when grep does not see `appending(`), append-then-index (`ledger.py:45`, `read_model.py:572`), a path per call (`visit_records`, archive shards), raw text (`readout.py:238`), per-row durable (`wallet_store.py:189`, deferred to M2, so `Log` is re-opened there). `user_store` consent, the grants audit and `command_log` are reshaped again by A6, A7, K4. | A red `surface-ledger`; +code with no deletion; `Log` reshaped at M2 | `Log[R]` only for the folded logs (`CycleEventLog`, `CommandLog`, `ChargeBook`), built with conditional append and per-row durable from the start. No `data_root.py` handle. Leaf appenders keep `append_jsonl`. Merge with M1 (§ 3). |
| 6 | **The O chain voids banked origins in four waves.** C12 re-keys `treatment:*` at every O link; § 3 spreads O1–O7 over waves 1–4. The design's own fork 1 says "land the chain together so banked origins are voided once". Each re-key re-buys origins (the spend axis, unpriced in the plan). | 4–5 paid origin re-buys instead of 1–2 | O1 lands in wave 1 (R3 needs `node_context.py` after it); O2–O7 stack on one branch and land once. |
| 7 | **C13 and "Decided here" wipe survivors.** The loaded rule: "a survivor is migrated, never wiped": user, API keys, install config, bulletins, **job files** ("the daily quota counts them"). H1 wipes every job file and refills the quota; H7 wipes `bulletins.json`; A6+A7 wipe users, tokens, grants. In code: `job`, `live-jobs index`, `user`, `consent trail`, `grants` are `_SURVIVOR` rows (`data_root.py:291,329,330,375,377`); `charges` and `grant` are run data (`:372,378`), so M4's wipe is allowed. C13 cites a "rule 2026-11-30": `git grep` over `docs/` and the `CLAUDE.md` files finds none. One side is stale. | A live-box wipe the standing rule forbids | The operator names the stale side before wave 3. H1's and H7's wipes become forks, not "decided here". |
| 8 | **M4 is three links; its smallest part gates the riskiest edge.** H4 needs only "`HeldBudget` readable by job id from the book" (C1's text; `design-money.md` has no M4 row to check it against, `[U]`). M4 also merges the tree and renames every line, and waits on H1 for `holder_of`. | The H4 → R6 edge sits a wave later than it must | Split: **M4a** `Held` carries the admission's grant (after M3, no rename, no H1). H4 then follows H3 + M4a, and W (H4 → R6) moves from wave 5 to wave 4. **M4b** (tree, rename) shares M6's wipe. |
| 9 | **M1's verb list has a verb with no line and misses a writer.** `ChargeLine = Hold \| Bill \| Release \| Lapse \| Refund` (`money.py:169`); `grant` is `grant.json` (`wallet_store.py:44`), so a `grant` verb is "a new line shape", M1's stop. `Lapse` has two sites (`spend_book.py:777,790`) and no listed verb. `holds.py:118` writes a `Hold` to the cycle ledger through `campaigns.append`, outside the done-when. `settle` reuses the `Bill`s it appended for the cycle ledger (`spend_book.py:781`), so the verb must return them, a return M6 deletes. | M stops on `grant`; a seventh writer survives the grep | Verbs: `hold`, `restate`, `settle`, `release`, `lapse`, `refund`. Name `holds.py:118` as M6's. |
| 10 | **O1's done-when forces an import up the ladder.** `turns.py:317` calls `next_block` on the raceless path; `turns.py` ranks A4, `optimizers/` A8. Calling `send_rows` there raises `ladder_edges` (a stop). `send_rows` always returns `order` (`row_policy.py:182`); `Walk.rank` on an unchanged order is a no-op only if `Turn.moved` stays false `[U]`, the design's own `[U]`. **And the fingerprint breaks:** `optimizers/__init__.py::member_package_dir` takes `type(member).__module__`; for a class in the top-level `optimizers/race.py` the package is `race`, not a built-in, so it returns the whole `promptpotter/` directory, which `offline_run.py::unrun` then walks (`:2196`). Every file in the package enters capo's, gepa's and potter's treatment key. Neither file is in O1's list; the design leaves `member_package_dir` to O6. | O stops, a ladder edge, or every commit anywhere re-keys three treatments | The raceless path keeps an inline all-rows `Decision`. Assert `Turn.moved` false on capo and gepa legs. O1 owns `optimizers/__init__.py` and `unrun`: a toolkit class resolves to its own file. |

## 2. Each wave-1 premise

- **K2: not one shape.** Lock, fsync and tail are one function already; row adapter, conditional append, index landing, path-per-call and raw text are five shapes. `Log` fits three logs, not nine.
- **A1: `Root.open` cannot be the only minter in wave 1.** `sandbox_store` (`stores.py:171`) builds a child at another `projects_root`; without `Account.descend` (A3) the child `Account` is minted in `stores.py` too. `root.py` returning `Account` while `account.py` holds a `Root` is a module cycle: put the opener in `account.py`. `build_stores` has 9 package callers and 30+ in tests and scripts; keep its signature.
- **O1: one skeleton, three tests.** Legitimate switch: `test` (`paired_t` ↔ `p_best` is the existing capo-pobb ablation). Not switches: `against` (fixed by `test`), `beats_bar` (needs gepa's proposer to bank the bar). The three differ in where `Replay.decide` files (gepa in `cut` for every arm, capo in `ruling`, PoBB in `judge`), priors and top-up (PoBB only), lock-in (paired-t only), `n_priors` (three definitions), `sees`/`reads`/knobs. Keep each filing site and iteration order. RNG: PoBB seeds by `len(cells)` (`pobb.py:87`), class-free; `BenchReplay.rng` seeds by instance name. Draws survive if node names do.
- **R1: holds.** The done-when's regex finds 12 sites in 6 files, all in R's list (m); the design's "21 sites, 9 files" is not reproduced. `holds.py:493` takes `resumed_from_round` as a parameter and need not change. About 9 sit in code R5–R7 delete (`open_cycle.py:232-362`, `entry.py:166,296`).
- **R2: fails** (attack 3).
- **M1: one book, yes.** All 10 sites write `stores.charges`; see attack 9.
- **K1a: one table, three status collisions** (attack 4). C14 names four foreign files for K1b; measured six (`holds.py`, `landing.py` too).

## 3. Corrected wave 1 (5 chains, one sweep)

| Chain | Link | Files | Done when | Changed from the plan |
|---|---|---|---|---|
| L | **K2′ → M1′**: `Log[R]` for the folded logs, then `ChargeBook`'s verbs on it | `store/log.py`, `ledger.py`, `command_log.py`, `read_model.py`, `wallet_store.py`, `jobs/holds.py`, `llm/spend_book.py`, `maintenance/landing.py` | `append_line\(` outside `store/{io,log}.py` = 1 (`readout.py`); `(charges\|book)\.append\(` in `application/ infrastructure/` = 0 | K2 and M1 merged (C15 goes; M2 no longer re-opens `Log`). Pinned signatures: `CycleEventLog.open` (8 caller files, R's three among them), `CommandLog(account, jobs_dir)` and `ChargeBook(account)` (`stores.py:135,161` is A's; `install_spend.py:82`). Also done when `appending\(` outside `store/{io,log}.py` = 1 (`measurement_archive.py`) and `append_jsonl\(` in `ledger.py`, `read_model.py` = 0. No `data_root.py`. |
| A | **A1′**: `Account`, opened in `store/account.py`; `Stores.account` | `store/account.py`, `store/stores.py` | `Account\(` constructed in one function; `Stores` built with it | `RunScope`, `wallet.py`, `docker_host.py`, `run_handles.py`, `root.py` untouched. No A1b. |
| O | **O1** | as planned, plus `optimizers/__init__.py`, `scripts/offline_run.py::unrun` | as planned, plus `Turn.moved` false on capo/gepa and `unrun` listing no file outside `optimizers/` | raceless path inline; filing sites kept; the fingerprint resolves a toolkit class to its file |
| R | **R1** only | `session.py`, `open_cycle.py`, `cycle_state.py`, `bench/resume.py`, `runner/{entry,loop}.py`, `scoring/walk.py` | `state\.(resumed_from_round\|human_intervened)\|def _next_round` = 0 | R2 moves to wave 2's head |
| Kt | **K1a′** | as planned | as planned | three statuses decided first; rows hold no words |
| close | **K1b** | 61 files | as planned | alone; no A1b after it |

Pairwise `comm -12` of the five lists: all ten empty (m). Forced callers are held off by the pinned signatures, not measured beyond them `[U]`. Tests: L touches `test_spend.py`, `factories.py`, `test_identity.py`, `test_security.py`; O and R touch `test_archive.py`, `test_scoring.py`. A1′ touches no test binding. **What could join wave 1** (the count is open): **M2** as chain L's third link (`money_fold.py`, `money_admission.py`, `served_dashboard.py` are in no wave-1 list) and **A2** behind A1′ (`domain/job.py`, `wiring.py`, `application/account.py`, `deps.py`, CLI commands; none listed above). Both intersects are by file name only `[U]`; A2 raises `Root(` sites that `scripts/offline_run.py` holds ×19. **H1 cannot join:** it waits on M3 emptying `jobs/`. Wave 2 then opens with R2 → R3 → R4, M2 → M3 → **M4a**, A2 → A3, O2…O7 on one branch.

## 4. Cycling (a later link re-touching an earlier one)

| Pair | Second touch real? | Fix |
|---|---|---|
| A1b → A4 | yes, 41 files | drop A1b |
| K2 `Log` → M2 `ChargeBook` on it | yes | merged in chain L |
| K2 leaf appenders → A6, A7, K4 | yes, 3 stores | K2′ leaves them |
| K1b → K6 | 6 shared files, different lines | none needed |
| R1 → R5/R6/R7 | ~9 sites edited, then deleted | accept (R1 is small), or run R1 inside R5 `[U]` |
| R4 frozen `Cycle` → R7 | `cycle.session = await onto_fork` (`entry.py:222`) must go for R4 and is R7's code, four waves later | R4's brief names how a fork re-creates the view `[U]` |
| O1–O3, O5 kind files → O7 names | yes, by design, to keep `decisions` UNMOVED per link | accept; one landing (attack 6) |
| files owned by ≥ 4 links | `runner/entry.py` (R1, R5, H4, R6, R7), `open_cycle.py` (R1, R2, R5, R7, R8), `maintenance/landing.py` (M1, K1b, H1, M4, E1), `holders.py` (H1, H2, H3, H6) | re-run the intersect per wave, as § 3 of the plan says |

## 5. Order of the hard links

- **M3 (4):** unchanged. It deletes `holds.py` (981); chain L's verbs in that file are edited once, then moved.
- **R4 (5):** O1 → R3 "fewer members" is weak; R4 really needs R2's holder decision. R4 runs beside O2/O3, whose members reach slices through `NodeContext` (`SliceMap.put/seat` go): re-run the intersect `[U]`.
- **O5, O6 (4):** inside the single O landing; no cheaper order found.
- **R6 (4), H4:** one wave earlier with M4a (attack 8). R6's "an inline run opens its ports twice" is a decided performance cost; time it in R6's brief, not after.
- **H6 (4):** last is right. Regraded 5 → 4 by the integrator, like K7 5 → 3, H1 and H4 4 → 3, K3 4 → 3: "after earlier waves" is asserted, not measured.

## 6. The end: still off the spine after wave 6

- **Environment read inside:** 26 direct reads in 15 files (m). E1 owns 6 files; `llm/pricing.py` ×3, `connectors/harbor.py` ×3, `outbound.py` ×2 (`home_from_env()` inside an appender, `:82`), `visit_records.py`, `model_catalogue.py`, `capabilities.py`, `docker_host.py`, `health.py` are outside it. `settings.X` is read at 53 sites in 29 files (m), a module global no link touches.
- **Carriers of in-flight state:** `RunScope` (11 fields, one ContextVar) has no link. `LaunchSpan.held` + `lay_budget` are kept by C11. "Launch carrier types 15 → 3" leaves three `[U]`.
- **Two writers:** the budget is a `StandingBudgetRecord` on the cycle ledger (`holds.py:296,298,489`) and a `Held` on the book; M6 names the `Bill` copy only `[U]`.
- **Against SPINE as written, by decision:** three account files, not one log (C9); `Priced` a field, not a line; the API admits money before the worker picks up.
- **A surface decides:** K5's done-when is `[U]` in its own design.
The plan reaches "one appender, one account, one book, one worker entry". It does not reach "nothing inside reads the environment" or "no carrier".

## 7. The falsifier's gaps (the fact no leg or named test holds)

| Link | Missing fact |
|---|---|
| L (K2′, M1′) | a `Hold` and a `Refund` are fsynced before return, a `Bill` is not; `settle` lands bills and close in one locked write; a duplicate key refuses inside the write (409 `idempotency_key_acting`) under two writers |
| A1′, A3 | an L4 sandbox's sends draw the owner's book and keys, not the sandbox's (`l4` leg checks decisions, not file placement `[U]`) |
| R2 | every `Session` copy grades with the locked scorer after `origin.py:178` |
| M2, M3 | refusal order and each 409/422 status per door; the free tier's refusal; `launch_room_gone` under contention |
| C5 (M3, H1) | a hold whose job is not yet in `live` (crash between the fsynced hold and the job's registration) reads released and over-admits; the legs are single-process |
| H1 | the daily launch quota before and after the wipe |
| H3, H6 | a lock or lease after a kill -9: the next launch on that cycle is admitted once, not zero or two times |
| H4, R6 | a spawned worker's budget equals the admission's `HeldBudget`; the REST spawn and the queued promotion are exercised by no offline leg `[U]`, so five-door parity rests on two doors |
| R5 | a resume after `--from N` enters the same round the fold names (`rebased/` covers the round, not the spend position `[U]`) |
| O1 | `Turn.moved` false under an always-present `order`; which files potter's treatment key covers once its race sits in the toolkit |
| H7 | whether `bulletins.json` is a survivor row `[U]` |

## 8. The measure

- **Falls without structure changing:** `append_jsonl\(` 14/12 → 1 by wrapping; `SessionState` → 0 by a rename; `stores.(five)` → 0 by a longer spelling.
- **Never reaches its target:** `(charges|book)\.append\(` 11/4 counts `domain/dashboard_rows.py:374`, a list append.
- **Hides the main debt:** `\bStores\b` 522/82 stays flat for five waves, then drops in the last link.
- **Moves the wrong way in wave 1:** classes rise (`Log`, `Account`, `Race`, the table); `errors.py` grows by ≥ 119 rows; "≈ −100" is `[U]` and likely positive.
- **"Recipe sites" is asserted**, not counted by a command.
- **Add per wave:** `complexity_ledger.py` rows (real values), files touched by ≥ 2 links of the wave, and the count of `[U]` done-whens closed.

## 9. Forks and decisions

- **Fork 1 is not a fork under the standing rule** (attack 7): a survivor reshape ships a migration.
- **Fork 2** understates: K4, M4+M6 and H1 are three wipes of account-adjacent data; with M4b sharing M6's wipe and K4 beside it, name one wipe per wave.
- **Forks 3, 4, 5** are real.
- **Missing forks:** the three statuses (K1a); the scorer's holder (R2); the count of treatment re-keys and what re-buying origins costs (O); H1's quota refill; H7's bulletin wipe.
- **"Decided here" against his principles:** `Race` exposes `against` and row knobs paired-t and gate never vary (a switch with one value); "an inline run opens its ports twice" trades performance for order; `LaunchSpan.held` kept (C11) is a carrier SPINE § 2 names as the defect; K2's `Log` over leaf appenders is a helper beside the mechanism.
