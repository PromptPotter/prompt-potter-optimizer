# N7 design: one fold of a cycle, the rest views (tree `935d07f6f`)
Every count is my own `git grep`, `wc -l` or AST span on that tree. `[U]` = unverified. Forks: `n7-forks.md`.
## 0. The finding
- **Step a has landed.** `campaign_store/ledger_scan.py`, `llm/money_fold.py` and the `campaign_store/` package do
  not exist. `projections/live_dashboard.py` is 38 lines. `Line` and the scopes are in `domain/cycle_line.py` (139).
- **Step b has landed in shape.** `CycleState` composes one `Narration` (`Narration()` is 1) and one `DashboardFold`,
  and `index.json`, the round files, `dashboard.json`, the audit, the chat and the ray read it.
- **What stands: 6 defs (69 lines) to delete and 59 holder lines to re-point**, not the map's 839:
  1. `views/readout.py::ReadoutProjection` feeds a second `CycleState`, a deep copy (`read_model.py::chain_state`).
  2. Inside the one fold `RoundEnteredRecord` is handled at three places and four cursors hold the round.
  3. Three folds of a cycle's ledger live outside `domain`, and two of them parse the ledger a second time.
- **The map's sizes are relocation targets.** `cycle_state.py` (1,359, map ≈520) is the one fold and its parts
  (602 def lines), 18 small folds and `then` functions (187), the wall clock (175), imports (114), and 27 `Line`
  constants with comments (281). No collapse reaches ≈520, and this note moves nothing (fork 2). The same holds
  for `read_model.py` 1,122 (≈700: `Projection` and `Projecting` 58 would only move), `campaign_store.py` 819
  (≈560: `CampaignStore` is 677 of CRUD and reads, no fold), and `money_fold.py` 371 + `spend_rollup.py` 407 (≈430:
  `MoneyFold` already banks the one `SpendRollup`; the second file is its models).
- **Stale:** of `endstate-map.md`'s N7 rows, three stand in the debt doc: `code-debt-cleanup.md:738`, which A
  closes; `:120` (walks re-scanned), which is N8's pass reads `[U]`; and `:199` (cold dashboard read), a recon.

## 1. What goes, by def (span; grep count today)
| Old code | Lines | Chain |
|---|---|---|
| `read_model.py::chain_state` 4; `ReadoutProjection._cycle`, its own fold fed at `readout.py:243-245` (15 lines) | 19 | A |
| Three more round cursors: `CycleState._audited` (3 lines); `Narration.round` and `._entered` (`self.round` 8) with the entry at `narration.py:198`; `DashboardFold._live` and `._entries` (11) with `.feed`'s entry test | 29 | B |
| `Narration._closes`, held again beside `StandingRounds.rounds` (5); `DashboardFold`'s own fold of the formula (3) | 8 | B |
| `infrastructure/holders.py::_HoldFold` 17, `::_CycleHold` 5, its `LedgerIndex.readers` line | 23 | C |
| `infrastructure/run_state.py::_Progress` 25; `read_model.py::_Clock` 15, `::ledger_clock` 3; `LedgerIndex.land`'s `LineIndex` loop (`read_model.py:582-587`) 6 | 49 | C |

- Total 128 (A 19, B 37, C 72): 69 in six defs that reach 0, 59 re-pointed. Net about −60 `[U]`. J adds ≈45 to scripts.
- **Stays, named** (second holders I read and do not collapse):
- `DashboardFold._sticky_llm_calls` beside `CycleState._calls`: a rewound entry and a fork empty `_calls`, not it.
- `CycleState._cells` beside `Narration._Announced.rows`: one keeps a stale cell (`_walked_cell`), the other drops
  it (`_shown_stale`), so a merge needs a rule `[U]`. `DashboardFold._samples`: this launch's live round alone.
