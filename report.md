# r16m: STOPPED at link 1. The code is built and proven; one judge line blocks it

**Needs you:** rule on `r16m-holdout-recut.patch` (one line, `scripts/offline_run.py::campaign_derived`), and on finding 1.
`arc/r16m` is not pushed. The link is on `wip/r16m` (`51c308d1d`, two `wip:` commits to land as one).

- **Base** `2a7ecf5d0` (`origin/land/b2`; main is at Fri Dec 18 12:00:05 2026 +0100). Every guard held. I found no CI run
  for this sha, so "its gate ended green" is unconfirmed. The three reds `wave-6.md` names are there; I went on past them.
- **Built as decided:** `Spawned.room` gone, a spawn admitted at its declared budget, `prices_sends` asks the enclosing books.
- **Size:** `promptpotter/*.py` +8/-12, tests +2/-2, `test_lines` 17540 and `test_facts` 239 unchanged. No fact added.

## Why it stopped
Leg `l4-authored` passes at base and fails on the tip: `the canon places no minted id at 'a0411b65'`.
1. **Two sibling seats now send one byte-identical `l1_critique` (round 2), so the second replays the first's banked reply**
   (`cached: True`; 3 of 3 tip runs, 0 of 3 base runs). At base the leaked room (`$999.98` / `$999.99`) kept them apart.
2. The replayed reply carries the sibling's tag. So one inner `l1_generate` request and the outer's `l1_critique` and
   `l1_generate` move beyond the spend text (`critique e70b7ffe.1` -> `a0411b65.1`; `7k tokens` -> `6k tokens`). That is a stop-if.
3. `campaign_derived` gives each inner campaign's canon its own cell alone, so it refuses a sibling's.

**With the patch, in a throwaway clone:** every leg passes, the keys are a fixpoint, and the journeys' one red is base's own
(`test_a_waiting_send_names_holds_that_were_open`).

---
# Appendices

## Probes (base -> after)
1. `drawn.room|room: Amount`: 2 -> 0.
2. Ledger lines with ` · spend `: inner 84 -> 0; outer 5 -> 5.
3. Outer at $1000 against $700: inner requests differing 84 of 84 -> 0; inner decisions equal on both.
4. Seat admitted beside a $0.95 hold, then released. Its first $0.10 send is admitted on BOTH (the one-send overshoot, so the
   brief's "refused" is wrong there). The next: refused at its $0.05 share -> admitted. $0.95 past the outer: refused on both.
5. Outer capped at $0.002: seat and outer end `spend_budget`, no row for that seat, a raised cap resumes. The seat's words:
   `the cycle's $0.000560 share counted ...` -> `the next cell was not sent: the $0.00200 cycle's share ... is used up`.
6. Price list unreachable, nested book: raises under a capped root, `None` under an uncapped one, on both.

## Gate and legs
- **Tip gate, unpatched:** red are `offline-run` (that leg), `journeys` and `equals-main` (no potter entry to read), and
  `doc-claims` (base's `Grading`). The rest is green.
- **`equals-main` itself never ran to a verdict.** I compared the traces and `derived.json` of both builds with my own script:
  94 legs unmoved; `l4-pin`, `l4-forked-in-walk`, `l4-forked-resumed`, `l4-renamed-rows`, `l4-replayed`, `l4-seat-refused` and
  the nested leg move in inner requests and derived files, decisions equal. `l4-authored` moves one decision leaf:
  `harness.llm_calls.L1CritiqueOutput` 28 -> 27.
- **Digests:** `estimator` `0eaf045f5b3b9f0f` -> `8d183ccd8def20d9`, by its 84 inner requests alone. The five fingerprints equal
  `wave-6.md`'s true base values; treatment digests are equal once base's stale key file is regenerated. No landing key,
  step or wire file is touched. **Every banked outer L4 row, a pilot's included, is asked again.**

One inner request, whole diff: `- ROUND 1 of 2 · spend $0.00 of $999.99` / `+ ROUND 1 of 2`

## For your ruling: finding 1 outside the offline world
`LLMReuseCache` keys a reply by its request, so sibling seats that reach one prompt will share one reply in paid runs too.
Inferred from the key, not measured on a paid run. It bills less and matches "an identical cell replays", but the seat that asks
second depends on scheduling, and its token count (which the outer's prompt shows) falls with it. If seats must draw apart, the
root is the request's key, not the money text.

## Census: readers of a seat's share, now unbounded
- `served_dashboard.py::_allotment`, `session.py::run_stop_record`, `opening.py::open_spend_book`, `admission.py::land_admitted`,
  `bench/fork.py` (the in-run cut, `None`-safe), `node_context.py` (`spend_cap_usd`, read by `panels.py` alone): no edit needed.
- `spend_book.py` (`left`, `exhausted`, `_room`, `_refusal`, `refuse_unpriced`, `refuse_unbounded_replay`, `reserve_is_own`):
  each reads an unbounded axis as no bound; the enclosing levels still bind.
- `StopSpend.counted_words` ("the cycle's unbounded share"): not reached in probe 5.
- Shared def touched in `spend_book.py`: `prices_sends` alone.

## Rows closed
None on the ledger: the fault had no row. If one was filed under § R16 ("A seat's ceiling is what its asker had left when it
started"), strike it when this lands: its re-test holds (probe 3).

## Rows to file
None beyond the ruling above.

## CHANGELOG (`### Fixed`)
In a self-optimization run, an inner campaign no longer sees or inherits what was left of the outer run's budget when it
started. The outer cap still bounds every call.

## Symptoms
- `docs/operations/persistence-and-state.md:103`: "no ceiling is ever passed" is wrong; a share admits one send of any bound while
  room is left (`spend_book.py::_admits`). The brief names this one; probe 4 shows it.

## Decided in-run
- `behaviour_keys.json` was regenerated by calling `offline_run.py::behaviour_keys` on the tip's legs, since a build with a failed
  leg writes no keys. The patched clone's full build then read both key files `unchanged`.
