# ln6 report: seven chains merged and proven; ready to land

`arc/ln6` at `58541eb64`, base `47ed3e8a4` (`arc/ln5`); `origin/main` Fri Dec 18 12:00:05 2026 +0100. No stop, no wipe, no paid call.

| # | Commit | Chain | `promptpotter/` | Tests | `package_lines` | Requests or decisions moved |
|---|---|---|---|---|---|---|
| 1 | `cb8ed3e49` | r30l | +10/-2 | +1/-0 | 115842 → 115850 | none (compared together with 2) |
| 2 | `cdf0f367c` | r19f | 0 | 0 | 115850 | none |
| 3 | `1b254ad2c` | fm1, narrowed | +27/-20 | 0 | 115857 | none |
| 4 | `aba17ed25` | w97, w97d | +204/-42 | 0 | 116019 | `potter/every-judge`, 3 requests |
| 5 | `0ade82fe2` | r16k | +34/-34 | +15/-15 | 116019 | 19 legs' requests, no decision |
| 6 | `3a1e453d3` | rf1 | +63/-32 | 0 | 116050 | decisions, on 101 legs |
| 7 | `58541eb64` | ledger, roadmap, CHANGELOG | 0 | 0 | 116050 | none |

(+/- leaves out generated JSON.) `test_lines` 17523 → 17524, `test_facts` 239, no fact added. **LEAN: missed**, net +208 package lines, 111 of them w97's step.

**Gate** (`--py --web --against 47ed3e8a4`) at commits 5, 6 and the tip: 33 checks, red on `equals-main` alone. `--changed` at 1 to 4: green. After the proof I shortened three subjects over 72 characters; each commit's tree is byte-equal to the one proven, so `wip/ln6` shows other shas.

**The estimator differs from base's:** `ddfe7e26a7c9e17f` → `e51e39f5409ce5e6`. It moves at commit 6 (rf1); r16k does not move it.

## Keys after each commit (commit 1 is base's, 5 is 4's, 7 is 6's)

| | capo | capo-pobb | gepa | levi | potter |
|---|---|---|---|---|---|
| behaviour, base | `e612a9e68981d0d4` | `6e52e4810a0e7c6c` | `d9ff3a0798755544` | `8b5d620acecfea1b` | `9c876fb144b076f9` |
| 2 | `6294a78bca683b07` | `291c4933adf33fa5` | `eafbfe934a1b7355` | `a7d90d8b41926373` | `f56203a9c10b5e6c` |
| 3 | = | = | = | = | `f5689d5939d8acdb` |
| 4 | `8cd9ad5f920b3d5d` | `2d4630dd5676180d` | `d0bf98ee773cc29b` | `eec702af5de55037` | `eb5cc2ee3d2366bb` |
| 6 | `f5227580dfbd6196` | `7988a910678f45fb` | `c7a70b9f3dafcbc5` | `530be93b2f340f5a` | `85816a1be8861bd0` |
| treatment, base | `61a489413e98e7b5` | `6ab9dc1a03576d0a` | `2a9c8b15301d0719` | `50b2ca489c53298e` | `f48cb309d6670fcd` |
| 2 | `91e5b4e1399b3795` | `5a96cbafd02be576` | `2e1a1e012dee9d62` | `8821f58634f199ce` | `7cff7389d0cd9e4b` |
| 3 | = | = | = | = | `f9897df447293376` |
| 4 | `f8eef35b3442f90e` | `6abc8ff4732cad85` | `a77ffc01c46ed95b` | `9ca29ef8524fa3fc` | `a7256239fef03f57` |
| 6 | the freeze sheet's | | | | |

Landing key: `7d21e0e7df0bb01e` → `f1cec9804981014c` (4) → `df6608f60ed0cc25` (6). `step-homes` green, every home walked twice.

## rf1's two throwaways, on this tree against commit 5, never committed

- **Old sentences back:** every leg's decisions and requests UNMOVED. One derived value moves: `potter/l4-renamed-rows`, `round_0001.json`, `C1.1.config_key`. Its author is the estimator: that arm was cut with 0 cells, so the archive holds no configuration to name it by (`offline_run.py::seat_names` documents this).
- **New sentences, draws on the old text:** 102 traces; 85 equal once the sentence is normalised. The other 17 are all CAPO's and move only in bootstrap shares (at most 1/32) and prompt length (816 to 827). Normalising also folds the label line rf1 adds to L1's catalogue, and content hashes one to one. No arm, order, crown or cut moves. The first build crashed on my throwaway's own map, shared between legs of one worker; this is the second.
- At commit 6 the legs with unmoved decisions are CAPO's gated and interrupted ones (derived files only) and `potter/graded-fitness-resumed`.

## Merges read

Two defs were edited by two chains, neither contradicting: `steps.py::STEPS` (w97's and rf1's steps both stand, in commit order) and `complexity_ledger.py::BASELINE` (re-measured). Other shared files hold disjoint defs.

## Decided in-run

- **Holdout, w97's owed leg:** `potter/every-judge` lays `--whole-transcripts`, the only leg with long traces. `transcript_rounds: 2` bites. **Gap:** `transcript_chars: unbounded` runs its path but changes no text there, so no leg proves it.
- **Holdout, rf1:** `campaign_derived` passes `_inner_ids(stores)`, as ruled.
- R19 is marked DONE: r19f deleted its last row.
- fm1's probe printed its report's right-hand column again; `node_recall` alone prints nothing.

## Rows closed

R19's one row; R16's replayed-call row; the prompt half of R16's "spend X of cap" row (its share half stays, chain r16p); L4 closure item 10.

## Rows filed in the ledger

R29: "The offline world's reply names its asker", "No leg runs sibling seats in two orders", "The scripted backend's answers hash the prompt's wording". R30: "A process keeps 4096 derived answers of any size". R33: w97b, w97c, ov1, "Two transcript windows no knob reads".

## Freeze sheet, at `58541eb64`

| Treatment capo | capo-pobb | gepa | levi | potter |
|---|---|---|---|---|
| `169b507900abe573` | `322b22aa17246ff7` | `50697ba7c2dacae3` | `1762d802fbaa2482` | `fbd22e384f9f18b8` |

Estimator `e51e39f5409ce5e6` · landing key `df6608f60ed0cc25` · `SERVED_CONTRACT` `e1bd6778f07c651d` (unmoved).

**Rows still open that can move a potter or L4 key**, by root (where the ledger states no key, this is my reading):
- **R15** (unverified there): all 3 rows, a stop being a traced decision. **R16** (unverified there): rows that resize a hold or a count: overshoot, wait names its hold, stall branch, campaign share, `None` as unbounded, NaN search cost, no `composite`, cost below zero.
- **R22:** origin panel recomputed after C0. **R27:** a fork is not a whole reply (T, P).
- **R29** (`WORLD`): reply names its asker, wording hashed, sibling order, crossed draw seeded by the treatment, L1-refused arm, legs nobody wrote.
- **R32:** C1 (display column), C2 (check-in proposes parts), one fit per look, L4 item 5's terms, `rows_fold`, one level reader, connector `on_error`, `target_prompt_chars`, reserved part names, non-finite measurand.
- **R33:** spend knobs, the key's two halves, omittable knob, menu row, structure with no lever, w97b, w97c (all five), two windows. **R34:** both rows.
- **Roadmap:** Window B's items; presets #95, #96, the transcripts of #97, #94's knobs; the `{bench: 100}` cut; prompt-field order; the pin's noise knobs and outer clip; L4 closure items 5, 6, 8, 9.
- Landing key only: R01, R07, R08.
