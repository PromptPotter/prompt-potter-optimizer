# h16c report

**Checklist:** (1) done: (d) restated reads green on `potter/capped` at base (largest $0.21672, $0.21872 ≤ $0.22072); new legs red on (b) alone · (2) NOT DONE: the door trial's second branch; **the reply's half is unjudged: no leg replays a metered optimizer reply** (`replay_metered` kinds: 17 backend, 10 bench, 0 optimizer) · (3) NOT DONE: the trial read as predicted and the rule red for its designed reason, but an existing rule, `row_spend_is_its_own_filed_bill`, reads red on the leg (stop-if) · (4) done: `capped_lag=CAPPED_LAG`, `hold_room=False` default (no door landed) · (5) done: 87 existing legs `UNMOVED; derived UNMOVED`, digests unmoved.
**For r16b:** neither rule is on `scn/r16c`: link 3's is not, and link 2's half is unjudged. Link 1's (b) is.

Base `ea9473a9c` (`origin/scn/r16b`, `fdecd1c57` its ancestor); `origin/main` dated Sat Dec 12 01:54:04 2026 +0100. `arc/h16c` = link 1 alone. Nothing under `promptpotter/`, `webapp/`, `examples/`, `docs/`, `CHANGELOG.md` changed.

| link | commit | scripts/ | tests/ | test_lines | test_facts |
|---|---|---|---|---|---|
| 1 | `9aabada72` | +38 −8 (2 BASELINE) | +84 −26 | 17612 → 17670 | 232 → 233 |

**BASELINE raised** (+58 lines, +1 fact): `test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run`, admitted for Money (a cap overshot by cells in flight); `_capped` lifted to serve both facts.
**Probes:** `git grep -cw CAPPED_ROOM -- scripts tests` 0 → 4; `def test_` in `test_spend.py` 2 → 3; `DROPPED_REPLAYED`, `ARMS_UNREAD` 0 → 0 (stopped).
**Gate** `gate.py --py --web --against ea9473a9c` at `9aabada72`: 32 checks, 2 red, each expected: `journeys` (`a_replayed_outer_cell_is_metered`, r16b's; link 1's (b)), `equals-main` (87 legs UNMOVED, `potter/capped-room(-apart)` `no base`). Digests equal at base and tip (`potter 10e1bcb7f16170d4`, `gepa d3748ff6df94af4d`, `capo 0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`, `levi 17e3ff89e80866a3`, estimator `e0fa60466fbdbb3b`); no decision or request moved for any optimizer. Walls: `capped-room` 3.7 s, `capped-room-apart` 3.5 s. No wipe, no key move, no paid call.

**Decided in-run:** link 1's two leg rows sit where h16b's patch placed them (after `capped-unmeasured`), not at the table's end: the lander re-places. Link 3's build asked the second arm as its own head-to-head (`h2h-apart`): `HeadToHeadRequest.budget` is every arm's own, so one request would cap the first arm too.

## Link readings

**1.** First step over the stored `potter/capped` book at base: (d) restated reads after the move `[0.21672, 0.21872]`, both ≤ cap $0.22072: green. On `capped-room` (d) max $0.21872 ≤ $0.249646. (a), (c), (d), (e) green; red, as designed: `potter: a cap lowered to $0.2496 as 3 sends out held $0.0579 over $0.0389 of room, spend_budget inside round 2 as its search counted $0.2207 with the bench's set-aside, -0.0289 on the cap (its dearest bill $0.0020); the 1 sends out at its last admission, the last a backend send, counted host/backend $0.0020 -- A SEND WAS REFUSED ON HOLDS OUT WITH ROOM SETTLED`.

