# h16b report

**Checklist:** (1) done · (2) done (door taken) · (3) NOT DONE: clause (d)'s first-step trial reads RED on `potter/capped` at base (below); link stopped, no commit · (4) done, inner-bill read IN · (5) NOT DONE: the second campaign replays no reply the dropped send fed · (6) NOT DONE: no replay reads `unread` by either means · (7) done · (8) done: 85 existing legs UNMOVED, digests unmoved.

Base `3071e44e3` (parent `838b8db73`); `origin/main` dated Sat Dec 12 01:54:04 2026 +0100. `arc/h16b-holds-and-outer-bill-judged` = links 1-2 (`789355909`); `arc/h16b-holds-and-outer-bill-judged-2` = links 1, 2, 4 (`d2f0339b8`). No file under `promptpotter/`, `webapp/`, `examples/`, `offline_world.py`, `leg_store.py`, gatehouse, `docs/` changed.

| link | commit | scripts/ | tests/ | test_lines | test_facts |
|---|---|---|---|---|---|
| 1 | `f02d9a596` | +2 −2 (BASELINE) | +29 | 17565 → 17594 | 230 → 231 |
| 2 | `789355909` | +61 −2 | +29 −71 | → 17553 | → 231 |
| 4 | `d2f0339b8` | +31 −8 | +59 | → 17612 | → 232 |

**BASELINE raised** (`test_lines`, `test_facts`, +47 / +2 net): links 1 and 4 each add one admitted fact (Money: under-held; Measurement/Money: a replay filed free); link 2 nets −41 lines (a fact deleted, a fact added).

**Facts:** `test_no_send_bills_past_its_hold` (under-held send); `test_a_steered_forks_resume_refuses_its_roots_drift` (replaces the deleted edge fact); `test_a_replayed_outer_cell_is_metered_at_its_inner_bill` (outer cell replayed free). **Deleted:** `tests/edges/test_fork_steer.py::test_a_steering_seed_is_its_forks_declared_delta_never_a_waiver_of_drift`.

**Probes** (base → tip): `git grep -c a_send_never_bills_past_its_hold -- tests/journeys` 0 → 4; `git ls-files tests/edges/test_fork_steer.py` 1 → 0; `git grep -cw FORKED_DRIFTED -- scripts tests` 0 → 8; `git grep -c a_replayed_outer_cell_is_metered -- tests/journeys` 0 → 5.

