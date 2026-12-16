# r16b: a hold is what the node's declared caps can spend: a send blocked only by other sends' holds waits for them, an agent episode is held at its declared context limit, an L4 outer row carries its inner run's bill, and an unknown price is never read as a smaller one

## House rules
**Model: Opus.** **BASE: <BASE>** = `origin/scn/r16b`, re-frozen by the lander on release/next: release/next
`fdecd1c57` (r16 landed) with h16b's links 1, 2 landed and ONE holdout commit on top (h16b link 4: leg
`potter/l4-replayed`, rule `a_replayed_outer_cell_is_metered`). Every `path:line` and count below was read at
`fdecd1c57`; recount at your base.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs:**
1. **The base is not an ancestor of release/next** (one judge commit on top). Check instead
   `git merge-base --is-ancestor fdecd1c57 origin/scn/r16b` holds and
   `git diff --stat $(git merge-base origin/release/next origin/scn/r16b) origin/scn/r16b -- promptpotter webapp examples`
   is empty (the freeze adds judge files alone).
2. You file NO ledger row and edit no line of `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` or
   `CHANGELOG.md` (the lander's this wave): each row closed, each line reworded and each CHANGELOG line rides your
   report, verbatim (§ Report).
3. `gate.py --against` takes a REVISION: `python scripts/gate.py --against <BASE>`.
4. No xdist, no WSL gate. The co-author line names the model you run as.
5. Save every ~20 minutes: a `wip:` commit pushed to `wip/r16b`; commit as soon as a link's first edit compiles.
6. `scripts/complexity_ledger.py::BASELINE` and every generated file (`*.generated.*`, served values,
   `landing_key.json`) you regenerate on your own branch for your gates; the lander regenerates them after the
   cherry-pick and merges none of their hunks. A BASELINE raise names its reason in that link's commit body and in
   the report.
7. Links 5 and 6 WAIT on holdout h16c (below) and are ONE unit: both are built or neither is. Either check false
   sends both to successor **r16c**, and the arc's green prefix is link 4.

**NOT LANDED:** `git log --oneline --grep "r16b link" origin/release/next` prints nothing, and
`git grep -c "context_limit" -- promptpotter/connectors/harbor.py` prints nothing.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16b origin/scn/r16b`. If `origin/wip/r16b` exists,
continue from it (common.md § successor). Push only `wip/r16b`, `arc/r16b`, `out/r16b-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you, said in the report):**
- r16 is under you: `git grep -c "def usd_room" -- promptpotter/domain/spend.py` prints 1.
- the holdout is frozen under you: `git grep -c "def a_replayed_outer_cell_is_metered\|def a_send_never_bills_past_its_hold" -- tests/journeys/served_leg.py`
  prints 2.
- the designed red stands, alone: `python scripts/gate.py --only offline-run`, then
  `python -X utf8 -m pytest tests/journeys -q` fails exactly one fact,
  `test_a_replayed_outer_cell_is_metered_at_its_inner_bill`, on `potter/l4-replayed`, reading `replayed 5 cells,
  filed 0 replayed parts, 0 of them metered on the book` (campaign ids are the leg's own; never check them). Any
  other red stops you, named.
- the landing key you leave is `88d7a519e9b05eae` (`promptpotter/infrastructure/landing_key.json` `key`);
  `SERVED_CONTRACT` is `b979041b414e63df` (`promptpotter/presentation/api/served_contract.py:4`). The frozen base
  holds neither r02's nor r10's later links: any other value at your base stops you, named.
- **links 5-6 only, ONE check for both, on a FRESH `git fetch origin` when link 4 is pushed.** Pick the ref that
  holds h16c: `origin/scn/r16c` if `git rev-parse -q --verify origin/scn/r16c` answers, else `origin/release/next`.
  Both must hold:
  - link 6's rule: `git grep -c "def an_unread_replay_meters_at_its_bound" <ref> -- tests/journeys/served_leg.py`
    prints 1;
  - link 5's rule: `git grep -c "def a_replay_of_a_dropped_send_reads_unread" <ref> -- tests/journeys/served_leg.py`
    prints 1, OR `git show origin/out/h16c-report:report.md` says its link 2 found no leg that replays a metered
    optimizer reply ("the reply's half is unjudged"): then link 5 builds on its throwaway proof alone, said.
  Both met: `git rebase` your arc onto that ref (its judge files are not yours: a conflict in one stops the
  rebase, named; a conflict in `scripts/complexity_ledger.py::BASELINE` or a generated file is expected: take
  theirs, regenerate), then build link 5 and link 6. Either not met: build NEITHER (link 5 without link 6 turns a
  replay priced at our rate into one the meter counts as `0.0`: worse than base under a Compare ceiling); push
  `arc/r16b` at link 4 and say both are successor **r16c**'s (the same brief sections, base = the ref that holds
  h16c).

**Every link ends the same way:** `python scripts/gate.py --changed` green (the designed reds excepted until the
link that turns each), one commit whose subject names `r16b link N` and whose body keeps common.md's form (three
one-line bullets, under 1000 characters: probes before → after; the lines the report carries for the lander; smells
fixed), then `git push origin HEAD:refs/heads/wip/r16b`. A resume starts at the first link
`git log --oneline origin/wip/r16b` lacks. **No paid call.**

**ROOT. R16β: a hold is what the node's declared caps can spend, and an unknown price is never read as a smaller
one** (`docs/specs/code-debt-cleanup.md` § R16, the R16β paragraph; decisions D1-D6 are TAKEN, 2026-12-16,
`docs/specs/roadmap.md` § Forks left to the operator, the R16β entry: build them, never reopen them). One count of
money (`spend_book.py::SpendBook.count`), read once per door, by one rule:
- **D1. A hold stays the worst case its node's caps declare, and only the stop read refuses a send that settled
  spend has room for.** The door (`SpendBook.hold`) refuses where what SETTLED leaves no room (the reading
  `SpendBook.exhausted` stops the run on); a send its enclosing hold already holds is admitted (it asks nothing
  new); a send blocked only by OTHER holds out waits, before it takes a ticket or a slot, for a write on the
  account's book and reads again. The planner (`SpendBook.fits`) reads every level the door refuses on (`_levels`).
- **D2. An agent episode's hold is sized on a context limit its node config declares and its adapter enforces.**
- **D3. An L4 outer row carries its inner campaign's bill as `step_tokens`**, so its replay files parts at those
  prices; the `cost` / `tokens` report keys that duplicate it leave the row (L moves, one step); an outer row
  banked before replays one UNREAD part.
- **D6. A banked answer records its sends that closed unread, and a replay with any reads `unread`** (L moves, one
  step; the reuse cache's older entries are cleared at that landing: the operator's word, given).
- **D5. A replay of unknown price under a replay-pricing ceiling meters at the most its node's caps allow, served
  unpriced.**

