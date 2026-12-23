# r16p: what a bound has left is unknown where its count is

**The link moves none of the five behaviour keys, nor the estimator, nor any leg's decision, request or derived file,
so it can land before the L4 freeze.** The one move is the base's own: commit 1 regenerates potter's stale key,
`8787437d78b4d73b` → `ef7fcfcae44c8c9c` (accepted), and `treatment:potter` follows it, `0bd1333c2cf7e2d7` →
`bf460375d4875121`. The base with that key file gives the same digest. A door's answer does change in one state no leg
reaches (below).

Base `4aad77d4f`; `origin/main` is dated `Fri Dec 18 12:00:05 2026 +0100`. Tip `arc/r16p` = `5813ac500`, the same
tree as `wip/r16p`.

| commit | package +/− | tests +/− | `package_lines` |
|---|---|---|---|
| `bb50ce433` potter's key | 1/1 | 0 | 115285 |
| `5813ac500` the link | 194/210 | 3/3 | 115285 → 115269 |

`test_lines` 17512, `test_facts` 239 throughout. LEAN: −16. No fact added, no step, no wipe.

**Gate** (`--py --web --against 4aad77d4f`): 33 green, every leg UNMOVED. The first build failed: it filed the bench
reserve as unknown over an unpriced part, and `potter/capped-unmeasured` stopped `no_rate` in round 1. The one rebuild
files the reserve as the base does.

**Left and door, base → tip** (both axes, one and two levels)
- Bounded, unbounded, counted: same figures and answers; no bound prints `inf`, not `None`.
- A call out with no figure on the bounded axis: admitted → refused `no_rate`. It stops the run until a
  resume; it does not wait. By reading, not by a run: a cap set while an unbounded call is out reaches it.
- Billed with no bound, set aside with no figure: unchanged.

**Decisions**
- 1, 2, 4, 5, 6: done as briefed.
- 3, half: `_bench_counted` returns its bucket, which counts its unpriced parts, and `CampaignShare.spent` says when it
  is a floor. The filed `BenchPasses.reserve_usd` still does not; its row is cut to that.

**In-run**
- `CampaignShare.spent` keeps its figure beside a floor flag, its refusal saying "at least $X".
- The coupon side still counts known figures only.
- Outside the named files, by the census: `spend_rollup.py`, `money_text.py`, `records/money.py`, `bench/fork.py`,
  `account_activity.py`, `install_spend.py`, `account_spend.py`, `campaign_store.py`, `llm/base.py`.
- `tests/edges/test_spend_outlives.py::ceiling_counts_now` re-pointed; no judge file touched.

CHANGELOG: "A run capped while a call with no cost limit is still out now stops (`no_rate`) at its next call instead of
sending past a count it cannot read; resume it once that call has ended."

## Rows closed
- **A run passes its ceiling with no overshoot served** (by design)
- **A round recounts the spend book per send** (decided against; `docs/decisions.md` § 0003)
- **`None` says both "unbounded" and "never learnt"**
- **`UserSpend.plus` sums rounded sums pairwise**
- the `token_bound_of_bytes` nit

## Rows to file
None new. **A total does not say what it left out** is already cut, in the link, to **A bench set-aside does not say
what it left out**.

## Symptoms
- `promptpotter/infrastructure/llm/spend_book.py:633`: the unknown-count refusal advises lifting the dollar cap even
  where the token axis is the unknown one. Suspected root: the refusal is not told which axis is unknown.
