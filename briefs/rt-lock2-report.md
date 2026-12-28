# rt-lock2 · stopped at link 2; link 1 is on `arc`

**Base** `d2137b2f11`; `origin/main` is of Sun Dec 27 14:26:32 2026 +0100. **`arc/rt-lock2`** `6201b6a6c`: link 1. **`wip/rt-lock2`** `d1fbc16d5`: link 2 on top. Links 3 and 4 are not built: no menu changed.

## The stop
Link 2 may move no request. It moves 19 of 2,138, all in `potter/crossed`, `crossed-l2` and `crossed-resumed`.

**Cause.** The recombination prompt lists each arm by its id, and a crossover's description names both parents by id. An id hashes every recorded setting, the host included. With ids mapped one to one, those 19 requests are equal, and so are the decisions of all 89 legs. A second build cannot pass while the prompt prints ids, so none was made.

**To decide:** land link 2 with this proof (recommended: the text differs in ids alone), or first let the prompt name arms by place, which moves those requests once.

## Links
| | commit | hand-written | package lines |
|---|---|---|---|
| 1 race draws by place | `6201b6a6c` | +19 −31 | +14 −23 |
| 2 `accepts` honoured, wip | `d1fbc16d5` | +19 −16, grows | +14 −10 |

Ledger, base → arc: `package_lines` 110642 → 110633; `test_lines` 16744 and `test_facts` 234, both unchanged. Gone: `_fold_of`, `walk_order`.

## Proof of link 1
- `gate.py --against d2137b2f1` at the tip: 31 of 32 green. Red: `equals-main`, as the brief expects.
- Decisions move once: potter 43 legs, capo-pobb 3, controlled 2, nested 2. capo, gepa and levi: none. Requests follow in `crossed`, `crossed-resumed`, `rebased`.
- Broken off and resumed against unbroken: `journeys` green.
- Renaming every id moves no decision: link 2 renames them in every leg it reaches, and 0 of 89 legs differ, `potter/rebased` included.
- Calibration had the same fault: its 1PL/2PL folds hashed the arm's id. They now hash its place.
- Treatment digests move for capo, capo-pobb, gepa and potter; levi and the estimator stand.

## What a user would notice
A cut near its threshold may fall the other way, once.

## Decided in-run
- Link 2's list is every call key but `route_order` and `top_p`, plus six named ones, taken from the last chain's reading of the backend.
- Link 2 did not get the full gate: rules tests, offline run and journeys only.

## Owed
The decision above; links 2, 3 and 4.

---

## Rows closed
- **A race's draws depend on how its arms are named** (R37, now 2 rows)

Link 2, if landed, cuts R23's "A call key the backend never sends is taken in silence" to its open half.

## Rows to file
- **A proposer's prompt names an arm by a hash of its settings**: the recombination list prints each arm's id and `variation/members.py` writes `crossover of <id>, donor <id>`, so a recorded setting no request carries still changes the request, and its banked reply is bought again. Root: a prompt names an arm by its place (`C1.3`), as the history lines beside it do. **Re-test:** rename every id; no request of `potter/crossed` moves.

## Symptoms
- `promptpotter/application/optimizers/potter/dispatch/injections/catalogues.py:180`: `entry.id` in the prompt; root as above.
- `promptpotter/application/optimizers/variation/members.py:112`: the same, in `changes_description`.
- `promptpotter/application/optimizers/gepa/members.py:180` and `levi/members.py:581`: a parent named by `id[:6]` in a description; not checked whether a prompt reads it.
