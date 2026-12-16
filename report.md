# h02b report: STOPPED at link 2 (an engine finding). Link 1 on `arc/h02b`; link 2 red on `wip/h02b`

**ENGINE FINDING.** The new leg `potter/l4-forked-in-walk` builds, and both new rules are green on it, but the existing `cells_as_filed` is red on it: `…::cycle_c3703e035671/r1/26abe4a1a7df36b9 files ((cells, replayed), verdicts) ((1, 0), 0), served None`. It is not L4: potter `--hardness=4 --pause-in-walk=2 --diverge` is red the same way (`r2 … ((1, 0), 1), served None`), and the L4 launch stopped at its pause is green. A cycle paused inside a round, then forked at run init (REBASED), stops serving that round's arms on its dashboard, while its ledger still files them. The rule is left unedited, and link 2 is not on `arc/`.

Checklist: [link 1 probes TAKEN: "offline run billed" 1 → none; `BILL` none → 3 + 4] [throwaways TAKEN: (i) `…/arrived …: billed $0.61162: its backend answered $0.612 of cells, its LLM $0.00162 of sends`, and the same edit at base exits 1; (ii) `…fork_a13c2348: billed $0.02844 … LLM $0.02944 of sends`; (iii) `banked filed no bill`] [raises: script `:1016`, `:1025`; engine `:1053`, `:1055`, `:1063`, `:1077`] [act: the watcher. `pausing_in_walk` never presses, because round 1's inner runs replay every cell, so no `before_answer` fires] [paused launch: entered [0,1], closed [0]; 5 inner runs finished (12 cells each), 1 paused (8 cells); identical in 3 builds] [wall 29 s] [clauses 1 and 2 green; throwaways red (clause 1 `(128, 129)`, bill green; clause 2 `paid again for (…, '4d38055106dd9f6f')`); r02b link 2 reverted (`spawn.py:169`): both rules red, both legs built] [`--against d416abca2`: 90 UNMOVED, new leg `new leg`] [digests and key files equal] [house rule 1's diff empty] [STOPPED: `cells_as_filed` red, above].

Base `d416abca2`; main last `Sat Dec 12 01:54:04 2026 +0100`.
- **Link 1** `c93066504`: scripts +14/−9, tests +35/−0; test_lines 17521 → 17556, test_facts 233 → 234; `--changed` and `offline-run,journeys` green.
- **Link 2** (`wip/h02b` tip): scripts +83/−7, tests +54/−1; test_lines → 17609, test_facts → 235; `parent_inner` in tests none → 5; "forked-in-walk" none → 1; leg rows +1; journeys 44 pass, 1 red.
- Decided in-run: clause 2 keys a cell by `(individual_id, sample_key)` (the fork's arms differ, so its runs share no `inner_cell`, yet it meets all 8 cells); "paid" means `cached` is false; the watcher skips `NotFoundError` while an inner campaign is mid-mint.

## CHANGELOG line
none: judge only.

## offline-run.md row
| `potter/l4-forked-in-walk` | `--l4-forked=smoke --pause-in-walk=1` | an L4 outer paused inside round 1 (an inner run unfinished), resumed into a fork at run init, the fork paused and resumed |

## Rows closed
**No rule reads an L4 fork's inner tree** — closes only after the finding below is resolved and link 2 lands.

## Rows to file
- R30: "**`banked` holds four engine verdicts as builder raises** (h02b, 12-16): `scripts/offline_run.py::banked` raises where a manual launch sent or serves bench cells, where inner campaigns share a cell, and where a bank row left the fence. Each is a verdict on the engine that leaves no leg to read when it fires, as its bill check did until h02b. Root: a builder checks its script, a rule judges the engine. Chain: r30j, file `scripts/offline_run.py`, `tests/journeys/served_leg.py`. **Re-test:** `git grep -c "raise SystemExit" -- scripts/offline_run.py` inside `banked` reads 2 (the two script checks)."
- Under the dashboard fold's root (new): "**A cycle forked at run init from a pause inside a round serves none of that round's arms** (h02b, 12-16): its ledger files the walked arms and their cells, its dashboard serves `None` (`served_leg.py::cells_as_filed` red on `potter/l4-forked-in-walk`, and on potter `--pause-in-walk=2 --diverge`). Suspected root: REBASED drops the parent's open round from `DashboardFold`'s current round. **Re-test:** `gate.py --only offline-run,journeys` with h02b link 2, `cells_as_filed` green."

## Symptoms
- `scripts/offline_run.py::counted_in` (`:1356` at 818388667) never carries `measured_usd` (harmless while `cell_usd` is 0).
- `scripts/offline_run.py::pausing_in_walk` reads `current_round()`, the sender's round, and indexes the outer's `proposals`. Under L4 the senders are inner runs, and in round ≥1 they send nothing. Its act cannot pause an L4 outer, so the watcher stands beside it.
- `scripts/offline_run.py::_inner_runs` raises `NotFoundError` while an inner campaign's directory exists without its record (mid-mint).