**2 (stopped).** h16b's `dropped_once` build: the first `l1_critique` send dropped once and resent (bodies 0 and 1 byte-equal). The first optimizer call of each campaign: wire bodies hash `fb918aada1e6749a` vs `5a9655aa4e920f58` (`stable_hash` of the body, not `hash_call`); the first field that differs is `messages[0]`, the engine's critique prompt: the first carries `DETECTABLE MOVE — … ≈5 more of this round's 14 samples …` and `LIVE CAVEATS` (`panels.py::_r_detectable_move`, from the parent's θ), and `FAILING SAMPLES (10 …)` with 10 rows; the second neither block and `(10 …, 5 shown)`, and `response_format`'s `maxItems` 10 vs 5. That is engine state, no world draw, seed or id, so no world door is built. Diff: `h16c/link2-stopped.patch`.
**A cell's half:** `failed_send(httpx.RemoteProtocolError(...))` reads `sent=True, may_have_billed=True, resendable=True` (`CONNECTION`), so `CellSends.wait_after` returns a resend wait: **a dropped cell POST is resent**.

**3 (stopped).** Door `FakeBackend.unlisted_host` (served_by `UnlistedHost` on the unmeasured rows), off by default. Trial (cap 1000): no `no_rate`; first arm 170 `unread` bills; `a_cost_no_bill_can_be_is_kept_unread` green on the leg; the second arm's 24 replays read 11 `reported` $0.0 and 13 `unread` (usd null). Built leg: the second arm asked apart at $0.009642 (half the $0.019284 cell hold past $0.0 priced). Red, as designed: `justlogic.d234__05ed0a stopped [spend_budget], its ceiling $0.009642 counting $0.020184, under its 11 priced replays' $0.0 and its 13 unread replays' bounds $0.250692` (joined by kind: a replay line names no cell; every cell holds `backend_cell`'s bound). **Stop:** `row_spend_is_its_own_filed_bill` reds on the leg: `justlogic.d234__24fb16::cycle_ec08814be67d filed 0.00035999999999999997, row says ≥$0.000360`: the first arm's unread bills carry unpriced tokens, so its row serves a floor the rule never expects. Diff: `h16c/link3-stopped.patch`.

**Not in this chain:** D1's planner clause, D2, D3's and D6's older-data halves; D5's "no bound, no count" refusal (unjudged). CHANGELOG: none.

## Lander's lines (verbatim)

`docs/developer/offline-run.md`, after the `potter/capped/` row (line 55), in this order:
- `` | `potter/capped-room/` | `potter/capped/` with its cap lowered past the cells out by `scripts/offline_run.py::HOLD_ROOM` of their mean hold, its cells landing one tick apart (`--capped-lag=1`): a send held out by holds out waits for their release, and stops the run only with less than one hold of settled room (`tests/journeys/test_spend.py::test_a_send_held_out_by_holds_out_waits_for_them_and_never_stops_the_run`) | ``
- `` | `potter/capped-room-apart/` | `potter/capped-room/` with its cells landing `CAPPED_LAG` apart: it stops on the same count | ``

Ledger (`docs/specs/code-debt-cleanup.md` § R16), answering h16b's unfiled row **A send admitted past a lowered cap while the bench's set-aside is held**: not filed. The door admits one send while any room is left (`spend_book.py::_admits`), so its last admission may hold past the cap by its own bound; clause (d) restated (its own bound left out) reads $0.21672 and $0.21872 under $0.22072 on `potter/capped`.

## Rows closed
- None.

## Rows to file
- Under R16: **A cycle row serving a floor fails `row_spend_is_its_own_filed_bill`.** A cycle whose sends file `unread` bills carries unpriced tokens, so its tree row serves `≥$x` (`spend_rollup.py::bill_is_floor`), while the rule compares `bill_text(filed, floor=False)`. Its first leg is h16c link 3's `arms-unread` (`h16c/link3-stopped.patch`). Re-test: the patch's leg, that rule green on it. Root: the judge reads the served floor (a holdout change).
- Under R16: **D5's Compare-ceiling judge is unbuilt.** `an_unread_replay_meters_at_its_bound` and the `unlisted_host` door are in `h16c/link3-stopped.patch`, red at base only for D5, waiting on the row above.

## Symptoms
- `tests/journeys/served_leg.py:431`: `row_spend_is_its_own_filed_bill` never expects a floor. Suspected root: R16 (an unknown price is never read as a smaller one).
- `promptpotter/application/optimizers/potter/dispatch/injections/panels.py:841`: a second campaign's first critique of an identical origin drops `DETECTABLE MOVE` and half its failing rows, so no optimizer reply replays across campaigns. Suspected root: the parent θ is read per campaign.
