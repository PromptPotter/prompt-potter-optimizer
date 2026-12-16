# h16d: the holdout r16c meets: a cycle row that serves a floor is read as one; a Compare arm replaying cells no rate prices (D5); and a second campaign replaying a reply and a cell whose send was dropped once (D6, both halves, on one capo leg)

## House rules
**Model: Opus** (link 3 re-places a stopped build on another optimizer and writes two rules off a book it must
read first). **BASE: <BASE>** = `origin/scn/r16c` (`9aabada72`: `origin/scn/r16b` plus h16c's link 1, the
`capped-room` legs). Every `file:line` below was read at `9aabada72`; recount at your base.
`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs this brief wins.
**It differs:** this is a HOLDOUT chain (`tests/CLAUDE.md` § The holdout): you write a world door, legs, invariants
and their journeys facts; you edit **no file under `promptpotter/`, `webapp/` or `examples/`**, nor `CHANGELOG.md`,
`docs/specs/*`, `docs/developer/offline-run.md` (their lines ride your report, verbatim); no paid call; no landing
key moves; no existing leg's decisions, requests or derived files move.
**Reds at your base, on purpose (never touch either):** `test_a_replayed_outer_cell_is_metered_at_its_inner_bill` on
`potter/l4-replayed` (r16b's link 4 turns it) and
`test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run` on `potter/capped-room`, clause (b)
(r16b's link 1 turns it). Your links 2 and 3 add three designed reds and nothing else; link 1 adds none.
**NOT LANDED:** `git log --oneline --grep "h16d" origin/release/next` prints nothing and
`git grep -c "ARMS_UNREAD\|DROPPED_REPLAYED" origin/release/next -- scripts/offline_run.py` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h16d origin/scn/r16c`; if `origin/wip/h16d` exists,
continue from it. **Push:** `wip/h16d` after every commit and a `wip:` commit at least every ~20 minutes (commit as
soon as your first edit compiles); at the end `arc/h16d` and `out/h16d-report`. Never `scn/` (the lander lands link
1 on release/next and freezes links 2-3 as `scn/r16d`), `main` or `release/next`.
**WAITS-ON (content checks at your base; a false one stops you, said in the report):**
- `git merge-base --is-ancestor ea9473a9c origin/scn/r16c` holds;
- `git grep -c "def a_replayed_outer_cell_is_metered\|def a_send_never_bills_past_its_hold\|def a_cost_no_bill_can_be_is_kept_unread\|def row_spend_is_its_own_filed_bill" -- tests/journeys/served_leg.py` prints 4;
- `git grep -cw CAPPED_ROOM -- scripts/offline_run.py` prints 1 or more;
- `git show origin/out/h16c-report:h16c/link3-stopped.patch | git apply --check` applies (the planner applied it at
  `9aabada72`); `h16c/link2-stopped.patch` applies alone too, and collides with link 3's at `FORKED_DRIFTED`'s
  comment (`scripts/offline_run.py:381`), `leg_flags()` and `run_child_leg`: its hunks are re-placed by hand.
- the two reds above stand, alone: `python scripts/gate.py --only offline-run`, then
  `python -X utf8 -m pytest tests/journeys -q` fails exactly those two facts. Any other red stops you, named.

**Every link ends the same way:** `python scripts/gate.py --changed` green but for the designed reds, one commit
whose subject names `h16d link N` and whose body keeps common.md's form (three one-line bullets, under 1000
characters: probes before → after; the lines the report carries for the lander; smells fixed), then
`git push origin HEAD:refs/heads/wip/h16d`. A resume starts at the first link `git log --oneline origin/wip/h16d`
lacks. Links 1, 2, 3 in that order; a link stopped on its first step leaves no commit, its diff rides the report
branch as `h16d/linkN-stopped.patch`, and the next goes on.

**ROOT IT JUDGES:** **R16β** · *a hold is what the node's declared caps can spend, and an unknown price is never
read as a smaller one* (`docs/specs/code-debt-cleanup.md` § R16; decisions D5 and D6 TAKEN 2026-12-16,
`docs/specs/roadmap.md` § Forks left to the operator). The lead extended D6 to a CELL row (12-16): a cell whose POST
was dropped after it left and was sent again banks the answered send's bill alone, the loss D6 names for a reply.
Code chain **r16c** builds D6 (reply, then cell) and D5 on the ref the lander freezes from your links 2-3; it starts
only once your rules are on that ref.

**ROWS (h16c's report filed two under R16, neither yet in the ledger; your report says which you closed):**
- **A cycle row serving a floor fails `row_spend_is_its_own_filed_bill`**: link 1 closes it.
- **D5's Compare-ceiling judge is unbuilt**: link 2 closes it.
- New, a ledger line your report carries verbatim for the lander (§ Symptoms 3): **A parent whose cells a warm
  ruler does not carry has no θ, and nothing says so.** The lander names its root in `code-debt-cleanup.md` or
  says none is planned. It is why D6 is judged on capo (link 3): potter's first critique reads the campaign's
  ruler.

**FILE SET (any other is a cut):** `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`,
`scripts/offline_run.py`, `scripts/offline_world.py` (ONE attribute, link 2).
`scripts/complexity_ledger.py::BASELINE` and generated files you may regenerate on your branch for your gates; a
raise names its reason in the report.
**SHARED WITH RUNNING JUDGE CHAINS (r30h, h10b, h10c):** all append at `served_leg.py::INVARIANTS`, the leg rows,
`leg_flags()`, `run_child_leg` and the `_held(...)` facts of `test_served_leg.py`: add yours at the END of each site,
one line or one block, and never reflow, sort or re-wrap a site. The existing defs you edit, and nothing else in
those files, are:
- `served_leg.py::row_spend_is_its_own_filed_bill` (link 1). Its neighbour `round_bills_as_filed` is r30h's (its
  link 3 feeds that rule's `≥` clause from your `arms-unread` leg): do not edit it.
- `offline_run.py::asked_arms`, `run_arms` (link 2: one default-off parameter each), `leg_table` (link 3: one
  appended row, at the end of its `if first is not None:` block).
- `offline_world.py::FakeBackend.__init__` and `FakeBackend.matches` (link 2: one attribute beside
  `unmeasured_cost`, one expression at `"served_by"`). r30h's link 2 deletes `self.even` in the same two defs, on
  other lines: **r30h's links 2-3 dispatch after `arc/h16d`** (it runs its link 1 alone today, which touches
  neither def). h10b and h10c edit no existing def of `offline_world.py` (their briefs name it not theirs); in
  `offline_run.py` h10c edits `run_one` (one knob), none of your three defs; h24e's stub names neither file.

## The rule every link is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against <BASE>` reads every existing
  leg UNMOVED (decisions, requests, derived) and each new leg `no base`; `python scripts/offline_run.py --digests`
  equal both sides. Every knob and door defaults OFF, and a leg that does not set it builds the same dict, request
  and `draw` sequence (`scripts/offline_world.py` re-keys every stored entry, so every leg rebuilds once: the base
  cost, not a move). No act is added to an existing leg: each act is a NEW leg.
- **A RED link's rule reads red at base for its designed reason alone** and every other rule reads green on its
  leg: print the red line verbatim. A red for any other reason is not this judge: stop that link.
- **A "first step" is your trial at base, before the link's rule is written.** Print its reading in the report.
  Where it is not the one the link predicts, stop that link and report the reading; never bend the rule to it, and
  never reach into `promptpotter/` to make it so.
- **A new invariant is two edits** (`served_leg.py`: the rule and its `INVARIANTS` row; `test_served_leg.py`: one
  `_held(otherwise_than_filed, rule)` fact) and no other test function; a rule scoped to one leg yields `held
  vacuously: …` where its own leg never exercised it and nothing off it. The loss each admits is named below
  (`tests/CLAUDE.md` § When a test exists: Money, a wrong number entering a filed record).

## Symptoms at BASE
1. `tests/journeys/served_leg.py:430` compares the row's Spend to `bill_text(filed, floor=False)`, while the row
   serves `≥$x` where its sends carry tokens no rate priced (`domain/spend_rollup.py:327`,
   `domain/spend.py::bill_is_floor`). No stored leg files such a send (the planner scanned every `money_book.jsonl`
   of the desk's store: 39 `unread` bills on `potter/capped-unmeasured` and `capo/interrupted-twice`, every one of
   0 tokens), so the rule never met a floor. h16c's `arms-unread` leg files 39 with tokens and reads
   `…::cycle_ec08814be67d filed 0.00035999999999999997, row says ≥$0.000360`.
2. `served_leg.py:392` (`round_bills_as_filed`) already spells "a send that sent tokens and whose bill reads
   `unread`"; link 1 spells it a second time. The fold is r30h's link 3, which owns that rule: a report line.
3. **potter cannot judge D6's reply half.** Two readings, kept apart:
   - *By design:* a second potter campaign on one dataset opens on the δ ruler the first one's elections folded
     (`domain/ruler.py::RulerScope`: one scorer's cells on one dataset; `RulerReach` reads every line before its
     version), and potter's `l1_critique` prints what that ruler says of the parent. So its first critique of an
     identical origin is another request, and no banked reply answers it. The planner re-ran h16c's trial and read
     the two bodies: the second drops `DETECTABLE MOVE` and the "θ is plain fitness" caveat and shows 5 of its 10
     failing rows (`panels.py::_shown_misses` caps uncarried rows only where a ruler exists).
   - *A state the system enters and does not report (measured by the planner, a print in `detectable_rows` on a
     scratch tree):* both differences come from ONE state. Of the three conditions under which
     `panels.py::detectable_rows` answers `None` (no parent θ, no information, no admission), the first held:
     first campaign `parent_ability` set, information 3.43, admission 0.85, no ruler; second campaign
     `parent_ability is None`, admission 0.85, a ruler of 20 cells carrying 0 of the parent's 14 scored cells and 0
     of the round's 14 (`bench/difficulty.py::JudgingRuler.frontier`: `on` empty → `None`). A warm ruler changing
     the request is design; a parent with NO θ and no caveat on its own dataset's ruler is not
     (`ThetaCaveat.UNMEASURED_DELTA` words the partial case only). **Your first step re-prints those figures** (a
     throwaway print, never committed: h16c's builder on potter) so the ledger line is measured at your base. Its
     first leg is that build; the line names no root of its own, so the lander names one or says none is planned.
     Never fixed or judged by this chain.
4. **capo and gepa do replay their optimizer replies across campaigns** (their requests read no ruler). The desk's
   stored `capo/gated` holds 5 `optimizer` `replay_metered` lines, all `reported`; h16c counted potter's book
   alone. The planner's trial of h16c's builder on capo, at `9aabada72`, both drops on: the second campaign sent NO
   optimizer call; its 5 optimizer replays read `capo_init` `rate_priced` (`offlinehost on OpenRouter's listing`;
   its banked reply holds `cost_usd: null`, the call whose first send was dropped) and 4 `reported`
   (`capo_crossover` ×2, `capo_mutate` ×2); its 119 `backend` and 20 `bench` replays all read `reported`, the
   dropped cell's among them; every existing rule read green on the leg. gepa replays 1 optimizer reply (no
   control), so the leg is capo's.
5. **The cell door exists.** `FakeBackend.faults` (`scripts/offline_world.py:818`, `:882-888`) answers a path's
   requests in order before the backend does and raises an `httpx.RequestError` it is handed: `faults["/matches"] =
   [httpx.RemoteProtocolError(...)]` drops the first cell POST once (`failed_send` reads it `sent`,
   `may_have_billed`, `resendable`; `CellSends.wait_after` resends). No new world attribute is owed for D6.
6. On the book a dropped send closes as a `release` (no bill line): the first campaign's book in the trial holds
   one `release` on a `backend` hold and one on an `optimizer` hold beside its cycle's and set-aside's. That is
   `Admission.close`'s stated rule, placed by r16 under `roadmap.md` § "honest — every bill reconciled with the
   provider's", not R16β: your rule reads it, never judges it.

## What the planner trialled, and what it did not
- **Run at `9aabada72` in a scratch tree, each leg built by hand as its child process:** link 1's edit, over
  `arms-unread` and over copies of four stored legs; link 2's patch whole; link 3's builder on capo with both drops,
  twice (the same cell dropped both times, `trace.json` byte-equal), and on gepa and potter with the reply's drop
  alone; every existing rule over the capo leg; a print in `detectable_rows` over the potter build (§ Symptoms 3).
- **NOT run:** link 3's two rules as code (their counts were read off the book by a throwaway: one `release` per
  dropped send, the replay kinds above); `gate.py --against` with the new legs; the append sites beside r30h's.

## Link 1: a cycle row that serves a floor is read as a floor (GREEN at base; h16c's stop)
**The decision:** `row_spend_is_its_own_filed_bill` derives, over the same lines it sums
(`(*cycle.own, *cycle.own_nested)`, each `token_usage` line with a bill on the book), whether any bill reads `unread`
on a line that sent tokens (`input_tokens + output_tokens > 0`), and compares the served value to
`bill_text(filed, floor=<that>)`; its message says "and tokens no rate prices" where it expected the floor. The
docstring gains the clause: one whose sends carry tokens no rate priced reads `≥`; and it says what the rule does
NOT see: a send closed as a `release` files no ledger line, so the rule reads neither its cost nor a floor for it
(the standing line under the roadmap's bill-reconciliation item). Nothing else in the rule moves.
- **First step:** apply the edit, `python scripts/gate.py --only journeys` over the store your base built:
  **predicted** the same two designed reds and no other (the planner ran the edited rule over the desk's stored
  `potter/capped-unmeasured`, `capped`, `healed` and `l4-pin`: green on each, and over `arms-unread`: green, the D5
  rule alone red there). Another red: stop, with the leg and its line (then a stored leg serves a floor the rule
  reads otherwise: a finding for r16c's report, not a rule to bend).
- **No leg at your base feeds the new clause** (§ Symptoms 1), so this green says nothing of it. Before the
  commit, with link 2's patch applied UNCOMMITTED: the rule green on `arms-unread`, and the row's `≥` value it
  read printed. If link 2 later stops, report link 1 as "landed unexercised".
**The loss it admits (existing rule, unchanged):** a row's Spend that is not its own filed bill. **Probes:**
`git grep -c "floor=False" -- tests/journeys/served_leg.py` 1 → 0. **Stop-if:** the first step's.

## Link 2: an unknown-price replay under a Compare ceiling meters at its node's bound (RED at base; D5)
**The decision:** `h16c/link3-stopped.patch` as built and trialled: door `FakeBackend.unlisted_host` (a cell
reporting a cost that is no measurement names `UNLISTED_HOST`, a host no listing prices; default off), `asked_arms`
/ `run_arms` with `unread`, `unread_ceiling`, leg `Leg("potter", ARMS_UNREAD, ("--arms-unread",), …)`, invariant
`an_unread_replay_meters_at_its_bound` on `((FULL, ARMS_UNREAD),)`, fact
`test_an_unread_replay_meters_at_its_bound`. Read the patch's rule against h16c's brief
(`git show origin/brief/wave-5:briefs/h16c-dropped-send-and-unknown-price-judged.md` § Link 3) and change nothing
it decided; place each append at the END of its site (the patch put its `Leg` row and its flag mid-table).
- **First step (the planner ran it at `9aabada72` with link 1 applied):** the leg builds (exit 0); every rule but
  this one is green on it; this one reads, as designed: `… stopped [spend_budget], its ceiling $0.009642 counting
  $0.020184, under its 11 priced replays' $0.0 and its 13 unread replays' bounds $0.250692`. Another reading stops
  the link.
**The loss:** a Compare ceiling that counts an unknown price as nothing buys a comparison past its budget,
silently (Money). **Probes:** `git grep -cw ARMS_UNREAD -- scripts tests` 0 → ≥4. **Stop-if:** an existing
head-to-head leg moves under `--against`; any rule but this one reads red on the leg.

## Link 3: a second campaign replaying a reply and a cell whose send was dropped once reads each unread (RED at base; D6, both halves)
**The leg:** `DROPPED_REPLAYED = "dropped-replayed"`, flag `--dropped-replayed`, builder
`run_dropped_replayed(optimizer, workspace, *, rows)` branched in `run_child_leg` on `args.child`, row
`Leg(first, DROPPED_REPLAYED, ("--dropped-replayed",), "a second campaign replaying a reply and a cell whose send was dropped once")`
appended at the end of `leg_table`'s `if first is not None:` block (the CLI host's, capo: § Symptoms 4). The
builder is h16c's (`h16c/link2-stopped.patch`: `dropped_once`, one round, `banked(...)` between the campaigns, a
second `run_campaign` on the same dataset and config) with: the optimizer its argument; its `TRIAL` prints and body
dumps gone; `harness.backend.faults["/matches"] = [httpx.RemoteProtocolError("offline: the connection dropped before
the reply")]` set before the first campaign (§ Symptoms 5). **The builder's own checks (each a `SystemExit`, as
`off_script` is):** the wrapper dropped exactly one optimizer send; the `/matches` script is empty (its one fault
fired); the second campaign sent no optimizer call (`len(harness.router.llm.sent)` unmoved across it); the second campaign's ending carries no failing exit code;
**the first campaign's book holds exactly one `release` on an `optimizer` hold and exactly one on a `backend`
hold** (a `release` is also how an unsent send and a refused 4xx close, so the rule's "dropped" must be the
scripted drop and nothing else; a dropped POST that lands on a `bench` hold fails this check, as it would leave
the cell's rule vacuous); **the dropped cell's banked row holds exactly one billed step** (a replay files one
`replay_metered` line per billed step, `sample_measurement.py::emit_replayed_step_tokens`, so the rules' count of
lines is a count of sends only on a one-step world, which this is: `"step_tokens": {terminal: step}`).
- **First step (no commit):** the build above. **Predicted, as the planner read it:** exit 0; the second
  campaign's `replay_metered` lines: `optimizer` 1 `rate_priced` + 4 `reported`, `backend` 119 `reported`, `bench`
  20 `reported`; the first campaign's book: one `release` on an `optimizer` hold, one on a `backend` hold. A second
  campaign that sends an optimizer call, or fewer than two optimizer replays, stops the link (no control).
**Two invariants, on that leg alone (`((FULL, DROPPED_REPLAYED),)` each), so each code link turns one:**
- `a_replay_of_a_dropped_send_reads_unread` (the reply; the name r16b's brief reads) with *kind* `optimizer`;
- `a_replay_of_a_dropped_cell_reads_unread` (the cell) with *kind* `backend`.
Both read one private def, over the account's book (`leg.stores.charges.path`), the two campaigns ordered by
`created_at`: **dropped** = the first campaign's holds of that resource that closed with no priced bill part (a
`release`, or `unread` parts alone: say in the docstring which the book held), the cycle's own hold and the
set-aside's left out; **replays** = the second campaign's `replay_metered` lines of that kind. Clauses: (1) as many
replays read `unread` as sends were dropped (a replay line names no cell and no call, so the rule counts lines,
on a world whose cell bills one step, which the builder checks; the docstring says both);
(2) **the control:** at least one replay of that kind reads priced (`reported` or `rate_priced`), so a build that
reads every replay unread fails. Vacuity guard: `dropped` is at least 1 and the kind has at least two replays, else
`held vacuously: …`. Facts `test_a_replay_of_a_dropped_send_reads_unread`,
`test_a_replay_of_a_dropped_cell_reads_unread`.
**The loss:** a send that left and was never read may have been billed; a replay priced as if every send behind
its answer were read files a known figure over an unknown one, in every campaign that replays it (Money).
- **Red at base, by design, one line per rule:** the reply's reads 0 unread of 1 dropped (its replay
  `rate_priced`); the cell's 0 unread of 1 dropped (its replay `reported`). Print both. Every other rule green on
  the leg (the planner read 28 of 28 so at `9aabada72`).
**Probes:** `git grep -cw DROPPED_REPLAYED -- scripts tests` 0 → ≥5. **Stop-if:** the first step's; any rule but
these two reads red on the leg; `capo/gated` or any other capo leg moves under `--against`.

## Not in this chain (each said in the report, none filed)
- **D6's older-data halves** (a reuse cache cleared, an archive row banked before read as unknown) and **D5's "no
  bound, no count" refusal**: no leg; r16c's step homes and throwaways.
- **A row whose step holds `unreported_attempts`** (`domain/spend.py:89`: a backend's own attempts that left and
  reported nothing) replays priced at base too; r16c reads it by the same rule; no door makes the world report
  one. Say it; a door for it is a later judge's, named `h16e` only if r16c's report asks.
- **potter's reply half:** § Symptoms 3.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> arc/h16d -- promptpotter webapp examples docs CHANGELOG.md` is empty.
2. Link 1 lands on release/next with h16c's link 1 (green there but for the reds r16b turns); links 2-3 are frozen
   as `scn/r16d` on release/next once r16b has landed, the append sites re-placed by hand, each designed red re-read
   for its one reason before the push.
3. `gate.py --against <BASE>`: every existing leg UNMOVED; `potter/arms-unread` and `capo/dropped-replayed`
   `no base`.
4. On r16c's tip: D5's rule green at its link 1, the reply's at its link 2, the cell's at its link 3.
5. r30h's link 3 is told its `≥` clause is fed by `potter/arms-unread`, and its link 2 that
   `FakeBackend.unlisted_host` sits beside `self.even`.

## Report (`report.md` on `out/h16d-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) link 1's first step: the two designed reds and no other;
(2) link 2's trial and its red line; (3) link 3's trial: the replay kinds counted, the first campaign's dropped
closes as the book holds them, both red lines; (4) every door's and knob's default-off read; (5) `--against <BASE>`
every existing leg UNMOVED, digests unmoved; (6) which rules are on `arc/h16d` for r16c: D5's, the reply's, the
cell's.
**Then the lander's lines, verbatim:** one `offline-run.md` table row per new leg (after which row it goes); the
two ledger lines answering h16c's rows; the ledger line of § Symptoms 3 with the figures your first step printed
(which of `detectable_rows`' three conditions held, the ruler's cells, its overlap with the parent's); the Symptom
lines of § Symptoms 2 and 6; CHANGELOG: none; any BASELINE
raise and its reason. Then per link its commit, +added / −deleted in `scripts/` and `tests/`, `test_lines` and
`test_facts` before → after, each new leg's wall, probes before → after; each smell in a file you own, fixed there,
and each elsewhere as one line (`file:line`, symptom, suspected root).

## CHANGELOG
None: no user-visible change. You do not edit `CHANGELOG.md`; say "none" in the report.
