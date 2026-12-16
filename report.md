# r02 report: an inner run differs from a run in values

**Base** `838b8db73` (= `origin/release/next`); `origin/main` last commit Sat Dec 12 01:54:04 2026 +0100.
**Arc** `arc/r02` = `a70ed0591` (links 2, 3); `wip/r02` the same. **`arc/r02-2` not pushed** (link 1 NOT RUN).

## Checklist
- Census, four re-tests at base on a copy of the `nested/potter` leg's data root: **run** (Appendix C).
- Link 2 probes before → after: **run**. Link 3 probes: **run**.
- `gate.py --changed` per link: **run**, green. `gate.py --only served-values` per link: **run**, `served-values.generated.ts` unchanged.
- `build_specs.py` / `build_ts_types.py`: link 2 **run**, three description lines, `SERVED_CONTRACT` `b979041b414e63df` → `b4c3853f014b1de0`, landing key `88d7a519e9b05eae` unchanged; link 3 **run**, nothing moved.
- `gate.py --against 838b8db73` at the tip of links 2-3: **run**, `offline-run` + `equals-main` green, all 84 legs `UNMOVED; derived UNMOVED` (the four L4 legs included). Full `gate.py`: **run**, 31 checks green.
- `--digests` both sides: **run**, unmoved (`estimator e0fa60466fbdbb3b`, `capo 0a6ea75d84178122`, `capo-pobb 44d724e3ee2a5d44`, `gepa d3748ff6df94af4d`, `levi 17e3ff89e80866a3`, `potter 10e1bcb7f16170d4`).
- **Link 1: NOT RUN: r16's lines are not on release/next.** `git grep -c "usd_sum(before.at_most_usd" origin/release/next -- promptpotter/domain/money_fold.py` printed nothing (release/next still `838b8db73`, checked twice after the arc push). `<BASE-1>`: none. Row 3 stands; `r02c` carries the section as written.

## Per link
| link | commit | `promptpotter/` | tests | test_lines | test_facts |
|---|---|---|---|---|---|
| 2 storage | `c6cc2d314` | +44 −22 (4 files, incl. regenerated `served_contract.py`) | 0 | 17558 → 17558 | 230 → 230 |
| 3 steps' words | `a70ed0591` | +33 −6 | 0 | 17558 → 17558 | 230 → 230 |

**LEAN:** net positive (+49 under `promptpotter/`). `BASELINE` `package_lines` raised 106849 → 106871 (link 2: one walk of a campaign dir with its owned inner parts, one def of a tenant's parts) → 106898 (link 3: `_round_lead`, `on_enclosing_ray`, `ray_page`'s wording); each the fix's own substance, named in its commit body. `_inner_parts` deleted. No fact added, deleted or rewired; no test touched (census: no test pins any replaced mechanism).

**Decisions, requests, derived:** unmoved on every leg, every optimizer. **Wipes:** none. **Decided in-run:** `on_enclosing_ray` rebuilds the `Said` from the four fields `Narration` composes (key, tone, label, detail) rather than `model_copy(update=…)`, which would raise `model_copy_updates`.

## Appendix A: Rows closed (for the lander's ledger)
- **The storage total omits the inner trees an account owns**: strike whole.
- **An inner run's steps read as the outer's rounds**: strike whole.
- **A new inner tree is unseen until its owner moves; evidence locates its subject twice**: strike from R02 (feed half closed at base, census re-ran it, Appendix C) and refile its evidence half under R24:
  - **A `Validated` hands its body what it located** (x15-feed, 12-03): `evidence/read.py::evidence_version` runs
    `_at` per subject and `subject_evidence` runs it again (`_Located` is not carried from the validator to the
    body). Root: the validator hands its location to the body. **Re-test:** a spy on `_at` counts one call per
    subject per read.
- R02's heading: "3 rows stand"; its table row: "PARTLY · 3 rows (the fork's tree and the nested walk, r02b; the overshoot, r02c) · L". R02 closes at r02 + r02c + h02 + r02b.

## Appendix B: Standing under R02
- **An outer's served overshoot shows its own calls alone** (row 3): link 1 NOT RUN, `r02c` carries § Link 1 as written, on r16's landed `_cost_of`.
- **An L4 fork's inner tree is its process's, not a fact of the fork** (row 4): `r02b` on `h02`; shape as found matches § Successor (`session.py::retarget_inner_spawn`, `spawn.py::_ran_where`, `_reclaim_forks_partial`; not opened).
- **A nested address's walk is spelled twice** (row 5): `r02b`, after the asker goes.