**What D1 does NOT change (read at base, so no link "fixes" it):** `spend_book.py::_admits` (:176-181) admits ONE
send on the share while any room is left (`max(n, 1)`), so the last send admitted may hold past the cap by its own
bound; its docstring says so ("a run stops AT its cap"). The set-aside IS counted at admission
(`SpendCount.counted` = billed + unreported + set-aside, read by `SpendBook.left`, :355-361). So h16b's stopped
clause (d) read a send's OWN bound against the cap: `0.22072 - 0.19472 - 0.022 = 0.004 > 0` of room with no other
send out, one send admitted, twice. That is the door's stated rule, no admission defect: the clause is the judge's
to restate (h16c: what the cap counted then plus the OTHER sends' bounds out leaves room), never yours.

**ROWS IT CLOSES** (ledger § R16β, each by bold title; the strike is the lander's, from your report):
- **A cell is held far above its bill** (link 1 closes its two live symptoms, link 2 the planner's). Its hold stays
  119,112 tokens by D1: the row's re-test "a cell's hold is within a small factor of its bill" is refused by D1 and
  is reworded in your report to: "`potter/capped` stops on the stop read (its terminal detail names no call still
  out), at `FakeBackend.lag` 1 as at 40". Measured at base (planner, the stored `potter/capped` entry): its terminal
  line reads `spend_budget | backend_cell was not sent: the $0.221 cycle's share of the campaign ceiling is used up
  ($0.191 billed + priced at our rate, $0.0220 set aside for the bench, $0.0386 in calls still out)`: the door
  refused a planned cell on two holds out with settled room left. `gepa/capped` and `capo/capped` stop on the stop
  read at base (`the cycle's $0.114 share counted $0.0944 …`).
- **An agent episode's hold is about 2,500× its bill** (link 3). Its re-test is a paid run on #100's definition:
  the lander's (§ Lander's checks 3).
- **A replayed L4 outer cell files no replay part, so it meters no incurred ceiling** (link 4; the frozen red).
- **A send admitted past a lowered cap while the bench's set-aside is held** (filed, `code-debt-cleanup.md:315`,
  counted in R16β at :271): answered, not built. § What D1 does not change is the answer; your report carries the
  one line the lander strikes it with, and h16c restates the judge's clause.

