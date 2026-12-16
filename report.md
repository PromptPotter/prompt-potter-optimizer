# h02 report — STOPPED at link 1 (no arc/h02, no arc/h02-2)

(1) door A: done — the diverged resume forks at run init (`forked_at_init` passes; parent `cycle_62e00830a34a` REBASED onto `cycle_62e00830a34a_fork_*`); door B never built. (2) leg built: NOT DONE — `run_l4_forked` exits 1 inside `banked` on BOTH members (`smoke`, `pin`): `offline run billed $0.02268: its backend answered $0.0 of cells, its LLM $0.028439999999999997 of sends`; no `walls.json` wall (never filed). (3) existing rules' readings: NOT DONE (the leg is never filed, so `--only journeys` has no root to read). (4) link 2: NOT DONE (no leg; the trial's map below shows (a) and (b) red as designed, (c) green). (5) `--against 838b8db73`: NOT RUN. (6) `git diff --stat 838b8db73 wip/h02 -- promptpotter webapp examples`: empty — done.

**Base** `838b8db73` (= origin/release/next); `git log -1 --format=%cd origin/main`: Sat Dec 12 01:54:04 2026 +0100. Waits-on: 5 / 2 / 3, all true. Not landed: both greps empty.

## Why it stopped
The builder (on `wip/h02`, `11e22edbd`, +66 lines in `scripts/offline_run.py`, nothing else) runs the brief's door A as written: the outer at `L4_FORKED_ROUNDS = 3`, paused after round 1 (`step_rounds=1`, ends `paused`); `inner_ledger_lines(parent)` read; then `with edited_proposer(config):` the forking resume with `step_rounds=1` (ends `paused` after the fork's round 1), `forked_at_init` passes, and a second `run_campaign(fork, mode=RunMode())` (a new session) runs rounds 2–3 (ends `nothing_kept`, a SUCCESS outcome). Then `banked(...)`, which the brief mandates, raises its bill check.

Measured (smoke; pin identical): parent spend at its pause `0.00972`; after the forking resume, parent `0.01548` (+`0.00576` = 8 inner cells × `0.00072`, exactly the fork's round-1 cells, all minted in the PARENT's tree) and fork `0.01008`. The fork's spawn holds in `money_book.jsonl` name the fork's ledger as their asker (24 fork / 13 parent), yet those cells' cost lands in the parent's spend fold. So the borrowed tree's money form is a **misbilled fork** (charter § Money). That is R02 row 4's designed red, but an existing check (`banked`: "a cycle's spend carries what the cycles it was cut from spent") surfaces it by crashing the build, not as a fact line.

The brief handles an existing rule's designed red as a printed rule line on a filed leg. A builder crash leaves no leg, no green link 1 and nothing for link 2 to freeze. Neither `banked` nor a catch around it is mine to bend ("never bend the rule"), so the chain stops on its trial. The straight fallback fails the same way, since all of its cells sit in the parent's tree.

## For r02b's planner / the brief author
- Door A, member: `smoke` meets all four conditions (it forks; the fork closes rounds 1, 2 and 3 of its own; (c) has rows; its cells sit in the parent's tree before the pause and in its own after). On a fork cut at init, `step_rounds=1` pauses after the fork's round 1. The cut is at round 1 (`_stale_generation` on round 1's proposal), so the fork re-runs round 1. The second call must stay inside `edited_proposer`: outside it, the fork diverges again (it ends `diverged`).
- Map (trial, smoke): the fork's round 1 bought 8 fresh cells (`0b3fd67a9804`, `8779f139b9ca`, `3027a35497fe`, `212392cf2ab3`, `b4de829bf2a5`, `f28f4b3414ca`, `3772ddd9c0ec`, `bf2ea8f0e540`). Their buyer is the fork, but only the PARENT's tree holds them. Rounds 2 and 3 bought 8 fresh cells each, held in the fork's own tree. Every cached row's buyer (`buying_cycle`) is the parent, and the parent's tree holds it. The parent's tree grew by 8 campaigns during the forking resume ((b) red, campaigns added); (c) green. No fork cell faulted on an inner resume. `off_script()` was empty.
- Proposal: freeze this judge only once `banked` can file the leg. Either r02b lands first and this leg is built after it (then it is a plain regression leg, and the fact needs no red), or the brief names `banked`'s bill check as this leg's designed red (a builder knob the lander admits). The choice is the orchestrator's.

## Rows to file
- R02 row 4 gains: "a fork's cells in its parent's tree bill the PARENT's spend (`+0.00576` on `l4-forked` smoke, `banked`'s bill check refuses the leg): judge a fork's bill once r02b seats its cells in its own tree" (root R02).

## Symptoms
- `scripts/offline_run.py::banked` (`:994-1000` at base): its bill check is a `SystemExit`, so a designed red there can only crash a leg. Suspected root: the bill rule is a builder assert, not a journeys fact over the filed leg.
- Brief symptoms 1 and 2 reproduced as read; 3 and the third reading of 5 were not reached.

Not in this chain: as the brief lists. CHANGELOG: none. No paid call, no key move, no wipe. `test_lines` / `test_facts` unchanged (no test written). Digests and the gate were not run, since nothing is offered for landing.