## Appendix C: Leg-copy throwaways (printed, never committed)
Leg: `python scripts/offline_run.py --optimizer potter --straight --l4`, copy of `.gate_cache/legs/nested/potter/0365eb5bb1ffa167c80761f6/potter/data`, inner tree `promptpotter-self.smoke__cbb682~cycle_62e00830a34a`.

Row 2 (before → after link 2):
```
total_bytes 5630041 → 14290642        (part bytes 8660601; +8660601 exactly)
uncounted part bytes 8660601 → 0      (1068 residual both sides: the tenant's skipped archive caches, not a part)
promptpotter-self.smoke__cbb682 on_disk.total 1273222 → 9933823 (+8660601); justlogic.d234__2be2e6 2537557 → 2537557
sum(leaves)==total True on every entry; campaign_storage == the entry's on_disk on every entry
```
Row 3: `money_on(stores.charges.path).overshot` = `{}` (the leg cannot show it).

Row 6 (before → after link 3), 22 family cycles, 132 steps, 65 of another cycle:
```
Round\d by label 63 → 0; by detail 0 → 0; 'inner round' in label 0 → 63; labels shared by two inner cycles 3 → 0
non-round rows (2), before → after:
 provider_hold-52  "rate-limited · OpenRouter minimax/minimax-m3.1-flash"
   → "justlogic/d234-held/seed-0 · origin of outer round 0, arm c349ac51b60f9edf · rate-limited · OpenRouter minimax/minimax-m3.1-flash"
 provider_eased-53 "OpenRouter minimax/minimax-m3.1-flash answers again"
   → "justlogic/d234-held/seed-0 · origin of outer round 0, arm c349ac51b60f9edf · OpenRouter minimax/minimax-m3.1-flash answers again"
sample round row: "Round 0" → "justlogic/d234-held/seed-0 · origin of outer round 0, arm c349ac51b60f9edf · inner round 0"
asked at one inner cycle's own address (family depth 0): ['Round 0', 'Round 1', 'Round 2'] both sides
```
No `round_warning` or `cycle_minted` inner row is served on the leg.

Row 1 feed half (at base): part renamed away → `feed_versions(..., "store:")` = `{store:}`; back →
`store:promptpotter-self.smoke__cbb682::cycle_62e00830a34a` added, `store:` unmoved, `feed_moves_said` names it moved.

Probes: `tree / tenant` `reset.py:59` → `layout.py:152` only; `_inner_parts` 2 → 0; `inner_parts(` 2 → 3; `inner_trees(` in `storage_report.py` 1 → 1; `f"Round {record.round}` in `narration.py` 3 → 0; `f"Round {` 4 → 2; `def on_enclosing_ray` 0 → 1; `on_enclosing_ray` in `promptpotter` 3.

## Appendix D: Symptoms
- `inner/spawn.py:273-277`: an arm's refusal told by its `code` string (R21, `r21b`).
- `evidence/read.py:338,346,483`: a subject located twice per read (row 1's half, under R24).
- `domain/narration.py::on_enclosing_ray`: an inner row names its outer arm by its 16-hex id; the label is unfiled on `SpawnedBy` (r02b).
- `served_dashboard.py:810`: reads the charge book per dashboard for one key.
- `hierarchy_subtree.py::_Build.holding` / `_inners`: two openings of an inner tree (row 5, r02b). `session.py::retarget_inner_spawn` moves `enclosing`, never `inside` (row 4, r02b).

## Appendix E: For the lander
- **Description left to reword** after link 1 and r24d land: `served_dashboard.py:277` `overshot` ("The cycle's calls billed past their hold" → its calls and its inner runs'); only once `r02c` lands.
- **Regenerate, never merge:** `build_specs.py`, `build_ts_types.py` (`openapi.generated.json`, `types.generated.ts`, `served_contract.py`) and `complexity_ledger.py::BASELINE`.
- Lander's checks owed: 1 (row 2 on the desk), 3 (invariants for a judge chain), 4 (holdout diff empty: checked here, `git diff 838b8db73 arc/r02 -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py scripts/gatehouse scripts/gate.py promptpotter/infrastructure/landing_key.json webapp/lib/served-values.generated.ts` is empty), 6 (ledger, above). Check 5 is void (no `arc/r02-2`).

## Appendix F: CHANGELOG (`### Fixed`, under `[Unreleased]`)
- **Storage counts self-optimization runs.** The storage page left out the inner runs a self-optimization campaign
  holds, so a campaign could show far less than deleting it frees. A campaign's size and the account total now
  include them.
- **A self-optimization run's steps say which inner run they belong to.** On the outer run's step list an inner
  run's rounds read "Round 1", as if they were the outer run's. Each now names its task, the outer candidate it
  measures and its own inner round.