**Gate** `python scripts/gate.py --py --web --against 3071e44e3` at `d2f0339b8`: 32 checks, 3 red, each expected: `journeys` (`served_cap_is_its_books_count` on `potter/capped-unmeasured`, `serves 0.102816 billed, its sends filed 0.1028117`, r16's; and link 4's designed red), `equals-main` (85 legs `UNMOVED; derived UNMOVED`, the two new legs `no base`), `doc-claims` (`code-debt-cleanup.md:484` cites the deleted fact; the lander's strike clears it). Digests equal at base and tip (`potter 10e1bcb7f16170d4`, `gepa d3748ff6df94af4d`, `capo 0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`, `levi 17e3ff89e80866a3`, estimator `e0fa60466fbdbb3b`). Decisions and requests unmoved for every optimizer. No wipes, no key move.

**Walls:** `potter/forked-drifted` 1.7 s, `potter/l4-replayed` 14.3 s (`walls.json`).

**Decided in-run:** link 2's fork clause reads the refused job's cycle through `JobRegistry.get(job_id).hop` → its index's `parent_cycle_id` (the `ended` line names only `job_id`). Link 4's rule sums `incurred_usd` over every kind: the replay covers 4 origin cells and 1 bench cell.

## Link readings

**1.** 87 stored books at base (every kind): 0 red. Falsifier `promptpotter/infrastructure/llm/spend_book.py:408` (`bound.budget` usd ÷ 20): `potter/capped/data: hold 5ea1d3a59bad4e9d8a4b07415d0c8064 of backend_cell billed $0.002 and 945 tokens past its bound {'usd': 0.0009641999999999999, 'tokens': 119112}` (1019 lines: `arrived`, `capped`, `unpriced`, `gepa/capped`, …).

**2.** Door trial: the fork through `fork_cycle` (`here=True`) and `run_job`, then the `persona` edit, then `run_campaign(fork)` raised `ConfigDriftError`, so the door was taken and none of `cut_operator_fork`, `cut_read`, `supersede_parent` is imported. Box log: `{"event": "ended", "job_id": "4u3T6ySxhCeqfBYM", "refusal": {"code": "config_drift", "message": "campaign justlogic.d234__7ad46b no longer runs as minted (origin f9256f3abbaf, now a124b54007b8): revert the edit, or start a fresh campaign on justlogic/d234; this one is preserved", …}}`. The restored resume runs whole. Falsifier `initialization/mint.py:288` (`return plan`): `potter/forked-drifted/data: the box log ended 0 jobs refused config_drift, of 3 ended`.

**3 (stopped).** Clause (d), "what the cap counted then (with the set-aside) plus the bounds out, its own included, ≤ cap", over `potter/capped`, an existing leg that is unmoved: after the cap moved to $0.22072, send `07fe9f…` was admitted with $0.19472 billed + $0.022 set-aside + $0.019284 own bound = $0.236004 > $0.22072, and `2472ff…` at $0.238004. Without the set-aside it reads 0.214004 and 0.216004, both ≤ cap. On the new `capped-room` leg (d) is green either way, with a max of 0.238004 ≤ 0.249646. Other clauses on the built legs: (a) green (3 out held $0.0579 over $0.0389 of room, ≥ hold $0.019284); (b) RED as designed (`potter: a cap lowered to $0.2496 … spend_budget inside round 2 as its search counted $0.2207 …, -0.0289 on the cap`); (c) green; (e) green (`capped-room-apart` stopped in the same round on the same $0.22072). The built diff is `h16b/link3-stopped.patch`.

**4.** The second campaign scored 5 cells, all 5 cached (4 origin + 1 bench). The first cached 0. Inner-bill read **in**: the replayed rows' `cell_report.inner_campaign` name 5 inner campaigns, and their priced bills sum to $0.0036 (the first's backend $0.00288 + bench $0.00072; the planner's $0.00288 was backend alone). Red: `promptpotter-self.pin__419802 replayed 5 cells, filed 0 replayed parts, 0 of them metered on the book` / `serves $0.0 incurred, its replays metered $0` / `its replays metered $0, the inner campaigns its rows name billed $0.0036`. No other rule is red on the leg.

**5 (stopped).** `dropped_once(says)` on a 1-round potter run: the first send left and was dropped once, the resend was answered, and the run ended SUCCESS. `FakeLLM` answers only optimizer calls in this world (`L1CritiqueOutput_*`, `L1GenerateOutput_*`). The second campaign *sent* its 2 optimizer calls again and replayed none. Its 27 `replay_metered` lines are FakeBackend cells (17 backend, 10 bench), all `reported` at $0.0. See `h16b/link5-stopped.patch`.

**6 (stopped).** `unread=cap` sets `unmeasured_cost` and caps the request at `HeadToHeadRequest.budget`, which each arm declares (`spec.budget {'usd': 1000.0, 'rounds': 1}`). The capo arm replayed 24 cells: 11 `reported` $0.0, 13 `rate_priced`, 0 `unread`, and ran to `rounds_budget`. Dropping every `router.rates` row containing `gpt-oss-20b` changed nothing: `router.rates` is fetched only by the periodic `RATES_STEP` (`pricing.py::refresh_rates`), and the cells price "offlinehost on OpenRouter's listing". See `h16b/link6-stopped.patch`.

**Default-off:** `run_l4(replayed=False)` and `l4_world(origin_only=False)` build the same dicts. `--forked-drifted` and `--replayed-outer` are new legs only (the 85 legs are UNMOVED).

**Not in this chain:** D1's planner clause, D2, D3's banked-before part, D6's cache clear, h29b link 9, re-cut sources (all as in the brief). CHANGELOG: none.

## Lander's lines (verbatim)

`docs/developer/offline-run.md` table rows:
The table has no `forked-origins` row, so both go after `potter/l4-authored/` (line 59), in this order:
- `` | `potter/l4-replayed/` | the pinned L4 outer's origin alone, then a second campaign on the same dataset and config replaying its outer cells (`scripts/offline_run.py::run_l4`, `--replayed-outer`): each replay files a part metered on the account book at the inner campaigns' bills (`served_leg.py::a_replayed_outer_cell_is_metered`) | ``
- `` | `potter/forked-drifted/` | potter's origin steered through the fork door onto its own overlay, resumed after its dataset's `origin.yaml` gained a sentence, then resumed on the restored definition (`scripts/offline_run.py::run_forked_drifted`): the drifted resume is refused `config_drift` on the box log (`served_leg.py::a_drifted_fork_resume_is_refused`) | ``

Ledger (`docs/specs/code-debt-cleanup.md`):
- R29's sub-bullet **A resumed steered fork that drifted** (`:483-484`): struck (knob landed: leg `potter/forked-drifted`; fact deleted).
- R16 row 1's re-test "a cell's hold is within a small factor of its bill": NOT reworded. Link 3, which it was to name, stopped; it stays for the next brief.

## Rows closed
- **A resumed steered fork that drifted** (R29 sub-bullet).

## Rows to file
- Under R16: **A send admitted past a lowered cap while the bench's set-aside is held.** On `potter/capped` the cap moved to $0.22072, and two `backend_cell` sends were then admitted with $0.19472 billed + $0.022 set-aside + their own $0.019284 hold = $0.236 and $0.238, past the cap. Either the admission does not count the set-aside the stop counts, or (d)'s reading must leave it out. Re-test: link 3's clause (d) over `potter/capped` (`h16b/link3-stopped.patch`).

## Symptoms
- `scripts/offline_world.py:185` (`FakeLLM`): no door drops a *cell's* send, so D6 (a reply banked off a dropped send) has no leg. Suspected root: R29 (a door for every fact).
- `promptpotter/infrastructure/llm/pricing.py:119`: a leg never refreshes rates, so `router.rates` (`offline_world.py:1137`) reaches no price. A replay with an unknown price cannot be built offline. Suspected root: R29.
