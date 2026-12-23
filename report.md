# sg2: a seat reads its own campaign's ruler, and nothing else

Base `cc3418ad0`; `origin/main` last commit Fri Dec 18 12:00:05 2026 +0100. One link, tip `arc/sg2` = `f172107cf`.

**Read first**
1. **The estimator does not move.** Regenerated it is `e51e39f5409ce5e6`, the value lv1c read at base. So a seat banked under the old reading (a resumed outer's arm, or any seat bought on a home that already held ruler lines) replays under the new one. Your call before the L4 freeze.
2. **Decision 1 does not make a seat a function of its key yet.** `ruler.jsonl` is the account's, and `inner_campaign_id` is content, never asker nor instrument. A second outer that re-runs a seat (deeper, or its instrument moved) mints the same id and reads the first run's lines as its own. Measured at the tip on `pin`, inner rounds 2 → 3: on a used home round 1 opens on 3 lines it never folded, and requests and decisions move in 5 of 5 seats against a fresh home; two fresh homes are byte-equal. On `smoke` the reach widens and nothing moves. The same definition asked again spawns no seat. The deletion does not close this, so it is filed below, not fixed.

| commit | `promptpotter/` | tests | whole diff |
|---|---|---|---|
| `f172107cf` | +9/-21 | +1/-1 | +16/-27 |

`test_lines` 17524 → 17524, `test_facts` 239 → 239, `package_lines` 116050 → 116038. LEAN: net -12. Facts added: none. Wipes: none. Landing key: unmoved. Holdout: no hunk.

**Reproduction** (`pin`; an outer paused at its origin, resumed with an arm that edits only `l3_plan`, which no seat calls)

| | origin's seats | arm's seats |
|---|---|---|
| base | since 0, no foreign line | since 15, 6 or 9 foreign lines; no request equal |
| tip | since 0, no foreign line | since 0, no foreign line; every optimizer call replays the origin's; decisions equal but for `cached` |

First difference at base: the first `l1_critique` request, in its DETECTABLE MOVE and θ caveat text.

**Order:** a `smoke` outer, its panel forward and reversed, 21 seats: requests and decisions equal. Base is equal here too, so this proves no regression, not the fix.

**Gate** (`--py --web --against cc3418ad0`): 33 checks, 3 red. `offline-run` and `served-values` are the stale files red at base; I committed none of the regenerated ones. `equals-main`: four legs moved, every one a resumed L4 outer, plus one file of `nested/potter/l4` (Appendix A). Digests: base = tip.

**Decided in-run:** `enter_inner_cell` pins `ruler_version=0` and takes no spawn context.

**CHANGELOG:** "L4: a resumed self-optimization run now measures its new candidates on the same footing as its origin."

## Appendix A: what moved

| leg | first moved read |
|---|---|
| `potter/l4-authored` | inner critique's θ caveat; 3 of 5 outer requests, by the inner token counts and spend they quote |
| `potter/l4-forked-in-walk`, `potter/l4-forked-resumed` | the inner transcript line "R1 θ withheld" the outer critique quotes |
| `potter/l4-renamed-rows` | inner critique's DETECTABLE MOVE and θ caveat |
| `nested/potter/l4` | trace unmoved; `export.json` alone, `ruler.own.since` 5 → 0 |

No leg outside L4, no treatment and no head-to-head leg moved.

## Appendix B: what a seat reads past its campaign (decision 4)

Read in the code; only the ruler row was measured.

| read | def | verdict |
|---|---|---|
| walks, populations, sample folds | `archive_queries.py::load_population`, `signed_populations`, `sample_fold_rows` | own |
| earned blocks | `earned_blocks.py::mine_earned_blocks` | own (none) |
| sibling failures | `bench/cycle.py::_sibling_runtime_failures` | own forks |
| bank, its order, partition, block packs | `session.py::drawn_bank`, `Stores.block_packs` | content |
| archived answers, optimizer and grader replies | `walk.py::WalkState.replay`, `LLMReuseCache` | content |
| ruler | `difficulty.py::ruler_clock` | own by id, **shared** across outers: item 2 |
| saturation verify | `held_out.py::verify_candidate` | **shared**: row 2 |
| an answer's grade | `difficulty.py::ruler_rows` | **shared**: row 3 |
| cell price, prior-run notes, bench read count | `measured_cell_price`, `open_cycle.py::_enter_init`, `archive_queries.py::bench_reads` | shared; notes and counts, I found no request or decision reading them |

## Rows closed
None names this.

## Rows to file
- **A seat's own ruler lines are its id's, not its run's** (R16). `inner/spawn.py::inner_campaign_id` names a seat by content and `RulerFold.campaign` files that id in the account's one `ruler.jsonl`, so a deeper or re-instrumented outer's seat opens on an earlier outer's lines. → a fold and `RulerOwn` name the seat by its path (the outer cycle, then the id). Lines already filed under the bare id need a migration step or a ruling. Re-test: `pin` at 2 then 3 inner rounds on one home; each seat's round 1 opens on 1 line, today 3.
- **The loop's saturation verify picks rows off the whole archive** (R16). `held_out.py::verify_candidate` subtracts `measurements_for_config(predicate)` unscoped, so which rows a seat verifies, and what its own walks then hold, follows what any campaign measured. Reached only where a crown reads fitness 1.0. → under `ArmOf`, subtract its own walks' rows alone. Not reproduced.
- **A replayed answer's grade is its buyer's** (R16). `difficulty.py::ruler_rows` folds grade-A answers alone, so a cell first bought by a steered cycle (grade B) leaves a seat's ruler, and the same cell bought by the seat enters it. Decided for Optimize (`decisions.md`, babysit); open for a seat. Not reproduced.

## Symptoms
- `docs/specs/roadmap.md:353` "One ruler per outer cycle (landed with `l4-valid` …)" is no longer true. Not mine to edit.