- The six `LastOf` screens and `read_model.py::{_MINT,_first_mint}` (a fork's start needs its mint first);
  `::LineIndex` (command log, ruler store); the fold-snapshot cache (`::_snapshot` and 3 more, 29 lines).

## 2. One judge link, then three chains
**J, n7-judge (Sonnet, 1 link, scripts only). BASE: now.**
- `BehaviourTrace.write` also writes `served.json` beside `trace.json`: per cycle, every own round's audit
  (`read_model.py::round_audits`), `CycleState.chat` and both `CycleState.ray` tails. `derived_files` reads it and
  `export.json` as two more files. The tree that ran the leg writes it: a judge folding the base home's ledger
  compares today's fold with itself. A ray row is written as a dict (`at_offset`, `ts`, `heard`, `row`), so
  `_addressed` and `_UNSHARED_KEYS` apply (`heard` joins them); `Said.key`'s offset suffix is read as an address.
- Done when two runs of one tree read `derived UNMOVED` on every leg, and
  `git grep -nE "served\.json|export\.json" -- scripts/offline_run.py | wc -l` ≥ 3 [0].
- Owns `offline_run.py::{derived_files,_UNSHARED_KEYS,BehaviourTrace.write}`; its callers are leg bodies (lines
  834, 1011), not b6-pool's `::{run_child,child_env,run_child_leg}`. Data: none.

**A, n7-views (Opus, 2 links). BASE: J's landing.** A projection reads the line it was fed.
1. *A line's outputs ride its queue entry.* `CycleState.feed` sets `told: LineSaid(said, restated)`.
   `LedgerIndex._feed` puts it in the queue tuple, and the drain stamps it on a `Positioned` projection beside
   `at_offset` (`read_model.py:623`). Done when `git grep -n LineSaid -- promptpotter | wc -l` ≥ 4 [0].
2. *The readout is a view.* It reads `self.told`, and its other reads go through `LedgerIndex.live(CycleState)`.
   `chain_state` goes and the debt row at `:738` is deleted. Done when
   `git grep -nE "CycleState\(\)|chain_state\(" -- promptpotter | wc -l` is 0 [3].
   `[U]`: whether its other reads (`standing.rounds`, `.series`, `narration.{state,announced,label,fold}`) differ
   when one append carries several records. If `readout.log` moves, stop the link and report the read.
- Owns `read_model.py::{LedgerIndex.land,LedgerIndex._feed,_Feeder.line,Positioned,Projection,chain_state}`, `views/readout.py`,
  `CycleState.feed`'s five `said` lines (`:533-541`). Data: none. Sizes: `readout.py` ≤ 655 [662], `read_model.py` ≤ 1,135 [1,122].

**B, n7-round (Opus, 3 links). BASE: J's landing, beside A.** A round is entered once and held once.
1. *One cursor.* `CycleState._enter` is the one entry and calls `Narration.enter`.
   - The audit reads `live`, and round 0 before the first entry, as today. Forks 3 and 4 decide two behaviours here.
   - `DashboardFold` stores no round. `feed` is handed `live` per line and loses `entries`; `composed` writes
     `round`. A fork's mint enters its cut before the first wiring, so the unwired buffer keeps each record with
     the `live` it arrived under. `[U]`: today the buffer replays under round 0. If `dashboard.json` moves on a
     check-in or fork leg, stop the link and report it.
   - Done when `git grep -n "_audited" -- promptpotter/domain/cycle_state.py | wc -l` is 0 [3],
     `git grep -nE "self\._(live|entries)\b" -- promptpotter/domain/dashboard_fold.py | wc -l` is 0 [11] and
     `git grep -n "RoundEnteredRecord()" -- promptpotter/domain/narration.py | wc -l` is 0 [1].
2. *One holder of the closes.* `Narration.read` takes the standing closes as an argument, as `.composed` takes
   `rounds`; `restates` and `_lead` read it. Done when `git grep -n "_closes" -- promptpotter/domain/narration.py | wc -l` is 0 [5].
3. *One formula.* `DashboardFold.composed` takes `CycleState.formula`. `_LAUNCHED` leaves the formula alone at a
   re-wiring and a fork deep-copies both, so they agree. Done when
   `git grep -n "composite_fitness_formula =" -- promptpotter/domain/dashboard_fold.py | wc -l` is 0 [1].
- Owns `domain/{narration,dashboard_fold}.py` and `cycle_state.py::CycleState` except `feed`'s five `said` lines.
  Shared with A: `CycleState.feed`; `Narration.restates` keeps its name and meaning, since A carries its answer.
- Sizes `[U]`: `cycle_state.py` ≤ 1,355 [1,359], `narration.py` ≤ 470 [477], `dashboard_fold.py` ≤ 660 [669]. Data:
  none on disk; under fork 3, link 1 moves `served.json`'s audit on a fork leg, named in the commit.

**C, n7-outside (Sonnet, 2 links).** No fold of a cycle's ledger lives outside `domain`.
1. *The claim is the one holds fold's.* **BASE: now.** `cycle_state.py::_HoldsFold` takes `RunPhaseRecord` too,
   `CycleHolds` gains `declared`, and `holders.py::{claim_on,holder_of}` read `CYCLE_HOLDS`.
   Done when `git grep -nE "_HoldFold|_CycleHold" -- promptpotter | wc -l` is 0 [8].
2. *Liveness and the ledger's clock are record folds.* **BASE: A's landing** (`land` is A's). Both land in
   `cycle_state.py` (+≈35), so the ledger is parsed once. `_Feeder.line` stamps `at_offset` on every line before it
   picks a model, so an untaken line keeps the last clock. Done when `land` holds no `LineIndex` loop and
   `git grep -nE "LineIndex\.of\(CycleLayout|_Progress\b" -- promptpotter | wc -l` is 0 [2]. Drop it if fork 2 forbids growth.
- Owns `infrastructure/{holders,run_state}.py`, `cycle_state.py::{_HoldsFold,CycleHolds,CYCLE_HOLDS}`, `read_model.py::{_Clock,ledger_clock,Moment}`
  and the two new folds. Data: none; `holders.py` reads `job` files, a SURVIVOR row, and writes none.
- **Against batch 6:** no batch-6 brief owns a file of A, B or C (grep of `b5-node`, `b5-refusal2`, `b6-*`,
  `seat-design`, `launch-design`). b6-seat's links 1 and 4 are RUN wipes that move derived files, so each N7 chain
  proves against a home built at its BASE and again after its rebase. `[U]`: b6-pool's workers and `LedgerIndex._registry`.

## 3. The data line, and W
- **No wipe, no re-key, no SURVIVOR reshape** (`data_root.py:276-380`): no link changes a record class or a file's model.
- **The fold-snapshot cache drops by itself.** `read_model.py::_fold_code` hashes every `domain/*.py` into the
  pickle's name, so B and C orphan the old pickles (`data_root.py:328`, `Fate.CACHE`). The mechanism stays.
- **Nothing in N7 waits for W:** no link drops a field of `RoundClosedRecord` or `CycleFinalRecord` (those are W's).
  W edits `cycle_state.py` ("the one reader", BACKBONE § 4 row W), so W's BASE is B's landing.

## 4. What the derived-file comparison proves
- **It proves:** for every cycle of each traced leg's campaign, the final `index.json`, `dashboard.json`, `rounds/*.json`
  and `readout.log` hold the same content under canonical ids (`Canon`), each offset read as its record (`_addressed`).
- **It does not cover** bytes (`stable_hash` sorts keys); the 14 keys of `_UNSHARED_KEYS`; the readout's line order
  and the word order in a line (`_prose` sorts both); intermediate writes (`dashboard.json` at each close, a round
  file at a re-close); `export.json` and every served read (audit, chat, ray, live frames) until J lands; a leg with
  no trace or no base; an L4 inner sandbox's cycles `[U]`; and code the offline world never runs.
- **It is opt-in:** `gate.py --against base --derived`, each brief's closing check, on a home built at its BASE.
