# h16b: the holdout r16b meets: a send the settled spend has room for is never refused on others' holds, no bill passes its hold, a replayed L4 outer cell files its part, and a steered fork's resume refuses a real drift

## House rules
**Model: Sonnet** (every link is decided below; no link needs design a runner must invent). **Trialled by the planner
at base:** link 1's rule (as a script over 65 stored books), link 2's refusal (as an act in a copy of
`forked-origins`), link 3's leg (its numbers read through the capped fact's form), link 4's leg (its counts read by a
script). **Not trialled:** both falsifiers (link 1's scaled hold, link 2's `return plan`), link 2 as its own leg, its
fork through the `fork_cycle` door and its restored resume, link 3's new fact (clause (d) and the lag-40 twin
included), link 4's rule as code and its inner-bill read, links 5 and 6 whole: each has a stop-if, and each of those
named "first step" opens on your own trial at base. **BASE: <BASE>** = `origin/scn/r16` = `3071e44e3` (release/next `838b8db73` plus h29b's link 4: world knob
`FakeBackend.unmeasured_cost`, leg `potter/capped-unmeasured`). It is not an ancestor of release/next: check
`git rev-parse 3071e44e3^` prints `838b8db73…`. Every `file:line` below was read at `3071e44e3`; recount at your base.
`briefs/common.md` binds you; where it differs this brief wins. **It differs:** this is a HOLDOUT chain
(`tests/CLAUDE.md` § The holdout): you write scenarios, invariants, world doors and the edge fact a leg replaces; you
edit **no file under `promptpotter/`, `webapp/` or `examples/`**; you edit neither `CHANGELOG.md`, nor
`docs/specs/code-debt-cleanup.md`, nor `docs/developer/offline-run.md` (the lander's, or another chain's this wave:
their lines ride your report, verbatim; a stop is said there too); no paid call; no landing key moves (`git diff <BASE> -- promptpotter/infrastructure/landing_key.json` empty);
`offline_world.py::WORLD` stays as it is (no existing leg's decisions or requests move).
**One rule reads red at your base on purpose:** `served_cap_is_its_books_count` on `potter/capped-unmeasured`
(`serves 0.102816 billed, its sends filed 0.1028117`), r16's link 1 to turn. Never touch that leg or rule; name the
red in your report as expected. Your RED legs (links 3-6) add their own designed reds and nothing else.
**NOT LANDED:** `git log --oneline --grep "h16b" origin/release/next` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h16b-holds-and-outer-bill-judged 3071e44e3`; if
`origin/wip/h16b` exists, continue from it (common.md § successor).
**WAITS-ON (content checks at your base; a false one stops you):**
- `git grep -c "def served_cap_is_its_books_count\|def a_cost_no_bill_can_be_is_kept_unread" -- tests/journeys/served_leg.py` prints 2;
- `git grep -c "def run_forked_origins\|def owned_install_tier\|def capping\|^async def run_l4" -- scripts/offline_run.py` prints 4;
- `git grep -c "def test_" -- tests/edges/test_fork_steer.py` prints 1.
**Push:** `wip/h16b` after every commit (a plain fast-forward) and a `wip:` commit at least every ~20 minutes of
work; commit as soon as your first edit compiles. At the end `arc/h16b-holds-and-outer-bill-judged` (links 1-2, GREEN)
and `arc/h16b-holds-and-outer-bill-judged-2` (links 1-6: the red legs on top), and `out/h16b-report`. Push nothing
else (never `scn/`, never `main`, never `release/next`).

**ROOTS IT JUDGES:** **R16** · *One book; a hold is what the node's declared caps can spend* (rows 1, 2 and 5, which
the code chain r16b closes under the operator's decisions D1-D6, 2026-12-16), and **R29** · *The offline world owns
its clock and order and has a door for every fact* (its sub-bullet **A resumed steered fork that drifted**, which link
2 dissolves whole: knob landed, fact deleted).
**FILE SET (every file you may edit; any other is a cut):** `scripts/offline_run.py`, `tests/journeys/served_leg.py`,
`tests/journeys/test_served_leg.py`, `tests/journeys/test_spend.py`, `tests/edges/test_fork_steer.py` (deleted),
`tests/CLAUDE.md` (the `steered_line` row of § The world's run table). `scripts/complexity_ledger.py::BASELINE` and
every generated file you may regenerate on your own branch for your gates: the lander regenerates them after the
cherry-pick and merges none of their hunks, so they are no shared file; a BASELINE raise names its reason in the
report. `scripts/offline_world.py` and `scripts/leg_store.py` need no edit (every knob below rides an existing world
attribute); an edit there is a defect unless a stop-if names it.
**SHARED WITH RUNNING CHAINS:** r16 (code, on `scn/r16`) edits no judge file; r16b is not dispatched until your
`-2` is frozen. **r30g** (judge, base `838b8db73`) runs beside you and shares ONE file, `scripts/offline_run.py`: it
deletes `run_one`'s `even` knob (`:684` and its use), a few lines from link 3's `:678` and `:730` hunks; keep yours apart
from that knob. `tests/journeys/served_leg.py` is not r30g's this wave (its links there moved to a later chain).
`docs/developer/offline-run.md` IS r30g's this wave: you do not edit it; each new leg's table row is written verbatim
in your report and the lander files it.

## The decisions, and how each is judged
| decision | judged by | at base |
|---|---|---|
| D1 a hold stays what the node's caps can spend (worst case) | link 1: `a_send_never_bills_past_its_hold`, every leg | GREEN (trialled) |
| D1 a send refused only on OTHER cells' holds, settled spend leaving room, waits for a release | link 3: leg `potter/capped-room` + its fact, clause (b) | RED (trialled) |
| D1 the cap stays hard: no send admitted past it on holds out | link 3: the same fact, clause (d) | GREEN (your trial) |
| R16 row 1: two latencies stop on the same count | link 3: `potter/capped-room-apart` beside it | GREEN (trialled as decisions) |
| D1 the planner reads every enclosing book | not judged (§ Not in this chain) | - |
| D2 an agent episode bounded by its node's declared context limit | unjudged (no leg reaches an agent episode) | - |
| D3 an L4 outer row carries its inner bill as `step_tokens`, so its replay files parts | link 4: leg `potter/l4-replayed` + `a_replayed_outer_cell_is_metered` | RED (trialled) |
| D3 an outer row banked before replays one UNREAD part | not a leg: a step home (§ Not in this chain) | - |
| D6 a banked reply records its unread sends; a replay with any reads unread | link 5: leg `potter/dropped-replayed` + `a_replay_of_a_dropped_send_reads_unread` | RED (your trial) |
| D6 old reuse-cache entries cleared | not a leg: a step home (§ Not in this chain) | - |
| D5 an unknown-price replay under a Compare ceiling meters at its node's bound | link 6: leg `arms-unread` + `an_unread_replay_meters_at_its_bound` | RED (your trial) |

## The rule every link is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against 3071e44e3` reads every existing
  leg UNMOVED (decisions, requests, derived) and each new leg `no base`; `--digests` unmoved both sides. Every knob
  defaults OFF and a leg that does not set it builds the same dict, request and `draw` sequence. The sources of
  `scripts/offline_run.py` re-key every stored entry (`leg_store.py::reached_keys`), so every leg rebuilds once: the
  base cost of a holdout chain, not a move. **No act is added to an existing leg** (`FORKED_ORIGINS` included): a second
  act there adds a cycle `--against` reads as moved, so each act below is a NEW leg.
- **A GREEN link's rule is run RED once:** apply its falsifying edit to a file under `promptpotter/` in a throwaway
  `git worktree add` of your tip (never committed; `git diff --stat <BASE> HEAD -- promptpotter` stays empty), rebuild
  the one leg it is fed by (`python scripts/offline_run.py --optimizer potter` builds potter's entries), run
  `python scripts/gate.py --only journeys` there, and print the rule's red line beside the edit's `file:line`. A rule
  that stays green under its edit judges nothing: stop that link on the green prefix.
- **A RED link's rule reads red at base for its designed reason alone** and every other rule reads green on its leg:
  print the red line verbatim; a red for any other reason (a crash, another rule) is not this judge: stop that link.
  The planner's trial read 0 red lines from every existing `INVARIANTS` rule on links 3 and 4's legs' data roots.
- **A "first step" is your trial at base, before the link's rule is written:** print its reading in the report. Where
  the reading is not the one the link predicts, stop that link on the green prefix and report the reading; never bend
  the rule to it.
- **A new invariant is two edits**: `def rule(leg: ServedLeg) -> Iterator[str]` in `served_leg.py` registered in
  `INVARIANTS` (`:1240`) with the legs that feed it, and one `_held(otherwise_than_filed, rule)` fact in
  `test_served_leg.py`. It runs over every leg's data root, so it must hold on all of them; a rule scoped to one leg
  ends as `:1110`/`:1134` do (`held vacuously: ...` where its own leg never exercised it) and yields nothing off it.
- **A knob** is a `run_one` keyword-only parameter (`offline_run.py:650`; `RUN_KNOBS` and `leg_flags()` make its
  `--flag`); a leg that is no `run_one` (`run_l4`, a new `run_*`) lists its flag by hand in `leg_flags()` (`:3097-:3110`)
  and branches in `run_child_leg` (`:3114-:3151`).

## Symptoms at BASE (the planner's trial, every leg built by hand off a copy of base's stored entries)
1. **A send the settled spend had room for was refused on other cells' holds** (`spend_book.py::SpendBook.hold`,
   `:398-:403`, through `_past_cells` and `refuse_unless_room`, `:462-:471`, counting every hold out): on potter's capped
   run with its cap lowered to leave 1.5 cells' holds of room past what the cells out bill, the run halts
   `backend_cell was not sent: the $0.250 cycle's share of the campaign ceiling is used up ($0.191 billed + priced at
   our rate, $0.0220 set aside for the bench, $0.0386 in calls still out)`: $0.037 of settled room, one cell's hold
   being $0.019284 (bills $0.002, tokens bound 119,112), refused on the two holds out. It stops with $0.0289 of settled
   room under its cap. Lag 1 and lag 40 decide alike (decisions and requests equal, on `potter/capped`'s knobs and on this one), so
   R16 row 1's "two latencies read different rows" no longer reproduces offline; the early stop does at both.
2. **A replayed L4 outer cell files no part:** `inner/spawn.py:385` returns no `step_tokens` ("bills the cell
   twice"), so `scoring/walk.py:405-408` (`emit_replayed_step_tokens`) files nothing. A second origin-only campaign
   on `promptpotter-self/pin` replays all 5 of the first's outer cells: 0 `replay_metered` lines on the account book,
   0 `replayed` parts on its ledger, backend incurred $0.0 against the first's $0.00288 for the same cells.
   (Positive control, same reader: `potter/arrived` 3 and 3, `potter/rebased` 17 and 17.)
3. **No bill passes its hold** on 65 account books of base's stored entries (full potter, gepa, capo, nested,
   controlled) and the two trial legs: 15,898 send holds, 0 whose priced parts sum past their bound. Nothing in the
   judge says so: an under-hold (the silent money loss `tests/CLAUDE.md` names) would be green everywhere.
4. **The fork-drift premise, re-read** (R29's sub-bullet): a steered fork resumed on a bank one row short, or short a
   row its origin measured, RUNS (no `config_drift`), because a resume reads the bank its cycle drew, by design:
   `session.py::Launch.bound` (`:108-:128`) restores it (`drawn_bank`, `:73-:84`; the session held 200 rows, hash
   `15199a5358ea`, while the source's last cut held 199), and
   `tests/edges/test_wiring.py::test_a_resume_after_a_recut_reads_the_bank_its_cycle_drew` holds that design. Neither
   is drift and nothing is lost. An edited `task.md` runs on an install-tier dataset whose tenant holds a decomposed
   framing (the trial's tier); on a `yours` dataset it is read live (`authored.py::committed_task_context`,
   `:242-:253`; not trialled). A drift the resume DOES read (the dataset's `origin.yaml` edited:
   its `persona` gains a sentence) is refused on the live path: the box log files
   `{"event": "ended", ..., "refusal": {"code": "config_drift", "message": "campaign justlogic.d234__1f3a2a no longer
   runs as minted (origin f9256f3abbaf, now a124b54007b8): ..."}}`. So link 2 is GREEN at base and no code fix is owed.

---

## Link 1: no bill passes its hold (GREEN at base; D1's first clause)
**The decision:** a new invariant `a_send_never_bills_past_its_hold` over the account book every leg's stores hold
(`ServedCycle.book` / `WrittenBook.of`, as `a_cost_no_bill_can_be_is_kept_unread` reads it): for every `hold` line
with a `node` (a send's hold; a job's or the set-aside's has none), the `bill` lines naming its `hold_id` sum, over
their priced `price["usd"]`, to at most its `bound["usd"]` + 1e-9 where the bound names one, and their `tokens` to at
most `bound["tokens"]` where it names one. A part whose price is unknown counts nothing here (its hold keeps it:
`SpendCount.unreported`). Yield the hold id, node, sums and bound. Registered on every full potter leg that bills
(`(FULL, CAPPED)`, `(FULL, CAPPED_UNMEASURED)`, `(FULL, UNPRICED)`, `(FULL, ARRIVED)`, `(FULL, WEB_PRICED)`: the one
leg whose sends bill two parts, a web search beside its step) and `_L4`; it holds vacuously nowhere (each fed leg
bills). **The loss:** a hold smaller than what its send bills lets a cap be passed by sends no admission counted
(`tests/CLAUDE.md` § When a test exists, Money: under-held). D2 (an agent episode's hold sized on its declared context
limit) stays unjudged: no leg reaches an agent episode.
**Falsifying edit (scratch only):** `promptpotter/infrastructure/llm/spend_book.py:408` files `bound.budget` scaled to a
twentieth (a cell then holds $0.00096 against its $0.002 bill): the rule reads red on `potter/capped`. Print it.
**Fact:** `test_no_send_bills_past_its_hold` in `test_served_leg.py`. **Probes:** `git grep -c
"a_send_never_bills_past_its_hold" -- tests/journeys` 0 → 3. **Stop-if:** the rule reads red on any leg at base: a
finding; stop the link, name the leg, hold and sums.

## Link 2: a steered fork's resume refuses a drift of its root (GREEN at base; R29's sub-bullet, its fact deleted)
**Wrong (at base):** `tests/edges/test_fork_steer.py:53`
`test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift` holds "a fork's start is its cycle's declared
delta: the root's own content is what is checked" (`initialization/mint.py:288-290`) by handing `resolve_resume` a row
list the job door never hands it (`launching.py::cycle_opened`, `:623`, passes the bank its cycle drew; Symptom 4);
no leg reaches it. The bank's own design (a resume reads the bank its cycle drew) is held by
`tests/edges/test_wiring.py::test_a_resume_after_a_recut_reads_the_bank_its_cycle_drew`, and a root's row-drift by
the same file's `:61`; the deleted fact's pair (a steering start is no drift; a fork never waives its root's drift) is
this leg's restored resume and its rule.
**The decision:**
- **First step, the door's trial:** in a throwaway script, the root as the builder below runs it, then the fork
  through the door as `run_forked_origins` does (`:1618-:1629`): `CommandDispatcher(stores).answer(fork_cycle,
  CommandCall(asked, door=Door.TERMINAL, here=True))` with `asked` = `steer` below plus `budget=Budget(rounds=0)`, its
  launch run (`run_job(launch.job_id, stores, job_act(), readout_sink=print)`); then the `persona` edit; then
  `run_campaign(fork_hop, ...)`. (Drifting before the door's job runs is no trial: `launching.py::_fork_act` opens the
  cut's cycle itself, `:443-:444`, and withdraws the fork on a raise, `:450-:451`.) Where that resume reaches
  `launching.py::cycle_opened` (it raises `ConfigDriftError`), **take the door**: the builder forks so and imports none
  of `cut_operator_fork`, `cut_read`, `supersede_parent`. Where it is refused earlier (a fork the command ran may
  stand terminal: untested), print that refusal in the report as the reason and build on the hand cut below, its three
  imports named in the report as the judge's reach hunks.
- Leg builder `async def run_forked_drifted(workspace: Path, *, rows: int) -> None` beside `run_forked_origins`
  (`:1599`): `config = campaign_config("potter", 0, bench_trigger="at_end")` (origin only, as the fact's root is);
  `tier = owned_install_tier(workspace)` (`:1091`) and `stores = build_stores(default_identity(), root=replace(Root.from_env(),
  install_datasets_root=tier))`, as `run_one` builds them for `edit_definition` (`:736-:738`); `stand_in_fetch`; root =
  `run_campaign(DATASET, stated(config), ...)`. Then the fork, by the door where the trial took it, else the fact's
  cut, unchanged: `steer = ForkCyclePayload(campaign_id=hop.campaign_id,
  cycle_id=hop.cycle_id, start=CycleStart(pipeline_overlay={"llm_only": {"temperature": 0.3}}))`,
  `steered = cut_operator_fork(stores, steer, cut_read(stores, stores.campaigns.campaign_cycle(hop), steer))`,
  `supersede_parent(stores, steered)` (the fork cut and left untaken).
- **The drift:** keep `origin.yaml`'s text (`tier / "justlogic" / "d234" / "origin.yaml"`), append `" Anew."` to its
  `persona` value (`read_yaml` / `write_yaml`; the trial's edit), then `run_campaign(steered, stores=stores,
  readout_sink=print, budget=Budget(), mode=RunMode())` inside `try/except ConfigDriftError` (a raise is the refusal,
  filed on the box log; no raise is the loss, filed as nothing). In a `finally`, restore the kept text. **Only where it
  raised `ConfigDriftError`**, run `run_campaign(steered, ..., budget=Budget(rounds=0), ...)` whole on the restored
  definition (a raise there: `SystemExit("offline run: the steered fork's resume on its restored definition raised")`):
  so under the falsifier, whose drifted resume runs the fork, the leg still builds and the rule prints its red. Then
  `banked(...)` for the root (`name=FORKED_DRIFTED`) and the `off_script` check. (The planner trialled the refusal as an
  act inside a `forked-origins` copy, never this leg alone nor the restored resume: a stop-if below covers each.)
- Constant `FORKED_DRIFTED = "forked-drifted"` after `FORKED_ORIGINS` (`:372`); flag `("--forked-drifted", {"action":
  "store_true"})` after `--forked-origins` (`:3107`); branch `elif args.forked_drifted:` beside `:3144`; leg row after
  `FORKED_ORIGINS`'s (`:2986`): `Leg("potter", FORKED_DRIFTED, ("--forked-drifted",), "a steered fork resumed past a drift")`.
- Invariant `a_drifted_fork_resume_is_refused`: on `FORKED_DRIFTED` alone, the box log
  (`_jsonl(leg.stores.jobs_dir / BOX_LOG_FILE)`, `BOX_LOG_FILE` from `promptpotter.config.paths`) holds exactly one
  `ended` line whose `refusal["code"] == "config_drift"`, its `refusal["details"]["campaign_id"]` a campaign of
  `leg.stores.campaigns.list_campaigns(lifecycle="all")`, and the refused job's cycle is a fork: where the `ended`
  line names its cycle, that cycle's index names a parent (a refused root resume is not this rule's green). The
  restored resume running is the builder's own `SystemExit` check. The count is its vacuity guard. Feed `((FULL, FORKED_DRIFTED),)`. **Falsifying edit
  (scratch only):** `initialization/mint.py:288`'s `if session.hop != campaign.root_hop:` gains `return plan` as its
  first statement (a fork's resume waives its root's check): no `config_drift` is filed, the rule reads red.
  Fact: `test_a_steered_forks_resume_refuses_its_roots_drift`.
- Delete `tests/edges/test_fork_steer.py` whole (`tests/edges/identity_world.py` gets no edit: `_MODELS` and `_opened`
  keep holders in `test_wiring.py`, `conftest.py`, `spend_world.py`) and the `steered_line` row of `tests/CLAUDE.md`
  § The world (`:120`). R29's sub-bullet **A resumed steered fork that drifted** (`code-debt-cleanup.md:483-484`) is
  closed: its strike is a report line, the lander's edit.
**Probes:** `git ls-files tests/edges/test_fork_steer.py` 1 → 0; `git grep -cw FORKED_DRIFTED -- scripts tests` 0 → ≥4.
**Stop-if:** the edited `persona` refuses nothing (the trial refused it: a different tree is a finding: print the box
log's ended lines and stop, leaving the fact); or the restored resume raises: print what and stop; or the `ended`
line names no cycle the fork clause can read: say so and keep that clause out.

## Link 3: a send the settled spend has room for waits for others' holds, never stops the run (RED at base; D1)
**The decision:**
- Knobs: `run_one(..., capped_lag: int = CAPPED_LAG, hold_room: bool = False)` (after `cap_in_walk`, `:678`). `:730`
  becomes `harness.backend.lag = capped_lag`. `capping(stores, backend, workspace, round_num, *, hold_room: bool)`
  (`:922`), its call at `:745` passing it: `count = require_spend_book("a lowered cap").count()`;
  `usd = count.counted.usd_amount + (out + CAPPED_CELLS) * backend.cell_usd`, plus
  `HOLD_ROOM * (count.out.usd or 0.0) / out` where `hold_room` (the mean hold of the cells out, read off the run's own
  book). `HOLD_ROOM = 1.5` beside `CAPPED_LAG` (`:304`): "cells' holds of settled room the cap leaves past what the
  cells out bill: a send the holds out refuse fits what settles". Default-off: the cap is the same float as today.
- Leg: `CAPPED_ROOM = "capped-room"` after `CAPPED_UNMEASURED` (`:301`); row after `CAPPED_UNMEASURED`'s in
  `potter_legs`: `Leg("potter", CAPPED_ROOM, (*capped, "--hold-room", "--capped-lag=1"), "a cap leaving a cell's hold of
  room under calls out")`, and its twin `CAPPED_ROOM_APART = "capped-room-apart"`: `Leg("potter", CAPPED_ROOM_APART,
  (*capped, "--hold-room", f"--capped-lag={CAPPED_LAG}"), "the same cap, its cells landing apart")`: R16 row 1's two
  latencies, judged by clause (e).
- **First step, clause (d)'s trial:** run (d) below as a script over `potter/capped`'s stored book, then over the new
  leg's once it builds. Red at base on either: stop the link and report the reading.
- Fact, beside the capped one in `tests/journeys/test_spend.py`: first lift its book walk (`:31-:69`) into one helper
  both facts call (`_capped(workspace) -> _Capped`: cap, counted, dearest bill, the sends' holds by key, the sends out
  at the last admission and when the cap moved, what it counted then, `inside`, the reason, the round); the existing
  fact's asserts and messages stay as they read. New fact
  `test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run` on `legs("potter", CAPPED_ROOM)`, with
  `hold` = the dearest `bound["usd"]` of its `backend_cell` holds:
  (a) **no proof unless it could trip:** as the cap moved, two or more sends out held more than the settled room, and
  that room (`cap - then`) was at least one `hold`;
  (b) the search stops `spend_budget` inside a round with less than one `hold` of settled room left
  (`cap - counted < hold`, `counted` at the set-aside's release, as the capped fact reads it);
  (c) past the cap by at most what the sends out at its last admission count (`past <= sum(owed) + 1e-9`): an
  under-hold that admits more cells than the bound overshoots here, so (b) cannot be met by shrinking holds;
  (d) **the cap stays hard:** for every send `hold` line filed after the cap moved, what the cap counted then plus the
  bounds of the sends out, its own included, is at most `cap + 1e-9` (green at base by
  `spend_book.py::refuse_unless_room`, `:462`, and under D1; red under the admission on settled spend alone that D1
  declined, which (a)-(c) pass);
  (e) **both latencies count the same:** `_capped` of `legs("potter", CAPPED_ROOM_APART)` stops for the same reason in
  the same round on the same `counted` (within 1e-9) as this leg's.
  Its message is the capped fact's `said` with ` -- A SEND WAS REFUSED ON HOLDS OUT WITH ROOM SETTLED` for (b),
  ` -- A SEND WAS ADMITTED PAST THE CAP ON HOLDS OUT` for (d), ` -- THE TWO LATENCIES STOPPED ON DIFFERENT COUNTS`
  for (e). Clause (b) alone is a visible early stop, no admitted loss: it is D1's holdout; (d) is the admitted Money
  loss (a cap overshot by cells in flight).
- **Red at base, by design (trialled, the existing fact's form on this leg):** `potter: a cap lowered to $0.2496 as 3
  sends out held $0.0579 over $0.0389 of room, spend_budget inside round 2 as its search counted $0.2207 with the
  bench's set-aside, -0.0289 on the cap (its dearest bill $0.0020)`: settled room $0.0289 ≥ one hold $0.019284, so (b)
  is red and (a), (c), (d), (e) green ((b) is asserted last, so its red hides none of them; print (d)'s and (e)'s
  own readings beside it). A red on any clause but (b) is
  not this judge: stop.
- **Why the bound is a hold, not a bill:** a worst-case hold (D1) refuses a send whose own hold passes the settled
  room, so an honest stop leaves up to one hold of room; the capped fact's `-past < dearest` (a bill) holds there only
  because its cap leaves no hold of room. Both are kept.
**Probes:** `git grep -cw CAPPED_ROOM -- scripts tests` 0 → ≥3; `git grep -cw CAPPED_ROOM_APART -- scripts tests`
0 → ≥3; `git grep -c "def test_" -- tests/journeys/test_spend.py` 2 → 3.

## Link 4: a replayed L4 outer cell files its part and its incurred meter counts it (RED at base; D3)
**The decision:**
- Knob: `run_l4(workspace, member, *, rows, authored=False, replayed: bool = False)` (`:1673`); `l4_world` gains
  `origin_only: bool` setting `opt["budget"]["rounds"] = 0` beside `:1663`, passed `replayed`. Where `replayed`: after
  the first campaign's `banked(...)` (`:1686`), a second `run_campaign(dataset, stated(config), stores=stores,
  readout_sink=print, budget=Budget(), mode=RunMode())` on the same dataset and config, its end checked as `banked`
  checks one (`stop_reason_outcome(...).exit_code` → `SystemExit`); no `banked` for it (it bills no cell, which
  `banked`'s bill check reads as a wrong world). `authored` and `replayed` together raise `SystemExit`.
- Flag `("--replayed-outer", {"action": "store_true"})` after `--authored-outer` (`:3105`); `:3147` passes
  `replayed=args.replayed_outer`. Leg row after `f"{L4}-authored"`'s: `Leg("potter", f"{L4}-replayed",
  (f"--l4={L4_PIN}", "--replayed-outer"), "a second L4 campaign replaying the first's outer cells")`, dir `l4-replayed`.
- Invariant `a_replayed_outer_cell_is_metered`, on `l4-replayed` alone: of the leg's two `promptpotter-self/pin`
  campaigns, the later-minted one's own ledger reads every `sample_scored` cell `result["cached"]` true (at least one:
  its vacuity guard; the earlier one reads none cached), its ledger's `TokenUsageRecord` lines whose
  `money["record_type"] == "replayed"` number at least its distinct cached cells (a count, never a per-cell join: a
  `replayed` part carries only `replay_id` and `kind`, and names no cell), each `replay_id` named by a `replay_metered`
  line on the account book; and its served incurred spend (`stores.campaigns.spend(hop, LEDGER_SPEND).spend.by_kind`,
  each kind's `incurred_usd` summed) equals the priced `price["usd"]` of those `replay_metered` lines summed (the price
  is the book line's), within 1e-9, and is above zero (an unread one adds nothing priced to either side). Feed
  `((FULL, f"{L4}-replayed"),)`.
- **First step, the inner-bill read's trial (D3's "at those prices"):** on the first campaign's stores, sum the priced
  bills on the account book of the inner campaigns its replayed outer rows name (`domain/l4/proxies.py::INNER_CAMPAIGN_KEY`
  on each row, written at `inner/spawn.py:382`): a sum over rows, never a per-part join. Where a base record carries
  that read (the planner's $0.00288, if this reader gives it), the rule gains: the `replay_metered` sum equals that
  figure within 1e-9. Where none does, say so in the report and keep the clause out: the rule then passes a part at
  any positive price, said as unjudged.
  **The loss:** a Compare campaign's ceiling meters replays (`domain/campaign.py::ceiling_meter`, `search_incurred`), so
  an outer cell replayed free is a comparison bought past its budget, and every campaign's filed incurred spend reads
  low by the cells it replayed.
- **Red at base, by design (trialled):** the second campaign scored 5 cells, 5 cached, 0 `replay_metered` lines and 0
  `replayed` parts; backend incurred $0.0 (the first's $0.00288). Print the rule's line; it must name the missing parts,
  never another failure.
**Probes:** `git grep -c "a_replayed_outer_cell_is_metered" -- tests/journeys` 0 → 3. **Wall:** origin-only twice,
well under `l4-pin`'s 215 s: report it. **Stop-if:** the second mint on the same dataset and config refuses or
collides, replays fewer cells than the first scored at its origin, or any rule but this one reads red on the leg.

## Link 5: a reply banked off a dropped send replays unread (RED at base; D6)
**The decision:**
- **First step, the door's trial:** a `says` wrapper in `offline_run.py`, after `offline_world.py::throttled_once`'s
  form (`:242`) and beside `run_l4`'s use of it (`:1679`): `dropped_once(says)` lets the first send leave and raises
  `httpx.RemoteProtocolError` on it once (`FakeLLM`'s `says` "may raise what a wire raises", `:190`; `install_network`
  re-raises it with its request, `:1278`, `:1296`). No `offline_world.py` edit. Run it on a first campaign whose
  dropped call a second campaign replays (the second as link 4 builds its own: same dataset and config, same
  stores), and read the second's `replay_metered` lines. **Predicted at base:** at least one such line stands for the
  dropped call's reply and every one reads `reported` (`CallPrice.read`). Where the second replays no reply the dropped
  send fed, or the drop ends the first campaign, stop this link and report the reading.
- Leg `DROPPED_REPLAYED = "dropped-replayed"`, flag `--dropped-replayed` listed by hand in `leg_flags()`, its builder
  `run_dropped_replayed` branched in `run_child_leg`, its `Leg("potter", DROPPED_REPLAYED, ("--dropped-replayed",),
  "a second campaign replaying a reply its send was dropped under")` after link 4's row.
- Invariant `a_replay_of_a_dropped_send_reads_unread`, on that leg alone: at least one `replay_metered` line of the
  replaying campaign reads `unread` (an existing word; that the wrapper fired is the builder's own check, a
  `SystemExit` otherwise, as `off_script` is). Feed `((FULL, DROPPED_REPLAYED),)`. Fact: `test_a_replay_of_a_dropped_send_reads_unread`.
  **The loss:** a send that left and was never read was billed upstream; a replay priced as if every send behind its
  reply were read files a known figure over an unknown one.
- **Red at base, by design:** every `replay_metered` line reads `reported` (r16's link 4 makes it `rate_priced`; the
  rule names neither). Print the rule's line.
**Probes:** `git grep -cw DROPPED_REPLAYED -- scripts tests` 0 → ≥4. **Stop-if:** the trial's reading is not the
predicted one; or any rule but this one reads red on the leg.

## Link 6: an unknown-price replay under a Compare ceiling meters at its node's bound (RED at base; D5)
**The decision:**
- **First step, the door's trial:** `asked_arms` / `run_arms` (`:1763`, `:1794`) gain a keyword-only `unread: bool =
  False` that sets `harness.backend.unmeasured_cost` (`offline_world.py:841`, the bills no rate prices that
  `a_cost_no_bill_can_be_is_kept_unread` reads, `served_leg.py:612`) and a usd cap on the request. Run a head-to-head
  whose second arm replays the first's origin and read its `replay_metered` lines. Where they still read priced, drop
  the node model's row from `harness.router.rates` (`offline_world.py:1137`) in the same knob: still no
  `offline_world.py` edit. **Predicted at base:** the replays read `unread`, are metered `0.0`, and the arm runs on.
  Where no replay reads `unread` by either means, stop this link and report the reading.
  The trial also reads where a head-to-head's usd ceiling is stated (on the shared declaration or the request) and
  prints it.
- Leg `ARMS_UNREAD = "arms-unread"`, a `FULL` potter leg as the other many-campaign ones are (`CRITERIA`,
  `FORKED_ORIGINS`), never an act on an existing leg nor a `CONTROLLED` one: builder `run_arms_unread(workspace, *,
  rows)` calling `run_arms(..., unread=True)`, flag `--arms-unread` listed by hand in `leg_flags()`, branched in
  `run_child_leg`, row `Leg("potter", ARMS_UNREAD, ("--arms-unread",), "a head-to-head arm replaying cells no rate
  prices, under its ceiling")` after link 5's. The cap sits between the arm's priced sum and that sum plus one node
  bound.
- Invariant `an_unread_replay_meters_at_its_bound`, on that leg alone: the replaying arm stops `spend_budget` (its
  vacuity guard: at least one of its `replay_metered` lines reads `unread`). Feed `((FULL, ARMS_UNREAD),)`. Fact:
  `test_an_unread_replay_meters_at_its_bound`. **The loss:** a Compare ceiling that counts an unknown price as nothing
  buys a comparison past its budget, silently.
- **Red at base, by design:** the arm meters its unread replays `0.0` and runs on. Print the rule's line.
**Probes:** `git grep -cw ARMS_UNREAD -- scripts tests` 0 → ≥4. **Stop-if:** the trial's reading is not the predicted
one; the leg cannot be declared without a file outside FILE SET; an existing head-to-head leg moves under
`--against` (the knob is not default-off); or any rule but this one reads red on the leg.

---

## Not in this chain (each said in the report, none filed)
- **D1's planner clause (two L4 inner runs contending near the outer's cap):** the refusal is the same function at every
  level (`SpendBook.hold` → `_levels` → `refuse_unless_room`), which link 3 judges; an L4 leg pressed to its outer's cap
  needs an outer cell held at a named point (R29's parked-outer door) on a ~200 s leg, and a planner that reads fewer
  levels than the door makes a send wait (visible), never lose money.
- **D2:** unjudged: no leg reaches an agent episode (`harbor.py`). Row 2's re-test is a paid run on #100's
  definition: the lander's.
- **D3's "an outer row banked before replays one UNREAD part":** a row banked before r16b exists only on an older
  home: a step home (`tests/CLAUDE.md` § Step homes), which the L-chain r16b owes, not a leg.
- **D6's "old reuse-cache entries cleared":** a landing step: a step home again, r16b's.
- **h29b's link 9 (CAPO under an L4 outer, a port-keeping `capo_mutate` edit):** it needs the mixed-panel leg laid in a
  leg-owned install tier and a world act proposing a port-keeping edit: another root's (R29's parked outer) and not cheap
  here.
- **A re-cut source refuses no resume, by design** (Symptom 4: a resume reads the bank its cycle drew; the
  `test_wiring.py` fact holds it), never a designed red. An edited `task.md` runs on an install-tier dataset whose
  tenant holds a decomposed framing; on a `yours` dataset it is read live (not trialled). No ledger row names either
  (the only drift row is R29's sub-bullet, which link 2 closes).
- **A re-cut that moves a ranker's terms refuses a resume whose bank did not move: intended.** `Launch.bound` restores
  the drawn bank and reads `answer_terms` fresh; terms are origin content, and a moved term is drift
  (`tests/edges/test_wiring.py:62` holds it).

## Order and refs
1. Links 1, 2: one commit each on `arc/h16b-holds-and-outer-bill-judged`, each GREEN at base with its falsifier's red
   line printed. These land on release/next (after r16 lands; the lander's).
2. Links 3-6: one commit each on `arc/h16b-holds-and-outer-bill-judged-2`, cut from arc 1's tip. Every check green
   but the designed reds (links 3-6 and the base's `capped-unmeasured` one). A link stopped on its trial leaves no
   commit; the links after it go on. The lander freezes it as `scn/r16b`.
3. `scripts/complexity_ledger.py::BASELINE`: each arc may regenerate it (`--rebaseline`) for its own gate, the reason
   of any raise in the commit body and the report (each new rule adds a fact; link 2 deletes one). Never merged by hand.

## Lander's checks (on the desk; never the runner's)
1. r16 landed (`git log --oneline --grep "r16 link" origin/release/next` prints its links); `-2` replayed onto it, and
   each designed red re-read on that tip before `scn/r16b` is pushed: link 3's (b), link 4's missing parts, link 5's
   `reported` replay and link 6's arm running on, each red for its designed reason alone (r16 moves money sums at
   their last float place and `gepa/capped` by one cell).
2. `git diff --stat <BASE> <arc> -- promptpotter webapp examples` is empty; `-- scripts/offline_world.py
   scripts/leg_store.py scripts/gatehouse scripts/gate.py docs/developer/offline-run.md docs/specs CHANGELOG.md` is
   empty.
3. `gate.py --against 3071e44e3`: every existing leg UNMOVED; the six new legs `no base` (fewer by each link stopped).
4. The report's `offline-run.md` rows and ledger lines filed; BASELINE and every generated file regenerated after the
   cherry-pick, no hunk of theirs merged.

## Report (`report.md` on `out/h16b-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) link 1 green at base, its falsifier's red line printed;
(2) link 2 green at base, its door trial's reading (door taken, or the refusal and the three reach imports), its
`config_drift` line and its falsifier's red printed, the fact deleted; (3) link 3 red at base on (b) alone, printed,
with (d)'s trial and (e)'s reading; (4) link 4 red at base on its missing parts alone, printed, its inner-bill read
in or out; (5) link 5's trial reading and its red; (6) link 6's trial reading and its red; (7) every knob's
default-off read; (8) `--against 3071e44e3` every existing leg UNMOVED. **Then the lander's lines, verbatim:** one
`offline-run.md` table row per new leg (after which existing row it goes); each ledger row closed or reworded (R29's
sub-bullet **A resumed steered fork that drifted**, struck; R16 row 1's stale re-test "a cell's hold is within a
small factor of its bill", which D1 refuses, reworded to what link 3 judges); CHANGELOG: none; any BASELINE raise and
its reason. Then: per link its commit, +added / −deleted
(`git diff --shortstat`) in `scripts/` and `tests/`, `test_lines` and `test_facts` before → after, each new leg's wall
from the gate's per-leg timing, the probes before → after with their commands; each smell in a file you own, fixed there,
and each elsewhere as one line (`file:line`, symptom, suspected root).

## CHANGELOG
None: no user-visible change (legs, invariants and a deleted fact). You do not edit `CHANGELOG.md`; say "none" in the report.
