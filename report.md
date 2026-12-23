# l4w1: STOPPED at link 1, on a decision the tree contradicts

**Base** `2a7ecf5d0`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. **Built and pushed: `wip/l4w1` `67dc381ad`.**
**No `arc/l4w1`**: link 1 is the only link, so there is no green prefix. Nothing else is owed on it but the ruling below.

**The contradiction.** The brief accepts that a standing L4 outer "resumes no more" because its resume answers
`ConfigDriftError`. It does not. Run: a smoke outer paused at its origin on base, landed by this step, resumed by the tip.
It **resumed**, sent round 1's optimizer calls, and all 6 candidate cells it asked failed
(`no seat of this panel is the cell {'kind': 'seat', …}`), then closed the round. On base the same resume measures 8 of 8.
Def: `application/session.py::Launch.bound` restores the bank the cycle drew (`drawn_bank`), old pins included, so
`mint.py::resolve_resume` recomputes the hash that bank minted and finds no drift.

**Ruling wanted, one of:**
1. *No home holds a standing L4 outer* (the brief says none is live; the step's `did` lines name each): land as built.
2. *Resume refuses a drawn bank whose pins its roster does not hold*, in `resolve_resume`, before any send. I recommend
   this: it is the general hole, not the label's. It is outside this link's Owns, so I did not build it.

**Everything else in link 1 is proven** (appendix): each pin loses `kind` alone; every query, bank order, instrument and
instrument input is equal; no decision moved on any leg.

**One thing the lander must expect: base's committed `behaviour_keys.json` is stale.** Base's own offline run rewrites it
to the five values this branch files. The regeneration alone moves every treatment digest, and so every L4 instrument.
With that file current on base, digests and instruments equal the tip's.

**Gate** (`--against 2a7ecf5d0`): 33 checks, 4 red.
- `journeys`: 56 passed, 1 failed, `test_a_waiting_send_names_holds_that_were_open`, red at base.
- `doc-claims`: ledger line 560 cites `domain/archive_row.py::Grading`; base has the citation and no such def.
- `surface-ledger`: `package_lines` 114676 → 114771 (+95), the step. `BASELINE` is not raised.
- `equals-main`: the L4 legs' ids in requests, as § What moves lists.

The full gate ran on `56cae0b`. The one commit after it rewords a docstring and a printed line in `steps.py`; ruff, mypy,
`test_step_homes` and the step throwaways were re-run on it, the full gate was not.

**Lines:** `promptpotter tests webapp` +114/−21 in 11 files; `test_lines` 17540 → 17538; `test_facts` 239 → 239. No fact
added. No wipe.

---
# Appendices

## Proofs
**Guards at base:** `kind: Literal["seat"]` 1 · `source_pin=None` 1 · `1 < len(keys) < len(ranked)` 1 · `"world": keys.world`
none · `ctx.purpose` none · `exclude_defaults` in `optimizer_manifest.py` none (lv1 has not landed; struck by the stub).
**Label holders:** base, the brief's list, 105 in the yaml; tip, `steps.py` alone. `re-keys them all`: 0. All 11 family
files load; their 105 queries are byte-equal to base's.

**Throwaway (a)**, base with its regenerated behaviour keys → tip:

| | smoke | pin |
|---|---|---|
| pin less `kind`; query and order; instrument, root cycle id, rounds, Treatment by field, part ids | equal | equal |
| search draw `[2, 0, 3, 1]`, bench `[4]` | equal | equal |
| `dataset_hash` | `3c0719d4…` → `3f92cddf…` | `7c696672…` → `8f610ebf…` |
| outer root cycle id | `cycle_4c45edb2e1a5` → `cycle_1f7092176a49` | `cycle_f75d71838bf5` → `cycle_b4d90f9e1319` |
| 5 row keys, 5 inner campaign ids | moved | moved |

Instruments at the tip, for § Lander's checks 1. smoke: `00cd863db9acbf59 3e631e1d445ce4ca f2b96c6f0eb6ebf0
10fff9ffafb15f86 c7713ca0a5cb618b`. pin: `feffa20807b0d20b 74f7e795b66618cd 7fa28320bbb04f1a 9d5c90463daeb3bc
ed5bd704e2b2d47a`. Both panels are the offline world's materialized five tasks, not the files' two.

**Throwaway (b)**, on base-built homes of nested, l4-pin, l4-forked-resumed, l4-replayed: rosters, panels, outers and void
rows counted; a second walk says "nothing to translate" and moves no byte. `test_step_homes` passes. Homes
`2a9d18bc048cc5b8` and `88d7a519e9b05eae` were walked by that test, their `did` lines not printed apart. The resume: above.
**Throwaway (c):** `dev` and `trec` (19 tasks) come out byte-equal to the files edited here. Refused: the label not first,
a second kind, a trailing comment on it.

**Digests, base with its regenerated keys = tip:** estimator `0eaf045f5b3b9f0f` · capo `d43ea25852bcef98` · capo-pobb
`9e17a8454f79a54a` · gepa `5d35a45e156bad11` · levi `c0c8341de31f5ca1` · potter `c8602cf3c96fb307`. On base's stale file:
`09a81db5cbfe35f7`, `e73eda63fe98286c`, `cf7fbe6634c7da86`, `cb7fcc7f2032af15`, `5e87a6ab2c17e866`.

**Legs, both sides' files compared:** on every non-L4 leg compared, trace and requests are byte-equal. On the L4 legs
trace, requests and bills differ in ids alone; derived values are equal. Requests moved: nested/l4 4 of 5, l4-authored 4/5,
l4-forked-in-walk 8/10, l4-forked-resumed 8/10, l4-pin 4/5, l4-renamed-rows 4/5, l4-seat-refused 2/2; l4-replayed none.

**Fold print:** `_cv_loglik` was entered on none of the eight L4 legs, at base or tip; `graduate_ruler_model` chose 1PL on
all, by the lines each leg ran.

## Holders and hunks to name in the commit body
- `scripts/offline_run.py` (judge file): its two panel dicts lose `"kind": "seat"`, the hunk house rule 2 allows.
- The step also edits `projects/*/materialized/*/panel.yaml`, a holder the brief does not name: every L4 leg's home has one.
- Key `b4a64a69a794c846` → `2be26d1824a08ac7`. Regenerated: `landing_key.json`, `data-root.generated.json`, `behaviour_keys.json`.

## The ruler drop bites on nothing today's code files
L4's terminal node declares no `is_llm` observation (`domain/l4/cells.py::InnerCells.pipeline`), so
`measurement_provenance.py::grade_answer` gives an L4 row at most B and the ruler takes A alone. No home I read holds an L4
ruler row. The drop is kept as briefed, for homes older code wrote, and proven on planted rows (4 dropped, neighbours kept).

## Rows closed
None until the ruling. Then row 1, **A label sits in every key.** Rows 2 to 4 are link 2's.

## Rows to file
- **A resumed cycle's drawn bank is never checked against its roster** (`session.py::Launch.bound`,
  `mint.py::resolve_resume`): the outer buys proposals whose every cell must fail. Root: the bound session joins two
  records of one panel and refuses no mismatch. Re-test: pause an L4 outer, change a task's identity, resume; it must refuse.
- **`ruler.jsonl` is keyed with the pin** (root R19), as the brief words it.
- The brief's new root, for link 2: **L4 has no noun of its own for a thing the product names.**

## Symptoms
- `PinnedCell.from_pin` ignores the pin's `instrument`, so a resumed outer whose instrument moved seems to run the new
  instrument under the old row key. Read, not run.
- `steps.py::_b1b_seats` (frozen) reads `result.cost_usd`, which no line files, so its cost always prints unknown; the bill
  is at `result.pipeline_data.step_tokens.<node>.cost_usd`.
- `_l4_rows_voided` looks in workspaces where a roster held the label; a bank in any other workspace is not named.
- The two symptoms the brief lists on transcripts and `ConfigDriftError`'s wording stand as it states them.