**ROWS THAT STAY, with the reason the ledger keeps:**
- **Half of row 1's L4 sentence:** a nested run's send asking past its job's hold is still REFUSED on sibling
  runs' holds with settled room left at its spawner's level (rule 4: a wait there could wait on a sibling that
  waits on it; so is a send asking past its own cell's reservation). Your report words it as a standing line
  under R16 with that reason.
- **A round recounts the spend book per send**: its **Waits** stands as measured (b10-book). Link 2 adds reads to
  `fits` (one per enclosing level): print `money_on` calls per send on `potter/l4-pin` at base and at link 2 (a
  throwaway cProfile, not committed); a rise is named in the report, not acted on.
- § Nits' `connectors/dbllmbench.py` `spent=` 8 → 0 line tagged R16: not this root (a cell's failure shape, not a
  hold's size); it stays a nit. Say so in the report.

**FILE SET (every file the chain may edit; any other is a cut):**
- link 1: `promptpotter/infrastructure/llm/spend_book.py`, `promptpotter/application/scoring/turns.py`,
  `promptpotter/infrastructure/backend.py`, `promptpotter/infrastructure/llm/openai_compat.py`,
  `promptpotter/domain/records/money.py` (one record), `promptpotter/domain/cycle_state.py` (its one fold arm),
  `promptpotter/infrastructure/llm/CLAUDE.md` (one rule line), `steps.py` only if the new record kind moves L. The
  doors stay sync, so no edge file that opens one by hand changes; an edge fact that pinned a share's refusal on
  holds out with settled room left pinned the mechanism this link replaces: it is deleted, named. No judge file
  calls either door.
- link 2: `promptpotter/infrastructure/llm/spend_book.py`, `promptpotter/application/scoring/turns.py`.
- link 3: `promptpotter/connectors/harbor.py` (`_TERMINUS_KEYS` :119, `_sent_spend_bound` :429-445, `_Episode.window`
  :927-928 and its build :975, `_AgentModel.__init__` / `get_model_context_limit` :1038-1047, :1113-1114),
  `promptpotter/infrastructure/llm/capabilities.py` (`sent_llm_bound` :181-200), `docs/operations/datasets.md` (:44).
- link 4: `promptpotter/application/inner/spawn.py` (**`run_inner_cycle`'s `data` dict alone, :377-386**),
  `promptpotter/domain/l4/proxies.py`, `promptpotter/domain/l4/inner_facts.py`,
  `promptpotter/application/scoring/sample_measurement.py` (`emit_replayed_step_tokens`, `_reported_usage`),
  `promptpotter/application/maintenance/steps.py` (one step), `tests/edges/step_homes/<key>/` (one home, the
  sub-paths below). NOT `docs/concepts/l4.md` (r02b's paragraph): its reworded line rides your report.
- link 5: `promptpotter/infrastructure/llm/base.py` (`LLMResponse`), `openai_compat.py`, `reuse_cache.py`,
  `spend_book.py` (`Admission`), `steps.py` (one step), one step home.
- link 6: `promptpotter/domain/money_fold.py`, `promptpotter/domain/spend_rollup.py`,
  `promptpotter/domain/records/money.py` (`ReplayMetered`), `promptpotter/domain/cycle_state.py` (:1045 alone),
  `promptpotter/infrastructure/llm/telemetry.py` (`emit_replay_usage`), `spend_book.py` (`file_replay`),
  `reuse_cache.py`, `openai_compat.py` (one def: a request's bound, unsent), `sample_measurement.py`,
  `promptpotter/application/bench/llm_call.py` (:256) and `promptpotter/application/scoring/judges/call.py` (:41)
  only where the cache's signature moves them, `promptpotter/domain/run_handles.py` (:28), `steps.py` if L moves.
- **SHARED with chains beside you (your defs named; any other def there is theirs):**
  - with **r02b** (four paths): `application/inner/spawn.py`: you own only `run_inner_cycle`'s `data` dict literal
    and its comment (:377-386). `application/maintenance/steps.py::STEPS`: each chain appends its own rows at the
    tail and touches no other; the lander re-chains the from-keys. `docs/concepts/l4.md`: r02b's; you edit nothing
    there. `tests/edges/step_homes/88d7a519e9b05eae/`: r02b's home writes `projects/`, `.inner/` and `jobs/` there
    and **h10b**'s `optimizers/gepa/pipeline.yaml`. One key holds one tree, so your link-4 home adds to it only
    `projects/<your leg's project>/…` and `.inner/<your leg's inner campaign>/…` for ONE outer row, under the names
    your `l4-pin` build gave them. On a fresh fetch print
    `git ls-tree -r --name-only origin/wip/r02b origin/wip/h10b -- tests/edges/step_homes` (each ref that
    exists): a path either holds that yours would write stops link 4, named. Links 5-6's homes sit under keys
    only your arc has: no one shares them.
  - with **r10b**, if it runs beside you: `connectors/harbor.py`: you own only the defs link 3 names.
- **NOT in the set:** the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`); `tests/edges/test_landing_steps.py` (h10b's this
  wave: a step fact you would add goes in a NEW file only if § Proof admits it; it does not);
  `application/inner/**` but the lines above; `webapp/**`, `application/views/**` (r24e's).

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`: the default is none). The judge is the holdout: link 4 turns
  `a_replayed_outer_cell_is_metered` green; `a_send_never_bills_past_its_hold` stays green on every leg at every
  link (an under-hold is the silent money loss); link 1 is read off `potter/capped` and, once h16c lands, off its
  `capped-room` legs (the lander's check 2). Links 4-6 each owe a **step home** where no committed home bites their
  step (`tests/CLAUDE.md` § Step homes): the smallest tree the step reads, written by the code at the key the step
  leaves, bytes untouched after; `tests/edges/test_step_homes.py` walks it.
- **The holdout is not yours.** Where a judge file calls a def you change the signature of (`SpendBook.fits`,
  `emit_replay_usage`): `git grep -n "\.fits(\|emit_replay_usage(" -- tests scripts` at base (no judge file hits);
  a hit in a judge file is a re-point hunk, named in the commit body, and nothing else there moves. A hit under
  `tests/edges` or `tests/rules` is yours to re-point; a fact that pinned the door's refusal on holds out with
  settled room left is deleted with the mechanism, named.
- **At the tip:** common.md § Proof at the tip, with `--against <BASE>` and `--digests` both sides.

## Symptoms at BASE (read before link 1)
1. `spend_book.py::SpendBook.hold` (:402-420) refuses through `refuse_unless_room` (:466-475) on `_room` (:376-387),
   whose `left` subtracts every hold out (`count.out`): a cell planned under a cap since lowered is refused with
   settled room left and ENDS the run (`potter/capped`'s terminal, § ROWS IT CLOSES), where the stop read
   (`SpendBook.exhausted`, :363-374, settled spend alone) would have let it go on.
2. `_admits` (:176-181) reads `left < 0` before `each`: a send that asks nothing past the hold enclosing it
   (`_past_cells`, :439-453, gives `each == 0`) is refused when OTHER holds pass the room, so a send inside an L4
   inner run is refused on another inner run's job hold though its own job's hold was admitted for it.
3. `turns.py::_ScoringPhase.wait` (:585-593) raises the door's refusal when nothing of THIS phase is out and
   `affordable()` is 0, whoever holds the room (the bench, a catch-up, another phase of the job).
4. `SpendBook.fits` (:390-400) reads this book's `_room` alone while `hold` walks `_levels` (:455-464): an L4 inner
   walk plans cells its root's book then refuses.
5. `spend_book.py::reserved` (:627-639) says its bound is "the run a cell DECLARES, never its worst case" while D1
   names it the worst case its caps declare: one docstring, two readings.
6. `harbor.py::_sent_spend_bound` (:429-445) holds `max_turns × (1 + 3 summaries)` sends, each reading the model's
   WHOLE window (`capabilities.py::sent_llm_bound`, :200 `input_tokens=window`): $1.01 a cell on `qwen3.7-flash`
   against about $0.0004 billed. `_AgentModel.get_model_context_limit` (:1113-1114) hands terminus-2 that window, so
   nothing the node declares bounds an episode's context.
7. `inner/spawn.py:385` returns no `step_tokens` ("bills the cell twice"), though `backend.py::_in_process_cell`
   (:465-470) admits nothing for a connector whose `cell_bound` is `None` (`sample_measurement.py:270`), so
   `scoring/walk.py:406-408` files no replay part for a banked outer cell. `proxies.py::_FACT_OF_KEY` (:74-75)
   reports the inner bill as `cost` / `tokens` instead: a sum with no price read, which no replay can file.
8. After r16's link 4 a banked reply's `cost_usd` `None` means both "our rate prices every token" and "a send may
   have billed, its bill and tokens unknown" (`reuse_cache.py:115-130` prices the second at our rate on the answered
   sends' tokens). A cell row may be the same where `backend.py::_post_once` (:393-409) resends a dropped POST:
   not built here (§ Questions 1).
9. `spend_rollup.py::metered` (:414-420) meters an unpriced replay `0.0` (`0.0 if usd is None`) through
   `money_fold.py::MoneyFold._replayed` (:407-420), with no hold to keep it: a `search_incurred` cap counts it free.
   `cycle_state.py:1045` folds an unread `reserve_usd` as `0.0`. `money_fold.py::MoneyFold._cost_of` (:456-460)
   counts an overshoot on a raw `past > was`, a float residue included.

## The keys
- **L (landing key):** unmoved at links 2-3; at link 1 only if the new `SendWaiting` record kind moves it (then
  one step, a `None` translator: no line written before holds the kind). **Link 4 moves it** (`InnerCellFacts` loses two fields; an outer row's
  report loses two keys and gains `step_tokens`): one step, a pure translator (§ Link 4). **Link 5 moves it**
  (`LLMResponse` gains a field): one step, which clears the reuse caches (§ Link 5). **Link 6 moves it** if `ReplayMetered`
  gains a field: one step whose translator is `None` only where every line written before reads as the new shape's
  default; say which. Check at every link: `python scripts/build_specs.py`; name old → new key per link.
- **T (`--digests`): expected unmoved.** At base (r16's report): `estimator e0fa60466fbdbb3b`, `treatment:capo
  0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`, `gepa d3748ff6df94af4d`, `levi 17e3ff89e80866a3`, `potter
  10e1bcb7f16170d4`; re-read them at your base. A moved treatment digest voids every banked L4 outer cell: name it,
  old → new, and go on (a key move never defers a root).
- **P (`SERVED_CONTRACT`):** link 4 moves it where `InnerCellFacts` is served (`sent_usd`, `tokens` leave):
  regenerate (`python scripts/build_ts_types.py`), never hand-merge; name old → new. A webapp read of either field
  (`git grep -n "sent_usd\|inner.*tokens" -- webapp/app webapp/lib`) is r24e's file: stop link 4, named.
- **B and the legs, under `gate.py --against <BASE>`** (a change to what an optimizer DECIDES, named for the
  operator before it runs; the stub repeats it):
  - **Link 1 moves `potter/capped`** (decisions, requests, derived): at base its search ends on the door's refusal
    with two calls out and about $0.0077 of settled room; after, the blocked cell waits, the search sends on (one
    cell at a time near the cap) and ends on the stop read once what settled reaches the $0.2207 cap. More backend
    cells, the same stop reason (`spend_budget`), another detail line. potter's behaviour key moves if that leg
    feeds it: name old → new. `potter/capped-unmeasured` (its terminal at base is the stop read's: `the cycle's
    $0.775 share counted $0.103 billed + priced at our rate, $0.675 unreported …`), `gepa/capped`, `capo/capped`,
    `capo-pobb`, `levi`, `controlled`, `nested`: expected UNMOVED (each stops on the stop read at base; no stored
    leg but `potter/capped` holds `in calls still out` in a terminal line). The legs'
    `tests/journeys/test_spend.py` capped fact must stay green on the moved leg; red there stops link 1.
  - **Link 2:** may move the ORDER of inner sends on `potter/l4-pin`, `l4-authored`, `l4-replayed` and `nested`
    where the root's book binds before the inner's; decisions expected unmoved (no L4 leg runs near its root's cap).
    A moved decision there stops link 2, named.
  - **Link 3:** no leg reaches an agent episode: every leg UNMOVED.
  - **Link 4:** `potter/l4-replayed` (derived, and the red turns green); every L4 outer row's banked shape
    (`l4-pin`, `l4-authored`, `nested`: derived moves; `cost` reads the same figure off `step_tokens`). **A
    REQUEST moves, named for the operator:** an outer row now holds `step_tokens`, and
    `potter/dispatch/injections/panels.py:489` (`_verifier_outcome`) prints a cell's "Nk tokens" into the outer's
    optimizer prompt from them: on each L4 leg that renders that panel the outer's requests gain that figure, and
    what the outer's optimizer answers may move with it. That one move is expected and named leg by leg; any
    other moved request or decision stops link 4.
  - **Links 5-6:** the legs h16c adds turn green; `potter/healed` (its banked replies with a `null` cost: 11 at
    base) and `potter/capped-unmeasured` may move derived files. Decisions on existing legs expected unmoved; name
    each that moves.

## What the planner trialled, and what it did not
- **Read off stored legs (the desk's own builds, no code changed):** every stored entry's ledgers scanned for a
  refused send (6,462 files): `potter/capped` alone ends on the door's refusal with calls out, on all four stored
  potter builds, the newest (it holds `forked-drifted`, so h16b's links 1-2) included; `capped-unmeasured`,
  `gepa/capped` and `capo/capped` end on the stop read. h16b's clause (d) re-derived from `_admits` and the
  report's figures (§ What D1 does NOT change). Link 4's read off a stored `l4-pin` book (§ Link 4): that build
  predates r16 (unrounded sums), so its figures are re-read at your base. That book's 1,108 metered replays are
  all cells (`backend` 996, `bench` 112, each `reported`): no leg replays a metered optimizer reply.
- **NOT trialled: every link as code.** Link 1's door was not built in a scratch tree, so its leg moves are
  predicted from the stored terminal lines, not measured: the count of extra cells `potter/capped` sends, and
  that no L4 leg waits where it refused nothing at base. Links 5-6 are untrialled; each opens on a first step or a stop-if for that reason. Treat a prediction the
  build contradicts as a stop, never as a number to match.

## Order
Census (no commit), link 1 (the door: D1), link 2 (the planner: D1), link 3 (D2), link 4 (D3, the frozen red), then
the h16c check, link 5 (D6) and link 6 (D5) as one unit. Links 1-2, 1-3, 1-4 and 1-6 are each a landable green
prefix; 1-5 is not (an unread replay would meter `0.0` until link 6).

## Census (no commit; its output opens the report)
- Each row's re-test at base: `potter/capped`'s terminal detail (print it); the frozen red's line; r16's link 3
  clause 2, which r16 could not run (`scoring/turns.py` was outside its set): under a `RunScope` binding a spend
  book and no account, a remote cell scored on a `holds_own_sends=False` connector is admitted. Print it; a red is
  a Symptom line, not a link.
- Every caller of the two admission doors, printed, each with the ticket or slot it is entered inside:
  `git grep -n "admitted(\|reserved(" -- promptpotter` (at base: `backend.py:388,468,470`, `openai_compat.py:378`,
  `dspy_module.py:141`, `protocol.py:135`, the two defs; `.hold(` has no production caller but
  `spend_book.py:634,684`). A caller that takes a ticket or slot around a door outside link 1's three sites stops
  the census, named.
- Every reader of what an outer row GAINS at link 4, printed, each with what an outer row now shows it:
  `git grep -n "from_step_tokens\|\.step_tokens" -- promptpotter` (at base: `potter/dispatch/injections/panels.py:489`,
  a request; `scoring/formula/compiler.py:238`, `input_tokens` / `output_tokens` in the formula namespace: print
  whether the outer's formula names either, a decision moving by it stops link 4; `domain/dashboard_fold.py:76`,
  `domain/results_health.py:66,79`, `views/measurement_log.py:104`, `views/render/sample.py:59`: served readings
  of an outer cell's tokens and cost, r24e's files, read not edited; `proxies.py:140`).
- Every reader of what link 4 removes, printed: `git grep -n "sent_usd\|\.tokens\b" -- promptpotter/domain/l4 promptpotter/application/inner`,
  `git grep -rn "\"cost\"\|'cost'" -- promptpotter/application/evidence promptpotter/application/bench`, and
  `git grep -n "InnerCellFacts" -- promptpotter webapp`. Each hit is in link 4's set or reads the `cost` CHANNEL
  (`fitness_fold.py::cell_channels_of`), which keeps answering. A reader of the report KEY outside the set stops
  link 4 before it starts, named.
- `python scripts/offline_run.py --digests` and `python scripts/complexity_ledger.py`'s `package_lines`,
  `test_lines`, `test_facts`.

## Link 1: only the stop read refuses a send that settled spend has room for; a send held out by other holds waits (D1)
**Wrong (at base):** Symptoms 1, 2, 3, 5.
**Owns:** `spend_book.py`: `_admits` (:176-181), `SpendBook._room` (:376-387), `.hold` (:402-420),
`.refuse_unless_room` (:466-475), `reserved`'s docstring (:627-639), one new def `SpendBook.reading` and one new
module def `room` (below); the three sites that take a ticket or a slot around the door, each with its order:
`openai_compat.py:372-380` (`backpressure.send()`, then `window_slot(...)`, then `admitted`),
`backend.py::_post_until_answered` / `_post_once` (:369-388: `backpressure.send()`, then `admitted`),
`backend.py::_in_process_until_admitted` (:355-367: `backpressure.send()`, then the machine slot, then
`_in_process_cell`'s `reserved` / `admitted`, :465-470); `turns.py::_ScoringPhase.wait` (:585-610); one record
(`promptpotter/domain/records/money.py`) and its fold arm (`promptpotter/domain/cycle_state.py`).
`dspy_module.py::_admit` and `protocol.py::container_send` are NOT edited: they send inside a cell's reservation,
and a holder never waits (below).
**RE-PLANNED after the critique (the first plan made the door itself async and awaited inside it):** the door is
entered INSIDE a backpressure ticket, a rate-window slot or a machine slot at all three sites, so a wait inside it
would keep them while it waits, and a cell's reservation it waits on needs those very tickets for its own sends:
a wait that never ends. So the door stays the one SYNC door and never waits; the wait sits BEFORE any ticket or
slot is taken, reads the same def the door reads, and a send that loses the room between the wait and the door
gives its ticket and slots back and waits again.
**The decision (one rule, ONE def, `SpendBook.reading(bound, label, paid_by=…)` → admit, wait or refuse; at each
level `_levels` yields, on each axis the level bounds):**
1. **Settled room is gone → refuse.** `limit.less(count.counted)` read through `usd_room` (tokens: `<= 0`) is the
   reading `SpendBook.exhausted` takes; where it is gone the door refuses with today's words (`_refusal`). The
   bench's set-aside is in `counted` (never in `out`), so a send it blocks is refused, never made to wait.
2. **The send asks nothing new → admit.** Where `_past_cells` leaves `each == 0` on that axis (its cell's
   reservation or its job's hold already holds it), it is admitted whatever other holds are out. (Base refuses it
   on `left < 0`: Symptom 2.)
3. **Room is left past the holds out → admit**, as today (`_admits`: one send while any is left; the reserve by
   its count).
4. **Settled room is left and only other holds out fill it → wait, on the book's OWN level alone, and only an
   asker that holds nothing.** `reading` answers WAIT there. It answers REFUSE, as today, where the wait could
   wait on itself: on an ENCLOSING level (a nested run's send read against its spawner's book with `each > 0`: a
   sibling run may wait on it); for the reserve (`reserve=True`); and for a send made inside a cell's reservation
   that asks past it (`run_scope().reservation` is set and `each > 0`: its own reservation is a hold others wait
   on, and two such cells would wait on each other).
- **Where the wait sits (one def, `spend_book.py::room(label, bound, *, paid_by)`, async):** it reads `reading`
  for the SAME bound and label the door will read: `filed(label)`, and for a call `book.expected(bound,
  label.node)` as `Admission.__init__` holds it (:684-686; under `overshoot` the raw bound would answer WAIT where
  the door admits); a reservation reads the raw bound, as `reserved` does. REFUSE raises the door's refusal
  (`_refusal`'s words); WAIT awaits `io.py::rung_until` whose subjects are the account's book (`ChargeBook.path`;
  every bill, release and hold rings it: `read_model.py::Log.append`) AND `*pause.rung_by` (its `take` answers on
  `pause.pause_requested()` too, and a pause then raises the cancel a held wait raises; as `backend.py:163-164`),
  through `send_pacing.py::_held` (its time is given back, no send deadline fires on it; `_held` reads the pause
  only BEFORE it awaits, which is why the pause's subjects are in the wait itself), and reads again; ADMIT
  returns. No clock, no poll (`infrastructure/CLAUDE.md`: a wait is woken by the
  write). Each of the three sites awaits it as the FIRST thing in its resend loop, before `backpressure.send()`:
  `openai_compat.py` at the top of its `while True` (:372), `_post_until_answered` before each `_post_once`
  (:373-374), `_in_process_until_admitted` at the top of its `while True` (:355) where `bound` is not `None`. A
  waiter therefore holds no ticket, no window slot, no machine slot and no hold.
- **The door stays sync and is the one writer** (`SpendBook.hold`): it reads `reading`; ADMIT writes; REFUSE
  raises; WAIT (another send took the room between `room` and the door) raises `HeldOut`, an internal signal that
  is no refusal and no `ErrorCategory`. The three sites catch it OUTSIDE their `async with` (the ticket and slots
  are given back first) and go round their loop to `room` again: `_post_once` returns `_Resend(0.0)` on it.
  `HeldOut` escaping any other caller is a bug: `dspy_module.py::_admit` and `protocol.py::container_send` cannot
  see it (rule 4 refuses for them). `admitted`, `reserved` and `Admission` keep their sync shape: no edge file
  that opens the door by hand changes.
- **Why the wait ends:** a hold is written only inside its ticket and slots, so every hold out is (a) a send in
  flight, which closes on its reply; (b) a cell's reservation, whose own sends ask nothing new (rule 2), take
  their tickets from waiters that hold none, and which is released at its cell's exit; or (c) a spawned run's job
  hold, whose sends never wait at this level (rule 4). None needs anything a waiter holds. The throwaway prints
  it: a waiter's task holds no ticket, slot or hold (`Backpressure._out`, the limiter's slots and the book's open
  holds read while it waits).
- **A wait is reported (a state the system can enter, so it is filed):** `room` files ONE line per SEND when it
  first waits, never again on a re-wait after `HeldOut` (the site's loop carries that it has filed): a
  `CycleRecord` in `domain/records/money.py` (name it `SendWaiting`: an id of the waiting send, the node, the
  kind, the hold ids out it waits on and what they hold), on the CYCLE's ledger through `ledger.py::append_record`,
  NEVER the account book (`ReplayMetered` there is a `ChargeLine`, :281: a line on the book would ring every
  waiter, each of which would read and file again). `CycleState` takes it into the narration a person reads the
  round by (one arm; a kind no fold takes refuses the wiring), and the state CLOSES in the fold on the first of:
  that send's own ledger line (its `TokenUsageRecord`, by the same id or node and order: say which join), its
  refusal (the run's stop), or its phase's end; print a fold of the throwaway entering and leaving "waiting".
  Where `build_specs.py` moves the landing key for the new kind, the step is a `None` translator (no line written
  before holds the kind): name old → new.
- **A hold whose holder died ends through the existing path, never a timeout:** `money_fold.py::Money.leased`
  (:161-181) reads every open hold under a root whose job ended (`holders.py::in_flight`) as holding nothing, and
  `SpendBook._out` (:287-301) skips a hold its closed job left open (`money.holding`). Every book read already
  goes through it (`wallet_store.py:199`: `money_on(path).leased(…hold_released…)`, which reads the producer's
  kernel lock, filed end or not), so `reading` needs no call of its own. A send of THIS live job killed mid-flight inside one process cannot exist (its task's exit closes
  its admission); a resumed job is a new process under a root whose earlier job ended. **Stop-if:** a hold a
  dead process left under a job that still reads live is counted in `out` (print the hold and its job): stop link
  1, named: the sweep that ends such a job is the root, not a clock here.
- `turns.py::_ScoringPhase.wait`: where nothing of this phase is out and `affordable()` is 0 it asks the SAME def
  (`book.reading` for its cell's bound): WAIT adds one poll to `polls` (`rung_until` on the book until the reading
  changes); REFUSE raises the door's refusal, as today. It spells no rule of its own: after link 2 a full
  ENCLOSING level reads REFUSE there too (rule 4), never a wait on a sibling run. Its comment (:590) says so.
  `refuse_unless_room` keeps one job: raise the refusal `reading` decided.
- `reserved`'s docstring: the bound is the worst case its node's caps declare (D1), a hold its sends draw on.
  `SpendBook.expected` (:422-437, the `overshoot` switch, calls only) is unchanged and named in the commit body:
  a reservation is no call, so the mean of a node's calls does not size it.
- `infrastructure/llm/CLAUDE.md`, one line under § LLM client: "**The hold door refuses only where settled spend
  leaves no room** (`spend_book.py::SpendBook.reading`, the one def the door, the wait and the planner's phase
  read): a send held out by other sends' holds waits for the book's next write BEFORE it takes a ticket or a slot
  (`room`), never inside one; a hold is the worst case its node's caps declare."
**Probes:** `git grep -c "async def room\|def reading" -- promptpotter/infrastructure/llm/spend_book.py` **nothing →
2**; `git grep -c "await room(" -- promptpotter` **nothing → 3 over two files**;
`git grep -c "async def hold" -- promptpotter/infrastructure/llm/spend_book.py` **nothing → nothing** (the door
stays sync); `git grep -c "rung_until" -- promptpotter/infrastructure/llm/spend_book.py` **0 → 1**; after the build, no stored leg's terminal `run_phase` detail holds `in calls still out` (a throwaway
scan of the legs' `cycle_events.jsonl`; at base: `potter/capped`, 1).
**Proof:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`: green but
the frozen red. `potter/capped`'s terminal detail printed at base and here: here it is the stop read's (`the cycle's
$… share counted …`), `spend_budget`, inside a round. A throwaway (never committed), printed: under one book with a
usd share, two sends out whose holds pass the room and settled room left, a third send's `room` awaits, files its
`SendWaiting` line, and holds no ticket, slot or hold while it does; closing one at a bill that leaves room admits
it; closing one at a bill that spends the room refuses it with `_refusal`'s words; a third and a fourth waiter
released by one write: one is admitted, the other's door raises `HeldOut` and it waits again. A second throwaway:
one cell's reservation out filling the room, the model's backpressure narrowed to one ticket, a waiter beside it:
the reserved cell's sends take the ticket and the waiter is admitted at the cell's exit (the critique's case).
A refusal after a wait says what the door then read: `_refusal` is computed at the refusing read.
**Gate:** § The keys, link 1. **Stop-if:** any leg but `potter/capped` moves a decision or a request (the new
`SendWaiting` line moves derived files on a leg that waits: named, expected on `potter/capped` alone); the capped
fact (`tests/journeys/test_spend.py`) reads red on the moved leg; a leg hangs (print the holds out and what holds
them, stop on the green prefix); a caller takes a ticket or slot around a door outside the three sites;
`SendWaiting` cannot be taken by `CycleState` without a served model gaining a field (P moves: regenerate, name
it; a `webapp/` or `application/views/` edit is r24e's: stop).
**Parity:** the door is the one every entry point's sends pass; no adapter admits beside it.
**Report lines (the lander's):** § R16β row 1's re-test reworded as § ROWS IT CLOSES says; the h16b row answered.

## Link 2: the planner reads every level the door refuses on (D1)
**Wrong (at base):** Symptom 4.
**Owns:** `SpendBook.fits` (:390-400) and its holders: `turns.py::_ScoringPhase.affordable` (:273-277) and its six
readers there (:489, :551, :567, :575, :589, :755), none of which changes.
**The decision:** `fits` is the least count over `self._levels(kind)`: each level's `_room` with the kind that level
files the cell as and the bound `_past_cells` leaves for it, by link 1's rules 1-3 (a level whose room other
holds fill plans 0; whether the phase then waits or stops is `SpendBook.reading`'s answer, read by
`turns.py::wait` since link 1, never a rule of the planner's). A root book has one level, so it reads what it
read. `fits`' docstring says it in one sentence; the `kind=None` reading (every side, every hold) stays as it is.
**Probes:** `git grep -c "_levels(" -- promptpotter/infrastructure/llm/spend_book.py` **2 → 3**.
**Proof:** a throwaway, printed at link 1 and here: an inner book with room under a root book whose room other
holds fill: `fits` returns ≥ 1 at link 1 and 0 here, and the phase's `wait` raises the refusal (rule 4), never
polls. The row's `money_on` count (§ ROWS THAT STAY), printed.
**Gate:** § The keys, link 2. **Stop-if:** a decision moves on any leg; `fits` cannot name the bound a level asks
without the hold the cell would draw on (`draws_on` needs the run's reservation): say what it lacks and stop.

## Link 3: an agent episode is held at the context limit its node declares (D2)
**Wrong (at base):** Symptom 6.
**Owns:** `harbor.py::_TERMINUS_KEYS` (:119), `_sent_spend_bound` (:429-445), `_Episode.window` (:927-928, built
:975), `_AgentModel` (`__init__` :1038-1047, `get_model_context_limit` :1113-1114);
`capabilities.py::sent_llm_bound` (:181-200) and its holders (`git grep -n "sent_llm_bound(" -- promptpotter`:
harbor, dbllmbench and dspy_module at base; the other two pass no limit and read what they read).
**The decision:** `nodes.agent.config` may declare `context_limit` (an int, tokens), read beside `max_turns` off
the node's backend keys. `_sent_spend_bound` hands it to `sent_llm_bound(..., context_limit=…)`, which sizes each
attempt's input on `min(window, context_limit)` (the model's window where none is declared, as today; a limit
past the window is refused as an operator input fault, before a cell is bought). The episode carries that same
figure (`_Episode.window` becomes the limit the episode runs under, renamed `context_limit`, its comment saying it
is the declared limit, else the card's window), and `_AgentModel.get_model_context_limit` returns it, so
terminus-2 summarizes against the limit the hold was sized on. **The adapter enforces it itself:** `_AgentModel`'s
send (:1034-1142) halts the cell on a request whose input passes `context_limit`, before it is sent, as
`dspy_module.py::_count_call` halts a program past `max_calls` (the same failure shape and category: read it
there); what the agent does with the figure is its own, what leaves is ours. Count the input as
`sent_llm_bound` sizes it (the same estimator, so the hold and the halt read one number). It is
no key terminus-2 takes: it must not ride into the agent's own kwargs (`_TERMINUS_KEYS`' readers; print where the
keys go and keep it out of the trial's `agent.kwargs`). It is a node config key like `max_turns`: in the cell's
identity (it changes what the agent reads), never a search axis: where `max_turns` is fenced from the proposer
(`git grep -n "max_turns" -- promptpotter`), `context_limit` is fenced the same way, in that same list (at base no file but `harbor.py` names `max_turns`: then
none is owed).
`docs/operations/datasets.md:44` gains it beside `max_turns`. `harbor.py:1109`'s `cost_usd=reply.cost_usd or 0.0`
stays (Harbor's own tally, a third-party float no bill reads; its comment says so): named in the commit body.
**Probes:** `git grep -c "context_limit" -- promptpotter/connectors/harbor.py` **0 → ≥4**;
`git grep -c "context_limit" -- promptpotter/infrastructure/llm/capabilities.py` **0 → ≥2**.
**Proof (a throwaway, printed, no paid call):** `_sent_spend_bound` on #100's node config (`max_turns`, its
`max_tokens`, `qwen3.7-flash`'s card) with no limit and with `context_limit: 16000`: the two `LLMSpendBound`s and
the dollar bound each prices to (`sample_measurement.py::cell_bound`); the row's "$1.01" beside the new figure.
A second throwaway: an `_AgentModel` with `context_limit: 16000` handed a request past it halts, sends nothing.
**Gate:** every leg UNMOVED. **Stop-if:** terminus-2 reads its context limit somewhere `get_model_context_limit`
does not reach (it then never summarizes and every long episode halts: stop, named). That check reads
terminus-2's source, which needs the `harbor` extra (`pyproject.toml:97-113`) in your env: where it is not
installed the checklist item is `NOT RUN: harbor extra absent`, never a guess, and you install nothing.
**Report lines:** row 2's re-test stays the lander's paid check, with the `context_limit` the definition should
declare for `--max-usd 0.50` to send its origin cells, computed from the throwaway.

## Link 4: an L4 outer row carries its inner campaign's bill as `step_tokens` (D3; the frozen red)
**Wrong (at base):** Symptom 7.
**Owns:** `spawn.py::run_inner_cycle`'s `data` dict (:377-386); `proxies.py::_FACT_OF_KEY` (:67-77),
`INNER_REPORTED_KEYS` (:87-94), their assert (:95-98), `inner_cell_report`, `inner_facts_of`, `inner_cell_facts`
(:207-208); `inner_facts.py::InnerCellFacts.sent_usd` / `.tokens` (:58-61) and every reader the census printed;
`sample_measurement.py::emit_replayed_step_tokens` (:170-187) and `_reported_usage` (:313-325); one step.
`_billed_steps` (:151-152) is NOT edited: `_step_parts` (:166) reads it for LIVE bills too.
**The decision:**
- `run_inner_cycle` returns `step_tokens`: one `StepUsage` per inner node that sent, built from the bill the cell
  already holds, `result.spend.by_node` (the `SpendRollup` whose `sent_usd` is today's `cost`; a node's bucket sums
  its kinds, so an inner `backend_cell` step holds its search and bench cells alike). Per node: its token counts;
  `cost_usd` = the bucket's reported sum (`used_usd`) where every call of the node reported one
  (`rate_priced_usd == 0` and `unpriced_tokens == 0`); where any was priced at our rate, no `cost_usd`, and the
  node's model and provider so the row's own stamp prices it; where any part is unpriced,
  `unreported_attempts` ≥ 1 (an unknown part makes the sum unknown, r16). The comment at :385 goes (it was wrong:
  nothing admits an outer cell's reply). Nothing else in `spawn.py` changes.
- **Read by the planner off a stored `potter/l4-pin` book (29 outer rows, six printed):** each row's `cost`
  ($0.00072) equals the account book's bills for the inner campaign it names, by node: `l1_critique` $0.00036 and
  `l1_generate` $0.00036 (`optimizer`, `reported`), `backend_cell` $0.0 under `backend` and under `bench`
  (`reported`); every row's `step_tokens` is empty at base (no estimated entry is laid for an outer node).
- **First step (before any other edit):** on `potter/l4-replayed`'s first campaign print, per outer row,
  `result.spend.by_node`'s sums beside the judge's own sum (`served_leg.py::a_replayed_outer_cell_is_metered`'s
  last clause: $0.0036 over the 5 rows, backend $0.00288 + bench $0.00072). Unequal on any row (a resumed inner
  campaign whose earlier cycles the rollup leaves out): stop link 4, named, with both figures.
- **The row's stamp must keep the price** (`sample_measurement.py::_reported_usage`, :313-325): it overwrites each
  step's provider with the OUTER's pair for that node name and restamps `rate_priced_usd`, so an inner node the
  outer configures no pair for (an inner dataset's own node) would lose its rate. Decision: a step keeps its own
  provider where `pairs` holds no pair for its node (the configured pair still wins where there is one: "the
  provider we configured billed us"). Print which inner nodes of `l4-pin` the outer's `pairs` names. **Stop-if:**
  any leg's derived moves by that edit (a remote backend reporting a node its pipeline does not configure): undo
  it, file such steps with `unreported_attempts` (price unknown) and say in the report that rate-priced inner
  nodes replay unread.
- `cost` and `tokens` leave the report: `_FACT_OF_KEY`'s two rows, `INNER_REPORTED_KEYS`' two names and
  `InnerCellFacts.sent_usd` / `.tokens` go; the `cost` and `tokens` CHANNELS answer off `step_tokens`
  (`fitness_fold.py::_step_cost`, `_step_tokens`), as for every other connector. `proxies.py:66`'s comment ("no
  node usage prices an inner run") goes.
- `emit_replayed_step_tokens`: a step whose `unreported_attempts` is not 0 files its part `unread` (price unknown:
  `CallPrice(read="unread", usd=None)`), whatever it reported. A step that counts no token is kept on the REPLAY
  path alone (inside `emit_replayed_step_tokens`: it walks the row's steps itself where one has
  `unreported_attempts`); `_billed_steps` and the live `_step_parts` read what they read, so no live cell files a
  zero-token part. (One rule with link 5: a banked answer with a send that closed unread replays unread.)
- **The step** (`steps.py::STEPS`, from your base's key to the key `build_specs.py` writes): for each archive cell
  line whose `cell_report` holds the recursion's report (`INNER_FACTS_KEY`) and `cost` or `tokens`: drop the two
  keys and file `step_tokens` with ONE step under the row's `terminal_node`: `unreported_attempts: 1` (so it
  replays UNREAD, as D3 decided: its bill by price read is unknown) and `rate_priced_usd` = the row's old `cost`
  (the measured figure stays readable on the `cost` channel, labelled ours, never a reported bill). A row with no
  `terminal_node`, or a report it cannot read, refuses the landing, named (`decisions.md` § 0011). **Decided
  (operator, 2026-12-16):** the old `cost` is kept as that one step's OUR-labelled figure, and it is a FLOOR, not
  a price: it was `SpendRollup.sent_usd` (`domain/spend.py:492-493`: reported plus our-rate), which leaves out
  what the inner run's unreported bills may have cost; `unreported_attempts: 1` makes every sum over the row read
  unknown, and the step's comment says "at least". The old `tokens` total has no input/output split: it is
  dropped, COUNTED by the step, the count in the report.
- **What an older row then does, as decided (D3, never softened):** it replays UNREAD. Under a dollar ceiling that
  prices replays (Compare), link 6 refuses an unread replay whose node declares no bound, so a Compare-capped
  campaign replaying a pre-landing outer row stops `no_rate`. Say so in the report's CHANGELOG line.
- **The step home:** check out your link-4 parent, run `python scripts/offline_run.py --optimizer potter` for the
  `l4-pin` leg, commit under `tests/edges/step_homes/<the key you leave behind>/` the smallest tree holding one
  banked outer row; `test_step_homes.py` walks it through your step (it counts 1 or more).
**Probes:** `git grep -c "No .step_tokens." -- promptpotter/application/inner/spawn.py` **1 → 0**;
`git grep -c "sent_usd" -- promptpotter/domain/l4` **`inner_facts.py:2`, `proxies.py:2` → nothing**; `git grep -c "\"cost\"\|\"tokens\"" -- promptpotter/domain/l4/proxies.py`
**4 → 0**.
**Proof:** the frozen red green (`python -X utf8 -m pytest tests/journeys/test_served_leg.py -q`); on `l4-pin` one
outer row's `cost` channel printed at link 3 and here: equal within 1e-9.
**Gate:** § The keys, link 4. **Stop-if:** the first step's; a decision moves on an L4 leg, or a request moves by
anything but `panels.py:489`'s token figure (the `cost` term read another figure: print both); `_reported_usage` cannot keep a node's price (it overwrites the provider
from the OUTER's `pairs`): say which node lost what; a webapp file reads a removed field.
**Report lines:** the row struck; the reworded line for `docs/concepts/l4.md` where it names the `cost` report key
(r02b's file: the lander places it); CHANGELOG § below.

## Link 5: a banked answer records its sends that closed unread, and its replay reads unread (D6; WAITS-ON h16c)
**Wrong (at base):** Symptom 8.
**Owns:** `base.py::LLMResponse` (:111-144); `openai_compat.py`'s booked accumulator (:371 and its adds) and
`_llm_response`; `spend_book.py::Admission.close` (:716-724); `reuse_cache.py::LLMReuseCache.answer` (:115-130);
one step; one step home.
**The decision (D6 as decided: a banked REPLY; a cell row is § Questions 1, never built here):**
`LLMResponse.unread_sends: int`, how many of the call's sends left and closed with their bill unread
(`Admission.close`'s `reported is None and outcome.may_have_billed`, and a reply whose `ReportedSpend.unread` is
set). `Admission` says whether its close was unread; the client counts them over the call's sends beside
`cost_usd`. `LLMReuseCache.answer`: a banked reply with any replays `unread` (`CallPrice(read="unread",
usd=None)`), whatever `cost_usd` it holds; with none, as today.
- **The step:** `LLMResponse` is filed in the reuse caches, so L moves. No translator can tell an old entry's
  `None` cost apart, so **the reuse caches are CLEARED by the step** (`optimizer_reuse`, `judge_reuse`: the
  operator's word, D6, 2026-12-16): it deletes their entries, counts them, and the dry run lists the count; no
  reader of an old entry stands. Print every place an `LLMResponse` is filed
  (`git grep -n "LLMResponse" -- promptpotter/infrastructure/data_root.py promptpotter/application/maintenance`):
  `data_root.py:47,342` (`_REUSED = TypeAdapter(LLMResponse)`) IS the reuse caches' own home, the one the step
  clears; any OTHER filed home is not covered by the operator's word: stop link 5, named. Say in the report how many
  entries the step home's walk cleared.
**Probes:** `git grep -c "unread_sends" -- promptpotter` **nothing → ≥3 files**. **Proof:** h16c's
`a_replay_of_a_dropped_send_reads_unread` green on its leg where it exists; r16's link-4 throwaway (2) re-run,
printed at link 4 and here: the replay
of a call whose first send dropped reads `unread` (r16's tip: `unread` only where no rate priced the model).
**Gate:** § The keys, links 5-6. **Stop-if:** h16c's rule needs a reading this decision does not give (print the
rule's line; stop, r16c's); a second reader of an old reuse-cache entry exists; `potter/healed`'s 11 banked `null`
replies move a decision.

## Link 6: a replay of unknown price meters at the most its node's caps allow, served unpriced (D5; WAITS-ON h16c)
**Wrong (at base):** Symptom 9.
**Owns:** `records/money.py::ReplayMetered` (:310 region); `money_fold.py::MoneyFold._replayed` (:407-420) and
`_cost_of` (:456-460); `spend_rollup.py::metered` (:414-420); `telemetry.py::emit_replay_usage` (:107-116) and its
two callers (`reuse_cache.py:116`, `sample_measurement.py:173`); `SpendBook.file_replay` (:549-552) and
`run_handles.py:28`; `cycle_state.py:1045`.
**The decision:** an unread replay is to a replay-pricing meter what an unread bill is to its hold: counted at its
bound, named unpriced.
- `emit_replay_usage` takes the bound a send of that node would hold (`SendBound`). For a reply: the client owns
  ONE def that answers a request's bound without sending it (`openai_compat.py`: what :368 computes,
  `send_bound(ceiling, sent=…, max_tokens=…)` after the awaited `hold_ceiling`, lifted so the send path and this
  read call the same def); `LLMReuseCache.answer` asks the client for it only where the banked reply reads
  `unread` (a priced replay awaits nothing new). Its two callers (`application/bench/llm_call.py:256`,
  `application/scoring/judges/call.py:41`) change only if `answer` must become awaitable or take the client:
  never a callable passed down, never a second bound computation. **Stop-if:** the cache cannot reach the client
  that would have sent without a new parameter threaded through more than those two callers: stop the unit,
  named. For a cell: each step hands its node's (`sample_measurement.py::cell_bound`'s per-node figure). `file_replay` files it on the `ReplayMetered` line only
  where the price is `unread` (a priced replay holds no bound).
- `MoneyFold._replayed` → `spend_rollup.py::metered`: a replay whose price is unknown counts its bound's USD on a
  meter that prices replays (`METER_PRICES_REPLAYS`), and its line joins what the ledger serves as unpriced
  (`Filed.unpriced`'s reading, so `SpendCount.unreported` and every count text say it); the `0.0 if usd is None`
  goes for replays. A bill meter is untouched (it prices no replay).
- **No bound, no count:** an unread replay whose node declares no priced bound (an L4 outer cell: `cell_bound` is
  `None`), under a ceiling that prices replays in USD, is refused as a send is (`SpendBook.refuse_unpriced`'s rule
  and words: `NO_RATE`), before the row is taken: the cap cannot be enforced for it. This is what a pre-landing
  outer row meets (link 4's step files it unread): a Compare-capped campaign replaying one stops `no_rate`, as
  decided; the refusal's words name the cell and say it was measured before its bill was recorded.
- `cycle_state.py:1045`: an unread `reserve_usd` folds as unknown, never `0.0` (one edit; if its readers need more
  than that line, leave it and report it). `MoneyFold._cost_of`: the overshoot compare reads `usd_room` (a float
  residue is no overshoot): smells in a file you own, fixed here.
**Probes:** `git grep -c "0.0 if usd is None" -- promptpotter/domain/spend_rollup.py` **1 → 0**;
`git grep -c "past := max" -- promptpotter/domain/money_fold.py` printed before → after.
**Proof:** h16c's `an_unread_replay_meters_at_its_bound` green on its leg; unread `replay_metered` lines per leg
printed at link 5 and here, each with the USD its meter counted.
**Gate:** § The keys. **Stop-if:** h16c's rule needs another reading (stop, r16c's); a served model must gain a
field to say "unpriced replay" (P moves: regenerate and name it; a webapp edit is r24e's: stop); an existing leg's
decision moves.

## Lander's checks (on the desk; never the runner's)
1. `git diff <BASE> <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py` holds only the re-point hunks the commit bodies name.
2. D1 on h16c's legs: with h16c landed, `potter/capped-room` reads GREEN on clause (b) at r16b's link 1 (it is red
   without it) and `capped-room-apart` stops on the same count.
3. Row 2 on the desk (a paid run, the operator's yes): #100's definition with the `context_limit` the report
   computes, at `--max-usd 0.50`, sends its origin cells.
4. A COPY of the desk home landed by `python -X utf8 -m promptpotter land-data --dry-run` at the arc's tip: the
   step counts printed (outer rows translated, reuse-cache entries cleared, any refusal named) before the real
   landing; the operator sees the reuse-cache count first.
5. § R16β in the ledger struck to what stands; `roadmap.md`'s R16β entry marked DONE with what each decision
   became; the set-aside row (`code-debt-cleanup.md:315`) struck with the report's one-line answer; rule 4's
   carve-out filed as the standing line; r16's Symptoms placed as § Symptoms demand says.
6. Link 4's step is a one-shot translator: what it keeps of an older row (decided: the cost as an our-labelled
   floor, unread; the token total dropped) is settled before it lands; a change after is a second landing-key
   move.
7. Links 5-6's step homes are named by keys that exist only on `arc/r16b` (link 4's and link 5's). After the
   re-chain onto what release/next then holds, re-home them under the keys release/next has: rebuilt by the code
   at that key, never renamed. Link 4's home shares `tests/edges/step_homes/88d7a519e9b05eae/` with r02b's and
   h10b's: one tree, each chain's paths its own.
8. Operator, before link 1 lands: `potter/capped` sends on to its cap; before link 4: the outer's optimizer
   prompt gains each cell's token figure on the L4 legs the report names.

## Report (`report.md`, pushed to `out/r16b-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) the frozen red green at link 4;
(2) `potter/capped`'s terminal at base and link 1; (3) the door's two throwaways (wait, admit, refuse, the lost race; a waiter holds no ticket, slot or hold; the
reserved cell under one ticket), the `SendWaiting` line printed, and the dead-holder read; (4) link 2's
throwaway and the `money_on` count; (5) link 3's two bounds; (6) link 4's read trial ($0.0036) and its step home;
(7) the h16c check's verdict, and links 5-6 BOTH built or BOTH handed to r16c; link 3's terminus-2 source read; (8) `build_specs.py` / `build_ts_types.py`
per link, each key old → new; (9) equals-main at the tip; (10) any stopped link and its green prefix. Then per
link its commit, +added / −deleted under `promptpotter/` and in test code (`git diff --shortstat`), `test_lines`
and `test_facts` before → after, probes before → after; `--digests` both sides; per optimizer whether decisions,
requests and derived moved, each moved leg named with before → after.
**Appendices (no limit):** "Rows closed" (bold titles); "Lander's lines, verbatim" (each ledger strike and reword,
the `roadmap.md` DONE line, the CHANGELOG lines below, any `offline-run.md` line); "Standing under R16"; "Symptoms";
each step's counts over its step home; the base sha and `git log -1 --format=%cd origin/main`.

## CHANGELOG (the lander files these under `[Unreleased]`; plain words)
- **Fixed: a run near its spend cap no longer stops early.** A cell planned just before the cap was lowered, or
  while other calls were still out, was refused although the money already spent left room; the run ended short of
  its cap. It now waits for the calls that are out and stops once what was actually spent reaches the cap. (link 1)
- **Added: `context_limit` for agent tasks.** A Harbor agent node can declare the most context an episode may
  use; the agent summarizes against it and the run reserves money for that much, not for the model's whole window,
  so a small budget can run agent tasks. (link 3)
- **Fixed: a self-optimization cell read from the archive counts its cost.** A second campaign reusing an earlier
  campaign's cell recorded it as free; it now records what that cell's inner run cost. Cells measured before this
  version are recorded as cost unknown, and a comparison run under a dollar budget stops when it would reuse one.
  (link 4, with link 6)
- **Fixed: a reused answer whose original call may have been billed twice reads as cost unknown** (link 5), **and
  an unknown cost counts against a comparison's budget at the most it could have been, never as zero** (link 6).
  The cache of reused model replies is cleared once by this update.

## Questions for the operator (the runner asks none; the lander carries these)
1. **D6 for a cell row** (the planner's finding, not built): a cell whose POST was dropped after it left and was
   then resent banks the answered send's bill alone, as a reply did. Whether it can happen is h16c's to read
   (`backend.py::run_query`: "never resends a request the backend may still be working"; h16c prints whether a
   dropped POST is resendable). Recommendation: if it is resent, record it on the row as the reply does (a
   landing step over every archive row, filing unknown for older rows); if it is never resent, nothing is owed.

## Symptoms demand
A smell in a file the link owns is fixed there and named in that link's "smells fixed" bullet; every other is one
line of the report's "Symptoms" appendix (`file:line`, symptom, suspected root), never a ledger row. r16's
Symptoms, each placed (report any you find otherwise):
- `money_fold.py::_replayed` / `spend_rollup.py::metered` 0.0, `cycle_state.py:1045`, `_cost_of`'s raw compare:
  link 6. `spend_book.py::reserved` (D1), `turns.py:589`: link 1. `inner/spawn.py:385`: link 4. `harbor.py`'s
  `reply.cost_usd or 0.0`: stays, link 3 says why. r16's link 3 clause 2: the census.
- NOT this root, reported for the lander to file under the root that owns the file, never fixed here:
  `scripts/build_ts_types.py:622` (`_MINTED` reads an unrounded float's digits as a minted id; root: the masker
  scans numbers inside the JSON dump; R24, the served-values builder); `evidence/read.py::_spend_to_round` (a
  round no rollup covers is served 0.0 spent, and it sums `total_used_usd`, leaving out the rate-priced parts the
  cap counts; R13, no false zero).
- `maintenance/landing.py:199,341` read a `BankedSpend` (r16's note): nothing owed.
