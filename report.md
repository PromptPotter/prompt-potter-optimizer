# pl1: three links built, proven, pushed (`arc/pl1`, 7aa05bc)

Base `9ad6245bf` as the brief names it (committed 2026-12-23). **It is not an ancestor of `origin/release/next`** (58541eb64). `origin/main` last moved 2026-12-18.

| link | commit | `promptpotter/` (no assets) | tests |
|---|---|---|---|
| 1 an eliminated arm leads no round | a80c552 | +48/-32 | +6/-12 |
| 2 L1 is shown every field it is offered | dc721a0 | +21/-19 | 0 |
| 3 one fold of the line's reads | 7aa05bc | +33/-26 | 0 |

`test_lines` 16641 → 16635, `test_facts` 225 → 225. **LEAN missed:** `package_lines` 107728 → 107753 (+25), the fixes' own substance. `p_reads` 283 → 284, a baseline raise: `Lineage.line_reads`.

## Proof, red at base and green at tip
1. **No standing leg shows it:** no base leg has a cut arm leading. Probe on `decide`, same rows: base crowns the cut arm, tip crowns its uncut sibling, and holds where only the cut arm stood. Held by: one new row in `test_election.py`'s table.
2. On the standing potter legs, 376 of 391 L1 calls offered a field the panel hid; now 0. No leg scripts an `edit_anchor_not_one_span`, so the refusals themselves are not reproduced.
3. World probe (uncommitted), rewind fork at round 2, 200 rows: base redraws 20 of 20 rows of both replaced rounds and files `seen_rows` 0; tip shares none. Unforked draws are the same. On the legs, `l4-forked-in-walk` and `l4-forked-resumed` file 4 at the fork's round 0, was 0. No standing leg shows a moved draw.

## Gate `--py --web --against 9ad6245bf`
32 checks, **one red: `equals-main`, by design**. No leg's decisions moved. What moved: requests on the potter, nested and controlled legs (the new labels); `seen_rows` on the two forks above; one `config_key` in `l4-renamed-rows`. capo, capo-pobb, gepa and levi's own legs: UNMOVED.

## Keys and digests
- potter: links 1, 2, 3. estimator `00484e8f` → `bc78d280`: link 2 (its corpus hashes L1's requests).
- capo, capo-pobb, gepa, levi: link 3 (shared contract and close), traces unmoved. All five treatment digests moved.
- **Stale at the base:** the five committed optimizer keys. `served-values.generated.ts` was regenerated in link 1; I take that as stale too, not checked at the base.
- Wipes: banked origins of all five optimizers re-key.

## Decided in-run
- The old broad predicate is now `leaves_reading`; `is_leader_eligible` means what it says.
- Empty open fields count as neither held nor stale in the behaviour checks.
- `line_reads` reads the line's ledgers at each draw, close and L1 panel, for every optimizer's close.
- STAND ON still lists cut arms, which are then declined.

Shared defs touched: `domain/arms.py`, `optimizer_contract.py` (`Lineage`, `ClosingRound`), `bench/line.py`, `bench/node_context.py`, `runner/round.py`, `runner/measure.py`, `mask/{load,record,backprop}.py`.

## Rows closed
Roadmap's open question "whether a cut arm is a legal parent". No ledger row.

## Rows to file (for `of1`)
- A leg where a cut arm ranks first. **Re-test:** a close whose leading arm is eliminated at 9ad6245bf.
- A leg whose rewind fork discards a round, on a bank with unread rows. **Re-test:** the fork's first draw shares no row with the round it replaces.

## Symptoms
A fork declined because only cut picks remain is worded `NO_LEVEL`.
