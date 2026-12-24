# ln18: six chains joined on checkpoint 8

`arc/ln18` = `f58f37ca1`, on `81e7d346c`. `origin/main` is `60157bd`, Fri Dec 18 12:00:05 2026 +0100.
**Full gate `--py --web --against 81e7d346c`: 31 of 32 green in 502 s. `equals-main` is red, by design: every moved leg has a named chain (below).**

**Decide before deploying: data written by v0.9.2 (`origin/main`) is refused even by `land-data --reset`.** See "Homes".

## Commits (`promptpotter/` .py lines)
| chain | commits | + / - |
|---|---|---|
| rs1 | `2cc52e968` `ccfff5f95` `9d7bb532e` | 259 / 277 |
| er1 | `929599592` `62b044732` (its third commit was generated files only) | 143 / 93 |
| cm1 | `70c9d55f4` `02bff48f9` `cbb9c42c2` | 71 / 62 |
| wm1 | `e73546c6c` `253fe8cae` `f10f3a9f2` | 67 / 148 |
| ac1 | `fe291933b` `454682151` `e6fa1dffb` `71f5b242a` | 82 / 86 |
| mc1 | `a76ef74a0` `20eb2d816` | 250 / 250 |

Own links:
1. `753c8ab31` (8 / 6): `data_characteristics` stays, because potter renders the whole framing (`layer_state.py::_r_task_context`, `rewrite.py::task_description`). Only the budget used the roster `FRAMING_FIELDS`, so it goes and `check_budget` names its five fields. Both exemptions go.
2. `fba2629f4` (5 / 3): an over-budget framing raises `OperatorInputError`, code `framing_over_budget`. Probed on one field and on the total.
3. `b87a77da2`: the `error_rate`/`recall_at` row is closed: a map naming either lays over the default (probed). `roadmap.md` now writes `evidence --subject <campaign>`.
4. `8de23b44f`: ledger and CHANGELOG. `f58f37ca1`: all generated files, made once.

The commits between do not run one by one: behaviour keys and corpus agree only at the tip. Joins conflicted in the CHANGELOG, the key files and one ledger row (R24, wm1 and ac1; both kept). No test fact was added by the lander. Holdout: one hunk, wm1's re-point of a renamed address in `scripts/offline_run.py`.

## LEAN and net lines
`package_lines` 110,908 → 110,868, `test_lines` 16,912 → 16,908, `test_facts` 231 → 231, `ladder_edges` 7 of 8, `piece_edges` 364 of 366.

| net against | package | tests | scripts | docs | webapp | root, other | generated | all |
|---|---|---|---|---|---|---|---|---|
| `81e7d346c` | -40 | -4 | 0 | -83 | -19 | +14 | -53 | -185 |
| `origin/main` | +102 | -9,601 | +1,030 | +51 | +90 | +2,624 | -9,855 | -15,559 |

## Digests
| | `81e7d346c` | tip | moved by |
|---|---|---|---|
| potter | `f1cc8406013a5e22` | `67bad9599bdd13c1` | cm1, er1, rs1, own 1 and 2 |
| capo | `c385c2984ef0a814` | `d8730584438dc31c` | cm1; er1 (code only) |
| capo-pobb | `9bb587daeda29fd5` | `7bc3cf75596d1fa6` | cm1, er1 |
| gepa | `aadb3138c400925e` | `aa05b5ee74a4e281` | cm1; er1 (code only) |
| levi | `432e5b21606605fd` | `0eb0879d8d40f6e3` | cm1 |
| estimator | `c5863d6fef03a7c8` | `62b2e7a861cce7bc` | mc1 |
| landing key | `ccd586e8d4037d13` | `884bc0d7a2e351ac` | rs1, er1, wm1, mc1 |
| `SERVED_CONTRACT` | `bcc9e639b5a2d187` | `d179674de33bee83` | the join |

## equals-main, 115 legs
cm1, er1, mc1 and wm1 were each run alone against the base and compared leg by leg with the tip. rs1 and ac1 were not run alone; their reports say no leg moves, and nothing at the tip is left over for them.
- Legs moved: cm1 106, er1 65, mc1 18, wm1 115 (derived files only). Tip: 115, of which 108 in decisions or requests.
- Those 108 by chain: cm1+er1 49, cm1 39, cm1+er1+mc1 8, mc1 4, er1+mc1 4, cm1+mc1 2, er1 2. The other 7 move derived files only.
- Every moved field is moved by at least one chain alone, bar `potter/forked-origins`: its `R0@1036` is `R0@941`, which is cm1's -2 plus er1's -93.
- `capo-pobb/skipped` and `skipped-resumed`: er1 alone sends 186 backend cells for 201; joined with cm1 they send 201 again.

## Homes: a reset is needed
- **Home written by `81e7d346c`:** refused, then lands with `land-data --reset`. Refusals: the command log's old subject spelling (wm1) and the cycle ledger's framing (rs1). 27 run files dropped, all 8 account files byte for byte unchanged. User, terms, API key, token, grant and coupon (face 5.0 = book 5.0) read back.
- **Home written by `origin/main`:** refused **with `--reset` too**. `jobs/box.jsonl` survives a reset, and its launch lines hold `campaign_launch.arm`, since renamed `label`. `81e7d346c` refuses it the same way, so this join did not cause it. With the box log moved out of `jobs/`, as the refusal says, the reset lands and the same 8 files survive unchanged. Quotas fold that log (ac1), so launches in the set-aside log should stop counting (read off the code, not probed). `update.sh <tag> --reset` and the CHANGELOG do not mention the step.
- **The live box was not read** (out of bounds here): these are homes those two trees wrote offline. Its own log may hold other old shapes.

## Rows closed (24)
`needs_rows` answer without a command · bench set-aside leaves out replays · coupon face before its book line · dashboard stamp hashes computed words · door's task text re-frames the dataset · larger bench turns demo rows held-out · model call as two records · non-finite measurand · config diff only on metric pairs · resume's two-valued reading · fitness terms carry no served word · round part over several folds refused · wait re-makes a deleted directory · append into a deleted account · composite block's reference · evidence subject's second spelling · saturation verify opens its cycle twice · quota off the box log · race reads a graded score on no scale · MCP `me` release · `GuardMember` · `Stores.stamps` · `UserStore` by hand · `error_rate` and `recall_at`

## Rows filed (5, in the ledger), and one to file
`grant.json` second holder (R07) · reserve off a stopped origin pass (R16) · validator-only grammar moves no landing key (R18) · held-out start's seed (R35) · no leg reads a round part over several folds.
**To file:** the box log is a SURVIVOR whose line schema changes with the code, so one renamed field blocks every reset (`CampaignLaunch.arm` → `label`).

## Symptoms
`scripts/complexity_ledger.py::_unread_fields` counts prose as a read · `scripts/offline_run.py:2935` gives a stale reason · `walk.py:467` replay token line names no role or arm · the leg store keeps 3 entries per kind, so a base goes missing after three more builds.
