# r16k report

**Links 1 and 2 are built. Link 3 is stopped, as decision 6 asks: the tag is reply text the offline world writes, not an id the engine mints.** Base `71ad67f8a`; origin/main is at 2026-12-18.

| link | commit | `promptpotter/` | tests |
|---|---|---|---|
| 1 | `aae0e4afa` | +9/-17 | +15/-15 |
| 2 | `0459a27` | +25/-17 | 0 |

`test_lines` 17512 → 17512, `test_facts` 239 → 239. LEAN: +34/-34, `package_lines` 115290 → 115290, no ledger row raised. No fact added. L, P and `hash_call` stand; no step ships; no wipe.

**Link 1.** `capped-unmeasured`, round 2: the prompt said $0.113; at that moment the count was $0.113 billed + $2.34 unreported + $0.00866 set aside = $2.46. The tip says $2.46. `l4-authored` outer: $0.00360 → $0.00432, the count at both. `def spent` prints nothing.

**Link 2.** One seat, summed by hand from its inner ledger (input/output): `llm_only` 1396/974 sent + 43748/24152 replayed = 45144/25126; `l1_critique` 1000/200 + 1000/200 = 2000/400. The tip's row holds exactly these; base's held the sent part.

**The `lag` proof cannot be made on this leg.** Its seats run one after another, so at six lags, or with either seat slowed, base's requests never moved. I made the second seat miss the banked reply instead, as if it asked first. Base: `6k` → `7k tokens`. Tip: `75k` both ways. The outer requests are still not byte-equal: the real bill (+$0.00018) and link 3's tag move.

**Gate** (`--py --web --against 71ad67f8a`): every check green but `equals-main`, which is red on the movers in the appendix: requests and derived files, no decision. `--digests` equal at base, link 1 and tip (`estimator` `8d183ccd8def20d9`).

**For the lead**
1. **Link 3:** the two defs are `scripts/offline_world.py::ByCallIdentity.__call__` (builds `call` from the asker) and `::ByCallIdentity._shape` (writes it into the reply). Both are the judge's. Production's `call_id` is already fresh per ask. A fix is a holdout change.
2. **Decision 5:** the estimator did not move, and the base's leg homes hold 120 outer rows under it (step homes: 0). No step ships: a step runs only when L moves, and decision 3 keeps L. A data root holding such rows mixes old and new token counts.
3. **Size:** a seat now shows `75k`-`95k` tokens where it showed `6k`-`7k`, because replayed target cells count too, not only the sibling's critique.

Decided in-run: `SpendBook._unknown` became `unknown`, as `BenchBounds` raises it.

## Censuses

- **`SpendBook.spent`:** `BenchBounds`, plus 14 reads in five edge test files the brief did not name. Each now reads the same part of `count()`; no assertion changed.
- **Readers of a row's `step_tokens`, and what a replayed part does to a seat's row there:**
  - `fitness_fold` `tokens` and `cost` channels, `cell_record`, the arm token account: rise to what the run read and incurred (`mean_tokens` 4800 → 16749, one `mean_cost` 0.000675 → 0.00072). A formula reading either on an L4 outer reads the new figure.
  - `sample_measurement.py::emit_replayed_step_tokens`: an outer row's replay meters incurred cost and tokens.
  - `_verifier_outcome`, `dashboard_fold`, `render/sample.py`, `measurement_log`: show the sum. A seat's cache share is diluted, since a replay carries no cache part.
  - `results_health`, `scoring.step_closed_unread`: read finish reasons and unread sends, unmoved.
  - `proxies.nodes_banked`: not used for L4 rows.
  - L4 cells hold their own sends, so nothing is billed twice.
- **Decision 3's stop is clear:** `CycleResult.spend` is folded live from the ledger (`runner/entry.py`), never parsed from a filed document.
- **The tag:** banked, because it is the reply's content (`LLMReuseCache._save` / `_replay`).
- **Moved shared defs:** `SpendBook.unknown`, `SpendBucket.bank` / `absorb`, `inner_step_tokens`.

## Moved legs, link 1 (first `l1_critique` figure, base → link 1)

| leg | figures | part that moved it |
|---|---|---|
| `capped`, `capped-room`, `capped-room-apart`, `arrived`, `unpriced` | $0.0480 → $0.0700 | set-aside |
| `capped-graded` | $0.0545 → $0.0772 | set-aside |
| `every-judge` | $0.0224 → $0.0324 | set-aside |
| `graded-fitness-resumed` | $0.00648 → $0.00918 | set-aside |
| `web-priced` | $0.0120 → $0.0175 | set-aside |
| `capped-unmeasured` | $0.0233 → $0.559 | unreported $0.527, set-aside $0.00866 |
| `arms-unread` | $0.00 → $0.135 | unreported |
| `l4-authored`, `l4-pin`, `l4-forked-in-walk`, `l4-forked-resumed`, `l4-renamed-rows`, `l4-seat-refused`, nested `l4` | $0.00360 → $0.00432 | set-aside |

The parts were read off the live book on `capped-unmeasured`, `arms-unread` and `l4-authored`. On the other legs the set-aside is inferred: the gap between the two figures stays constant over the rounds. In the full, controlled and nested legs, link 1 moved nothing in any request but the spend figure. `treatment:potter` did not move.

Link 2 moved the L4 legs' outer requests, `dashboard.json`, `readout.log`, `served.json` and `rounds/*`. No inner request moved at either link on `l4-authored`.

## Rows closed (for the lander to strike)

- **A prompt's "spend X of cap" leaves out holds the cap counts**: prompt half closed; keep its `CampaignShare` half, re-pointed to chain r16p.
- **A replayed inner call lowers its seat's token count, and the outer's prompt shows it**: closed.
- Already cut in link 1: **A total does not say what it left out**, to its `_bench_counted` half, as it cited `SpendBook.spent`.

## Rows to file

- **R16. The offline world's reply names its asker** (r16k, 12-23): `scripts/offline_world.py::ByCallIdentity` writes the asking seat into a critique's text, so a sibling's replay carries the first asker's tag into an inner `l1_generate` request and the outer's prompts. Root: a reply's text follows its request, as `hash_call` does. A holdout change. **Re-test:** `l4-authored` with seat `e70b7ffe` replaying, and missing, the banked critique: every inner request byte-equal.
- **R16. No leg runs sibling seats in two orders** (r16k, 12-23): `l4-authored` walks its seats in sequence, so `FakeBackend.lag` cannot change which one asks first. Root: a leg knob that makes one seat ask first. **Re-test:** two builds of the leg differ in which seat replays.

## Lander's lines

- R16's header and sequence row recounted: `r16k, <date>: a figure beside a cap is the cap's count`.
- `roadmap.md` D3: "an L4 outer row carries as `step_tokens` what its inner run read, wrote and incurred, replays included; older banked rows keep the bill they were filed with."
- CHANGELOG: "The spend an optimizer is shown now matches what its cap has counted."
- CHANGELOG: "In a self-optimization run, a seat's token count no longer depends on which seat asked first."

## Symptoms

- The brief's $0.904 for `capped-unmeasured` was not reproduced: at the four prompts the count reads $0.559, $0.559, $2.46 and $2.46.
- `wip/r16k` has the arc's tree under another history (its link 2 commit is a `wip:`); take `arc/r16k`.
