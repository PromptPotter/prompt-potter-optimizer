# h16c: the holdout r16b's last links meet: two world doors (a second campaign replaying a reply whose send was dropped once; a cell no rate prices), the legs and rules D6 and D5 are judged by, and the capped-room legs with their cap clause restated

## House rules
**Model: Opus** (each door opens on a trial whose reading decides the leg; h16b's Sonnet run stopped on exactly
these three). **BASE: <BASE>** = `origin/scn/r16b`, re-frozen by the lander on release/next (`fdecd1c57` with h16b's
links 1-2 landed, plus h16b link 4's holdout commit). Every `file:line` below was read at `fdecd1c57`
(`scripts/offline_world.py`, `promptpotter/`) or on `origin/out/h16b-report` (the stopped patches); recount at your
base. `briefs/common.md` binds you; where it differs this brief wins. **It differs:** this is a HOLDOUT chain
(`tests/CLAUDE.md` § The holdout): you write world doors, legs, knobs, invariants and journeys facts; you edit **no
file under `promptpotter/`, `webapp/` or `examples/`**, nor `CHANGELOG.md`, `docs/specs/*`, `docs/developer/offline-run.md`
(their lines ride your report, verbatim); no paid call; no landing key moves; no existing leg's decisions or
requests move.
**Reds at your base, on purpose:** `a_replayed_outer_cell_is_metered` on `potter/l4-replayed` (r16b's link 4 turns
it; never touch it). Your links add their own designed reds and nothing else.
**NOT LANDED:** `git log --oneline --grep "h16c" origin/release/next` prints nothing and
`git grep -c "CAPPED_ROOM" -- scripts/offline_run.py` prints nothing.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/h16c origin/scn/r16b`; if `origin/wip/h16c` exists,
continue from it. **Push:** `wip/h16c` after every commit and a `wip:` commit at least every ~20 minutes (commit as
soon as your first edit compiles); at the end `arc/h16c` and `out/h16c-report`. Never `scn/` (the lander freezes
your arc as `scn/r16c`), `main` or `release/next`.
**WAITS-ON (content checks at your base; a false one stops you):**
- `git merge-base --is-ancestor fdecd1c57 origin/scn/r16b` holds;
- `git grep -c "def a_replayed_outer_cell_is_metered\|def a_send_never_bills_past_its_hold\|def a_cost_no_bill_can_be_is_kept_unread" -- tests/journeys/served_leg.py` prints 3;
- `git grep -c "^async def run_l4\|def capping\|def asked_arms\|^async def run_arms" -- scripts/offline_run.py` prints 4;
- `git show origin/out/h16b-report:h16b/link3-stopped.patch | git apply --check` applies, or its rejects are only
  line drift in hunks you re-place by hand (say which).

**ROOT IT JUDGES:** **R16β** · *a hold is what the node's declared caps can spend, and an unknown price is never
read as a smaller one* (`docs/specs/code-debt-cleanup.md` § R16; decisions D1, D5, D6 TAKEN 2026-12-16,
`docs/specs/roadmap.md` § Forks left to the operator). Code chain **r16b** runs beside you on the same base; its
links 1-4 do not wait on you, its links 5 (D6) and 6 (D5) start only once your rules are on a ref it can read.
**FILE SET (any other is a cut):** `scripts/offline_world.py` (the two doors, each one default-off attribute),
`scripts/offline_run.py`, `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`,
`tests/journeys/test_spend.py`. `scripts/complexity_ledger.py::BASELINE` and generated files you may regenerate on
your branch for your gates; a raise names its reason in the report.
**SHARED WITH RUNNING JUDGE CHAINS (three files, each def named):**
- **r30h**: `scripts/offline_run.py`, `tests/journeys/served_leg.py`.
- **h10b**: `scripts/offline_run.py`, `tests/journeys/served_leg.py`, `tests/journeys/test_served_leg.py`.
- All three chains APPEND at the same four sites: `served_leg.py::INVARIANTS`, the leg rows, `leg_flags()` and
  `run_child_leg` (and the `_held(...)` facts in `test_served_leg.py`). Yours there are only the rows, flags,
  branches and facts this brief names; every other def in those files is theirs. Add each at the END of its site,
  one line or one block, and NEVER reflow, sort or re-wrap a site. Your own defs elsewhere: `run_one`'s new knobs,
  `capping`, `asked_arms` / `run_arms`'s `unread`, `run_dropped_replayed`, the two rules.
- The lander freezes `scn/r16c` by cherry-pick with those append sites re-placed by hand; you rebase onto
  neither chain. **r16b** (code) edits no judge file.

## The rule every link is held to
- **No existing leg moves.** At the tip `python scripts/gate.py --py --web --against <BASE>` reads every existing
  leg UNMOVED (decisions, requests, derived) and each new leg `no base`; `--digests` unmoved both sides. Every knob
  and door defaults OFF, and a leg that does not set it builds the same dict, request and `draw` sequence
  (`scripts/offline_world.py` re-keys every stored entry, so every leg rebuilds once: the base cost, not a move).
  No act is added to an existing leg: each act is a NEW leg.
- **A RED link's rule reads red at base for its designed reason alone** and every other rule reads green on its
  leg: print the red line verbatim. A red for any other reason is not this judge: stop that link.
- **A "first step" is your trial at base, before the link's rule is written.** Print its reading in the report.
  Where it is not the one the link predicts, stop that link on the pushed prefix and report the reading; never
  bend the rule to it, and never reach into `promptpotter/` to make it so.
- **A new invariant is two edits** (`served_leg.py`: the rule and its `INVARIANTS` row with the legs that feed it;
  `test_served_leg.py`: one `_held(otherwise_than_filed, rule)` fact); a rule scoped to one leg yields `held
  vacuously: …` where its own leg never exercised it and nothing off it. **The loss** each admits is named below
  (`tests/CLAUDE.md` § When a test exists); a rule with no admitted loss is not written.

## Symptoms at BASE
1. **h16b's clause (d) read the door's own rule as a defect.** `spend_book.py::_admits` (:176-181) admits ONE send
   on the share while any room is left, and `SpendBook.left` (:355-361) counts the set-aside
   (`SpendCount.counted`). On `potter/capped`, after the cap moved to $0.22072: $0.19472 billed + $0.022 set aside
   leaves $0.004 with no other send out, so one send is admitted; (d) added that send's OWN $0.019284 bound and
   read $0.236 > cap. Without its own bound: $0.21672 and $0.21872, both under the cap. The clause, not the
   admission, is wrong (the planner read it off `_admits` and the report's figures; your first step re-reads it
   off the stored book).
2. **No leg replays a metered optimizer reply.** `scripts/offline_world.py:185` `FakeLLM.says` may raise a wire's
   fault, and h16b's `dropped_once(says)` did drop an optimizer call once; but the second campaign SENT its
   optimizer calls again (its 27 replays were all `FakeBackend` cells, `reported` at $0.0). So no reply banked off
   a dropped send is ever replayed offline, and D6 has no judge.
3. **No offline replay reads `unread`.** A leg never refreshes rates (`pricing.py:119` is called by the periodic
   step and `open_cycle.py:50` alone), so dropping rows from `Router.rates` (`offline_world.py:1137`) reaches no
   price: h16b's capo arm replayed 24 cells, 11 `reported` $0.0, 13 `rate_priced` ("offlinehost on OpenRouter's
   listing": `telemetry.py::_at_our_rate`'s second rung, `pricing.py::listed_price`, :438), 0 `unread`.

## Link 1: the capped-room legs, clause (d) restated (RED at base on (b) alone; D1)
**The decision:** h16b's link 3 as its brief wrote it (`git show origin/brief/wave-5:briefs/h16b-holds-and-outer-bill-judged.md`,
§ Link 3) and its runner built it (`h16b/link3-stopped.patch` on `origin/out/h16b-report`: knobs `capped_lag`,
`hold_room`, `HOLD_ROOM`, legs `potter/capped-room` and `potter/capped-room-apart`, `_capped` lifted in
`tests/journeys/test_spend.py`, fact `test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run`),
with ONE change: **clause (d) reads the door's rule.** For every search send's `hold` line filed after the cap
moved: what the cap counted then (bills, unread bounds, the set-aside) plus the bounds of the OTHER sends out is
at most `cap + 1e-9`; the send's own bound is left out (the door admits one send while any room is left, so its
last admission may hold past the cap by its own bound: clause (c) bounds what that costs). In the patch,
`past_move` appends `sum(counts.values()) + sum(aside.values()) + held` with `held` over `out` less the send just
appended; the message stays ` -- A SEND WAS ADMITTED PAST THE CAP ON HOLDS OUT`.
- **First step:** apply the patch, restate (d), and run it as a script over `potter/capped`'s stored book at
  base. **Predicted:** green, its two largest readings $0.21672 and $0.21872 under $0.22072. Red: stop, with the
  send, what was out and each figure (then the admission, not the clause, is the finding: a row for r16b's report).
- **Red at base, by design:** clause (b) alone, as h16b's report read it (`potter: a cap lowered to $0.2496 as 3
  sends out held $0.0579 over $0.0389 of room, spend_budget inside round 2 as its search counted $0.2207 …,
  -0.0289 on the cap`); (a), (c), (d), (e) green, (b) asserted last. **The loss (d) admits:** a cap overshot by
  the cells in flight (Money). (b) is D1's holdout: a visible early stop, judged because r16b's door must turn it.
**Probes:** `git grep -cw CAPPED_ROOM -- scripts tests` 0 → ≥3; `git grep -c "def test_" -- tests/journeys/test_spend.py`
2 → 3. **Stop-if:** a clause but (b) reads red on the new leg; `potter/capped` moves under `--against`.

## Link 2: a reply banked off a dropped send replays unread (the door; RED at base; D6)
D6 is a banked REPLY's (`LLMReuseCache`, `reuse_cache.py:105-131`): it meters a replay only on a campaign's FIRST
read of a reply another campaign's send banked (`claim_call_price`). No leg does that today: on a stored
`potter/l4-pin` book all 1,108 metered replays are cells (`backend` 996, `bench` 112, every one `reported`), and
h16b's second campaign sent its two optimizer calls again. So the door this link opens is the one that makes a
second campaign's optimizer call hit the first's banked reply.
- **First step, the trial (no commit):** h16b's build (`h16b/link5-stopped.patch`: `dropped_once(says)`, a
  second campaign on the same dataset and config). Print, for the first optimizer call of each campaign, its
  `hash_call` key and the first field in which the two keyed requests differ (the world keeps every body:
  `FakeLLM.sent`). Then:
  - the two differ only by what the WORLD lays (a `draw`, a seed, an id the leg's builder chooses): the door is
    that world attribute held equal across the two campaigns (`scripts/offline_world.py`, one attribute, default
    off; no existing leg's `draw` moves). Build the leg below.
  - they differ by what the engine lays into the request (a campaign or cycle id in the prompt or the key): no
    world door makes a metered replay of an optimizer reply. Stop this link, and write in the report, verbatim,
    "the reply's half is unjudged: no leg replays a metered optimizer reply", with the differing field. r16b's
    link 5 then builds on its throwaway proof alone.
- Leg `DROPPED_REPLAYED = "dropped-replayed"`, flag `--dropped-replayed` in `leg_flags()`, builder
  `run_dropped_replayed` branched in `run_child_leg`, row `Leg("potter", DROPPED_REPLAYED, ("--dropped-replayed",),
  "a second campaign replaying a reply its send was dropped under")`. The builder's own check (a `SystemExit`, as
  `off_script` is): the wrapper fired once, and the second campaign replayed that reply.
- Invariant `a_replay_of_a_dropped_send_reads_unread`, on that leg alone, two clauses: (1) the replay of the reply
  whose send was dropped reads `unread`; (2) **the control, on the same leg:** the second campaign also replays
  at least one optimizer reply NONE of whose sends was dropped (the wrapper drops one call of at least two the
  second campaign replays), and each of those reads priced (`reported` or `rate_priced`), never `unread`. A build
  that reads every reply unread fails (2). The rule tells the two apart by the first campaign's book: the
  dropped call is the one whose node holds a send closed with no bill before its answered send (print how the
  line names it); where the book cannot tell them apart, count: exactly as many `unread` optimizer replays as
  calls the wrapper dropped, and at least one priced. Vacuity guard: the replaying campaign files at least two
  optimizer-kind `replay_metered` lines. Feed `((FULL, DROPPED_REPLAYED),)`. Fact `test_a_replay_of_a_dropped_send_reads_unread`.
  **The loss:** a send that left and was never read may have been billed; a replay priced as if every send behind
  its reply were read files a known figure over an unknown one, in every campaign that replays it.
- **Red at base, by design:** the replay reads `rate_priced` or `unread` by its model's rate alone (r16's link 4),
  never because a send was dropped: make the world price the model, so base reads `rate_priced`. Print the line.
- **A cell's half, read only (a throwaway, printed, never a leg):** whether `backend.py::_post_once` resends a POST
  dropped after it left: `send_failure.py::failed_send(httpx.RemoteProtocolError(...))`'s `sent`, `may_have_billed`
  and `resendable`, and `CellSends.wait_after` on it. The report says "a dropped cell POST is resent" or "is
  terminal": r16b's operator question 3 reads it.
**Probes:** `git grep -cw DROPPED_REPLAYED -- scripts tests` 0 → ≥4. **Stop-if:** the first step's second branch;
any rule but this one reads red on the leg.

## Link 3: an unknown-price replay under a Compare ceiling meters at its node's bound (the door; RED at base; D5)
**The door (`scripts/offline_world.py`, one attribute, default off):** a cell whose bill NO rate prices while its
hold stays priced. `FakeBackend` gains a switch under which the cells it bills with a cost that is no measurement
(`unmeasured_cost`'s rows, :970-975) report a `served_by` host the world's OpenRouter listing does not name, so
`telemetry.py::_at_our_rate` finds no row for the step (its bill and its banked row hold no rate) while the cell's
bound, priced at the dearest LISTED host (`base.py::hold_ceiling`), stays in dollars and the send is admitted.
- **First step, the door's trial:** h16b's `arms-unread` build (`h16b/link6-stopped.patch`: `asked_arms` /
  `run_arms` with `unread`, a usd cap on the request) with the door on in place of its `router.rates` edit.
  **Predicted at base:** the first arm's cells file `unread` bills kept at their bounds
  (`a_cost_no_bill_can_be_is_kept_unread` green on the leg); the second arm replays them, its `replay_metered`
  lines read `unread`, are metered `0.0`, and the arm runs on past what its ceiling would admit. Where no replay
  reads `unread`, or the first arm is refused `no_rate` (the bound lost its price too), stop this link and report
  which read priced what; do not try a third means.
- Leg `ARMS_UNREAD = "arms-unread"` (a `FULL` potter leg, as the patch declares it), its cap between the replaying
  arm's priced sum and that sum plus one node bound (computed off the first arm's book, as `capping` computes
  one), never an environment variable.
- Invariant `an_unread_replay_meters_at_its_bound`, on that leg alone: the replaying arm stops `spend_budget`, and
  what its ceiling counted is at least its priced replays plus, for each `unread` replay, THE bound: the dollars
  on the first arm's `hold` line for that same cell (the hold `a_cost_no_bill_can_be_is_kept_unread` keeps at its
  bound), read off the first arm's book, never "a figure above zero": a build that meters a cent fails. Print the
  sum of those bounds beside what the ceiling counted. Where a replay line names no cell to join on, the cells
  of one node hold one bound: join by node, and say so (vacuity guard: at least one of its `replay_metered` lines
  reads `unread`). Feed `((FULL, ARMS_UNREAD),)`. Fact
  `test_an_unread_replay_meters_at_its_bound`. **The loss:** a Compare ceiling that counts an unknown price as
  nothing buys a comparison past its budget, silently.
- **Red at base, by design:** the arm meters its unread replays `0.0` and runs on. Print the rule's line.
**Probes:** `git grep -cw ARMS_UNREAD -- scripts tests` 0 → ≥4. **Stop-if:** the first step's; an existing
head-to-head leg moves under `--against`; any rule but this one reads red on the leg.

## Not in this chain (each said in the report, none filed)
- **D1's planner clause, D2, D3's and D6's older-data halves:** as h16b's brief placed them (no leg; step homes
  are r16b's).
- **D5's "no bound, no count" refusal** (an unread replay of a cell whose node declares no priced bound): r16b
  builds it as a refusal with the door's existing words; a leg for it needs an L4 outer under a Compare ceiling
  replaying an older row: unjudged, said.

## Order and refs
Links 1, 2, 3: one commit each on `arc/h16c`, in that order; a link stopped on its trial leaves no commit and the
next goes on (its stopped diff rides the report branch as `h16c/linkN-stopped.patch`). The lander freezes the arc
as `scn/r16c`; links 5-6 of r16b read it there, as ONE unit: they are built only where link 3's rule is on that
ref and link 2's rule is too (or your report says the reply's half is unjudged). Say in the report's first line
which of the two that makes true.

## Lander's checks (on the desk; never the runner's)
1. `git diff --stat <BASE> <arc> -- promptpotter webapp examples docs CHANGELOG.md` is empty.
2. `gate.py --against <BASE>`: every existing leg UNMOVED; the new legs `no base`; each designed red re-read for
   its one reason before `scn/r16c` is pushed.
3. On r16b's tip with this arc under it: link 1's (b) green at r16b link 1, link 2's rule green at r16b link 5,
   link 3's at r16b link 6.
4. The report's `offline-run.md` rows and ledger lines filed; BASELINE and generated files regenerated after the
   cherry-pick.

## Report (`report.md` on `out/h16c-report`, common.md's form)
**First line, each item `done` or `NOT DONE: <why>`:** (1) link 1's first step ((d) restated, green on
`potter/capped`, its two largest readings) and its red on (b) alone, printed; (2) link 2's door trial and its red;
the reply's half judged or unjudged, with the `replay_metered` kinds counted; (3) link 3's door trial and its red;
(4) every door's and knob's default-off read; (5) `--against <BASE>` every existing leg UNMOVED, digests unmoved.
**Then the lander's lines, verbatim:** one `offline-run.md` table row per new leg (after which row it goes); the
ledger line answering h16b's unfiled row ("A send admitted past a lowered cap …": the door admits one send while
room is left; (d) restated); CHANGELOG: none; any BASELINE raise and its reason. Then per link its commit, +added /
−deleted in `scripts/` and `tests/`, `test_lines` and `test_facts` before → after, each new leg's wall, probes
before → after; each smell in a file you own, fixed there, and each elsewhere as one line (`file:line`, symptom,
suspected root).

## CHANGELOG
None: no user-visible change. You do not edit `CHANGELOG.md`; say "none" in the report.
