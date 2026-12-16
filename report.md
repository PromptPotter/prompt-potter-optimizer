# r16b report

Arc `arc/r16b` = links 1-3 (green prefix). Link 4 STOPPED; links 5-6 are successor **r16c**'s.

1. NOT RUN: link 4 stopped before its edit landed; the frozen red (`l4-replayed`) stays the only journey red at link 3.
2. run: base `spend_budget | backend_cell was not sent: the $0.221 cycle's share … ($0.191 billed …, $0.0220 set aside for the bench, $0.0386 in calls still out)`; link 1 `spend_budget | the cycle's $0.221 share counted $0.219 billed + priced at our rate`. token_usage 113 = 113.
3. run: waiter pending on 2 holds; close $0.10 → admitted; close $0.50 → refused; race `['w4 admitted','w3 HeldOut, waits again']`; reservation sends admitted beside the waiter; fold `waiting {id} → []`. SendWaiting lines: capped 4. One-ticket backpressure variant NOT RUN (the waiter waits before any ticket by construction). Dead holder NOT RUN (keeps base's `money.holding` skip).
4. run: inner `fits` 50 → 0. money_on count NOT RUN: legs run in child processes, cProfile counted 0.
5. run: offline card (131072, OPENROUTER_RATE) 4 turns/4096: $0.2367 → $0.0526 at 16000. Past window → ValueError. 80,559-token request → CellHaltedError HALTED, 0 sends.
6. run (read): 5 rows × $0.00072 = $0.0036, EQUAL to the judge's book. Step home NOT RUN: the link stopped.
7. run: h16c's two rules count 0 on `origin/scn/r16c` → links 5-6 to r16c. terminus-2 (harbor 0.22.0) reads the limit only via `get_model_context_limit` (:573, :965): stop-if clear.
8. run: L 88d7a519e9b05eae→b599664af0e83d62 (link 1), unmoved at 2-3; P b979041b414e63df→a5e2ce66faf06d78 (link 1), unmoved at 2-3.
9. NOT RUN/red: `gate.py --against ea9473a9c` reports offline-run FAIL and equals-main FAIL, "ea9473a9c's offline run filed no base". The base worktree's potter gate-lost/banked-arms legs refuse "data root was written under landing key b599664af0e83d62, which no step leaves". This is a desk defect: the base tree shares the clone's editable venv and leg store with the tip. It is outside my set, so I did not touch it.
10. Link 4 stopped. Green prefix = links 1-3. Patch kept off-tree.

**Link 1** c5ab99aa2: pkg 10 files +331/−146, tests +1/−3; test_lines 17612→17610, test_facts 232→232; digests both sides equal. Decisions unmoved everywhere; potter/capped requests and derived moved (terminal above, +SendWaiting lines).
**Link 2** 666177e04: pkg +18/−9; tests 0; ledger 17610/232; all unmoved.
**Link 3** 047d34f5c: pkg 2 files +54/−18, tests +13/−9 (`test_send_bound` `_seam` re-point); 17610→17614, 232→232; probe `context_limit` harbor 1→12, capabilities 0→6; all unmoved.
Digests both sides: estimator e0fa60466fbdbb3b, capo 0a6ea75d84178122, capo-pobb 44d724e3ee2a5d44, gepa d3748ff6df94af4d, levi 17e3ff89e80866a3, potter 10e1bcb7f16170d4.

**Link 4 stop:** with its edits, `build_specs.py` printed "unchanged … landing_key.json" (b599664af0e83d62). `_ARCHIVE_SHAPES` files cells as `Parsed(answer_of, FILED_ROW)` with an open `cell_report` Mapping, so no key hashes the recursion's report. Meanwhile `read_inner_report` is strict, so every old row's `cost`/`tokens` would refuse, and no step can go b599→b599. Root, outside the set: the inner report's shape must enter the archive row's hashed shape.

## Rows closed
- **A cell is held far above its bill** (links 1-2). Re-test, reworded: "`potter/capped` stops on the stop read (its terminal detail names no call still out), at `FakeBackend.lag` 1 as at 40".
- **An agent episode's hold is about 2,500× its bill** (link 3; the paid re-test is the lander's).
- **A send admitted past a lowered cap while the bench's set-aside is held**: answered, not built. The set-aside is in `counted` and `_admits` admits one send while room is left (0.22072 − 0.19472 − 0.022 = 0.004 > 0). That is the door's stated rule, not a defect, and h16c restates the clause.
- NOT closed: **A replayed L4 outer cell files no replay part, so it meters no incurred ceiling** (link 4 stopped).

## Lander's lines, verbatim
- Row 2: declare `context_limit` so that `#cells × 16 × (0.0016896 + L×1e-7) ≤ 0.50` on the offline card (4 turns/4096). At 16000 a cell holds $0.0526, so 9 origin cells fit $0.50. Scaling #100's $1.01 by the same ×0.18-0.22 gives about $0.18-0.22 per cell at 16000, so 2 cells fit. #100's real config is not in the repo: re-derive it at the paid check.
- CHANGELOG (`[Unreleased]`):
  - **Fixed: a run near its spend cap no longer stops early.** A cell planned just before the cap was lowered, or while other calls were still out, was refused although the money already spent left room; the run ended short of its cap. It now waits for the calls that are out and stops once what was actually spent reaches the cap. (link 1)
  - **Added: `context_limit` for agent tasks.** A Harbor agent node can declare the most context an episode may use; the agent summarizes against it and the run reserves money for that much, not for the model's whole window, so a small budget can run agent tasks. (link 3)
  - Link 4-6 lines: held for r16c.

## Standing under R16
- A nested run's send asking past its job's hold is still REFUSED on sibling runs' holds with settled room left at its spawner's level. Rule 4 waits only on the book's own level: a wait there could wait on a sibling that waits on it. The same holds for a send asking past its own cell's reservation.
- **A round recounts the spend book per send**: link 2 adds one `fits` read per enclosing level; count not measured (item 4).
- dbllmbench `spent=` 8 → 0 stays a nit: a cell's failure shape, not a hold's size.

## Symptoms
- harbor `failure()` raise leaves `_run_episode`'s earlier attempts' spend out of the error's `spent`.
- Cold archive (`ArchiveFile.COLD`) is not translated by steps.
- `build_ts_types.py:622` and `evidence/read.py::_spend_to_round`: as the brief names.
- `gate.py --against` desk defect (item 9).
- `SpendBucket` carries no model/provider, so a rate-priced inner node would replay unread (none exists on any leg: l4-pin 21, l4-authored 13, l4-replayed 5, nested 21 inner rows, all "reported").

## Step counts
Link 1's None step (88d7a519→b599664a): no committed home bites it. `origin/wip/r02b` and `origin/wip/h10b` hold only `step_homes/437e5045d3700d5a/`. Link 4's home was not built.

Base ea9473a9c; `git log -1 --format=%cd origin/main` = Sat Dec 12 01:54:04 2026 +0100.
