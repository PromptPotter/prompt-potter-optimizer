# ln8: STOPPED at commit 4b, one ruling needed; the prefix through lv1c is green

`arc/ln8` = `5fd8ff3ed` (r16n, r16p, sg1, rf2, lv1c). `wip/ln8` = `6dfaeed14` adds sg2, ds1 and the ledger, merged but **not proven**.
Base `58541eb64` (under `origin/arc/ln6`, not under `origin/release/next`; the brief names it). `origin/main` Fri Dec 18 12:00:05 2026 +0100.

**The stop.** sg2 "moves no key: if one moves with it, stop and name the author". The estimator moved with it: `8e0f93fb1eac1c34` → `00484e8f5b619349`.
**The author is sg1 and sg2 together**, neither alone:

| tree | estimator |
|---|---|
| base + sg2 | `e51e39f5409ce5e6`, base's: sg2's report is right on its own base |
| base to sg1 | `8e0f93fb1eac1c34`, sg1's reported value |
| base to sg1, + sg2 | `00484e8f5b619349` |
| base to lv1c, + sg2 (commit 4b) | `00484e8f5b619349` |

The nested L4 leg shares a data root with potter's straight run, which files five ruler lines first. Before sg1 the seats (`em_match`) read another
scope than those lines (`part_738b8aa5` against `part_67ffdcc2`). sg1 puts both on `label_match`, one scope, so seats read the five; sg2 cuts them out.
No other key moves. So **sg1 without sg2 lets a `justlogic` seat read foreign lines: do not freeze on `arc/ln8`.**

**To land, if you accept the move:** take `wip/ln8`, fold `e3ae60b41` (the two regenerated files) into `12dad418e`, then run the tip's full gate. Owed: that gate, and `--changed` on ds1.

## Commits

| # | commit | chain | `promptpotter/` (no JSON) | tests | landing key | behaviour or estimator |
|---|---|---|---|---|---|---|
| 1 | `44a54ccb7` | r16n | +85/-90 | +10/-0 | `f0095fdc3984810e` | potter `85816a1be8861bd0` → `b1685e30acee4df9` |
| 1b | `aee1f2a09` | r16p | +194/-210 | +3/-3 | = | none |
| 2 | `d2b8c501b` | sg1 | +14/-20 | +7/-19 | = | estimator, above |
| 3 | `1d69c5199` | rf2 | +2/-5 | 0 | = | none |
| 4 | `5fd8ff3ed` | lv1c | +1/-1 | 0 | = | none |
| 4b | `12dad418e` + `e3ae60b41` | sg2 | wip | | = | estimator, above |
| 5 | `d0cb971be` | ds1 | wip | | = | not run |
| 6 | `6dfaeed14` | ledger, roadmap, CHANGELOG | wip | | = | not run |

Prefix: `package_lines` 116050 → 116020, `test_lines` 17524 → 17512, `test_facts` 239 → 239. LEAN: -30. No fact added, no wipe, no paid call.

**Gates**
- `--changed`, commits 1 to 4: green, once regenerated keys were folded in (1, sg1).
- Full, `--py --web --against 58541eb64`, at `5fd8ff3ed`: 33 checks, red on `equals-main` alone.
- Full at `12dad418e`: 33 checks, red on `equals-main` and `offline-run` (the estimator).
- `wip/ln8`'s tip: ten static checks and `step-homes` green. No offline run there.

**`equals-main`, the same legs at both:** `potter/capped-unmeasured` (requests) and `potter/arms-unread/arm-potter` (derived), both r16n's; and the eight
L4 legs sg1 names. sg2's and lv1c's named legs are among those eight, so their moves are not told apart here. capo, capo-pobb, gepa and levi: UNMOVED.

**Holdout hunks:** `scripts/offline_run.py` +25/-13, lv1c's. Nothing else.

**Steps:** r16n's now leaves `df6608f60ed0cc25` and enters `f0095fdc3984810e`; `step-homes` walks every home twice, green, r16n's own still at `c7c4c49dd6093142`.

