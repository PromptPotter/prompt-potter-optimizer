# ln3 report: r16h, l4w1b and r24g are on ln2's tip

**Base** `dfdf6192f` (`origin/arc/ln2`). **Tip** `arc/ln3` = `71ad67f8a`, three commits. `origin/main` last committed Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** the full gate is green but for `equals-main`, the red allowed.
**One leg no report names:** `potter/l4-replayed`, two hash fields alone, by l4w1b under p2's canon (below).

| commit | chain | `promptpotter/` | `package_lines` | `test_lines` |
|---|---|---|---|---|
| `fab401527` | r16h + `r16h-holdout-recut.patch` | +298/-158 | 115051 → 115191 | 17530 |
| `59709c25b` | l4w1b | +130/-10 | → 115311 | → 17528 |
| `71ad67f8a` | r24g, and the ledger | +235/-256 | → 115290 | → 17512 |

`test_facts` 239 unmoved. No fact added, no wipe, no paid call.

## Keys, base → tip
| key | base | tip | author |
|---|---|---|---|
| landing | `d94d0be59fce6cf8` | `c7c4c49dd6093142` | r16h → `b48ba9bd131e983f`, l4w1b → `b3490418ee92333f`, r24g → tip; one step each |
| served contract | `81e073b56ceaddcf` | `8a6cfb0dafb0743e` | r24g (r16h moves one generated type line) |
| five built-ins, five treatments, estimator | | unmoved | |

**Step home:** one, r16h's, re-keyed `b4a64a69a794c846` → `d94d0be59fce6cf8` in name and stamp, not rebuilt: it holds reply caches alone, whose kinds in `landing_key.json` are equal at both keys. l4w1b and r24g shipped none; their steps bite on older homes. `step-homes` walks every home to the tip, twice, green.

## Conflicts
| file | resolution |
|---|---|
| `maintenance/steps.py` (each commit) | every step kept, chained in commit order |
| `domain/spend.py` (r16h) | r16h's `replay_bound` beside r16f's `MeterAmount`; `NOTHING_METERED` stays r16f's |
| `landing_key.json`, `served_contract.py`, `types.generated.ts` | regenerated |
| `complexity_ledger.py` | measured |

No two intents contradict. No call site keeps `campaign_id` beside `cycle_id` as a read's or command's address (`mypy`, `tsc`, grep).

## Moved entries by leg (each commit against the one before it, all entries counted)
| author | legs of 107 | what |
|---|---|---|
| r16h, its patch | `potter/capped-unmeasured`, `potter/web-priced` | decisions and derived, as ruled |
| r16h | `arms-unread/arm-potter`, `capo/gated`, `crossed`, `crossed-resumed`, `capo/dropped-replayed` | derived alone, its report's five |
| l4w1b | `nested/potter/l4` 4 of 5, `l4-authored` 4/5, `l4-forked-in-walk` 8/10, `l4-forked-resumed` 8/10, `l4-pin` 4/5, `l4-renamed-rows` 4/5, `l4-seat-refused` 2/2 | requests, its report's counts; all 34 equal with campaign ids masked |
| l4w1b | those seven and `l4-replayed` | derived: `dataset_hash` 275, `instrument_id` 264, nothing else |
| r24g | none | `equals-main` against `59709c25b` is green |

l4w1b's report says no derived value moved: its base masked both hashes, and p2 (in ln2) reads them by name.

## Gate, `--py --web --against origin/arc/ln2`
```
equals-main             parity   FAIL  @622.0s    13.2s
journeys                py         ok  @622.0s   170.9s
gate[parity+py+web]: 33 checks, 1 failed, 2 unchanged since green, 793.8s
```
Commits 1 and 2 are red on `doc-claims` alone: a cite in an r16h row the last commit strikes.

## Ledger and CHANGELOG
- **R16:** six struck, three filed; 19 → 16. **R19:** DONE → PARTLY, 1 row (`optimizer_contract.py` keyed whole). **R24:** two rows and the `lib/ids.ts` bullet struck, two filed; the third, "A `Validated` hands its body what it located", already stood, so it was edited.
- CHANGELOG: seven lines (five r16h, one l4w1b, one r24g).

## Left for you
- l4w1b's three "Rows to file" are not filed: the brief names none. One is R19's: `ruler.jsonl` is keyed with the pin.
- Nothing ran on Windows.