**What ln6 changed since `cc3418ad0`:** three regenerated files only (`behaviour_keys.json`, `estimator_corpus.json`, `served-values.generated.ts`).

## Where they meet (throwaway, on r16n to ds1)

Sent requests; hub banks are stand-ins, since Hugging Face is blocked here. The arithmetic rows are the real ones.

| panel | seat | `fitness` | last line sent |
|---|---|---|---|
| `multistep-d22x4` | d22x4/8b | `gsm8k_match` | "End with the final number on its own line as '#### 42'." |
| `trec-fine` | trec-fine-8b | `em_match` | "... wrapped in double asterisks. It is exactly one of these labels, as spelled: ABBR:abb \| ... \| NUM:weight" (50) |
| `trec` | trec-coarse-8b | `em_match` | the same ask, 6 labels |
| `run`, `dev` | justlogic/d234 | `label_match`, the default | "Put the final answer alone in the 'answer' field. It is exactly one of these labels, as spelled: FALSE \| TRUE \| Uncertain" |
| `run`, `dev` | legalbench-fods | `label_match`, the default | the asterisk ask, "No \| Yes" |
| `run`, `dev` | hotpotqa-distractor | `em_match` | "... as the exact span the source states — e.g. **Arthur's Magazine**." |

Reply form: the same text as the line sent, but justlogic's slot. No arithmetic or label seat is sent a span example.

**The ruler**, same tree, `pin` paused at its origin, resumed with one arm editing only `l3_plan`: 5 origin seats and 4 arm seats, all since 0. All 99 inner
ruler reads name their own campaign: no foreign line.

## Decided in-run
- r16p's ledger hunk met r16k's: the row "A campaign's share leaves out holds the cap counts" stays, cut to what "at least" leaves open.
- r16n's second CHANGELOG line joins the line already there on impossible costs.

## Rows closed
By r16n and r16p, as their reports list; lv1c's two in R33.

## Rows to file (written in `6dfaeed14`)
R16: sg2's three. R29: "A replayed send does not advance the offline world's turn". R32: "The composite block's reference is always absent", "A closed set is
guessed from a share of the rows". R33: "Holdout: no invariant judges a lever arm". Rows now: R16 10, R29 12, R32 18, R33 11.

## Freeze sheet: NOT a freeze, the tip is unproven

| capo | capo-pobb | gepa | levi | potter |
|---|---|---|---|---|
| `169b507900abe573` | `322b22aa17246ff7` | `50697ba7c2dacae3` | `1762d802fbaa2482` | `dda4b8b02080fa09` |

Same at `arc/ln8` (`--digests` twice, equal) and `wip/ln8` (once). Estimator `8e0f93fb1eac1c34` on arc, `00484e8f5b619349` on wip. Landing key `f0095fdc3984810e`, `SERVED_CONTRACT` `67ceda69132b50ef` on arc; wip's regenerators left both as they are.

**Rows still open that can move a potter or L4 key** (ln6's list, less what closed; where the ledger states no key, a reading):
- **R15:** all 3. **R16:** agent episode's hold, wait names its hold, stall branch, campaign share, bench set-aside, and sg2's three (seat's lines, saturation verify, replayed grade).
- **R22:** origin panel after C0. **R27:** a fork is not a whole reply. **R34:** both.
- **R29** (`WORLD`): reply names its asker, replayed turn, wording hashed, sibling order, crossed draw, L1-refused arm, legs nobody wrote.
- **R32:** C1, C2, one fit per look, L4 item 5's terms, `rows_fold`, one level reader, connector `on_error`, `target_prompt_chars`, reserved names, non-finite measurand, closed set guessed.
- **R33:** spend knobs, the key's two halves, omittable knob, menu row, structure with no lever, L2's steer (w97c), gold overlap (ov1), two windows.
- **Roadmap:** Window B's items; #94, #95, #96, #97; the `{bench: 100}` cut; prompt-field order; the pin's noise knobs and outer clip; L4 closure items 5, 6, 8, 9.
- Landing key only: R01, R07, R08.
