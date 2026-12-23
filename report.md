# ln7 report: the reads line and the store line are merged onto release/next's tip

**Base** `71ad67f8a`. **Tip** `arc/ln7` = `f3116ccae`, six commits. `origin/main`: Fri Dec 18 12:00:05 2026 +0100.
**Verdict:** the full gate (`--py --web --against 71ad67f8a`) is green at the tip, 33 checks, no red; 107 legs unmoved
(five of capo's gated and interrupted legs are compared on what they derive alone). It ran on this tree before three
subject lines were shortened.

| commit | chain | `promptpotter/` | `package_lines` | `test_lines` / `test_facts` |
|---|---|---|---|---|
| `168a6dea1` | h1c | +4/-11 | 115290 -> 115283 | 17512 -> 17510 / 239 |
| `4d664cee5` | h1f3 + h1f4 | +98/-73 | -> 115308 | -> 17536 / 240 |
| `a216f9add` | h1d2 | +140/-82 | -> 115366 | unmoved |
| `129e48036` | r24k | +315/-265 | -> 115416 | unmoved |
| `07819a9c8` | r24i | +352/-263 | -> 115505 | unmoved |
| `f3116ccae` | r24l, and the ledger | +260/-143 | -> 115622 | unmoved |

Each chain's growth is the one its report gives, to the line. `piece_edges` 367 -> 366 (r24k). No fact beyond h1f3's
own, no wipe, no paid call. LEAN: missed, +332.

## Keys, base = tip but for the contract
| key | base | tip |
|---|---|---|
| landing | `c7c4c49dd6093142` | same: **no commit moves it**, no chain ships a step, `steps.py` is untouched |
| behaviour: capo, capo-pobb, gepa, levi, potter | `d1d7f3123b0170b6`, `36385e88039149ea`, `a726c90f16e7c772`, `9ca4237da1e309ef`, `8787437d78b4d73b` | same |
| digests: estimator, then the five in that order | `8d183ccd8def20d9`, `715296c36fa4abf2`, `a86e102a0187d61c`, `e56aaffc36050d91`, `21783fb7441e9086`, `0bd1333c2cf7e2d7` | same |
| served contract | `8a6cfb0dafb0743e` | `eb8628cd0a8e65ad` (r24i -> `146a7e2f485d7ef8`, r24l -> tip) |

## Conflicts
| file | commit | resolution |
|---|---|---|
| `scripts/complexity_ledger.py` | 2 to 6 | `BASELINE` measured, `--rebaseline` |
| `host_surface.py::_task_result` | r24k | both: `Listening().until(moved, *folded.logs)` |
| `code-debt-cleanup.md` | r24k | the `Validated` row struck; the base's two r24g rows kept until r24l |
| `account.py`, its imports | r24i | both: h1f4's `nullcontext`, r24i's `Mapping` |
| `CHANGELOG.md` | r24i | both sides' lines |
| `served_contract.py`, `types.generated.ts` | r24i, r24l | regenerated |

No two intents contradict. Merged in order, the seventeen files of the dry merge came down to these. Each commit's
patch was diffed against its chain's: equal line for line outside generated files, `BASELINE`, CHANGELOG, the
resolutions above and one hunk of mine, in r24k: the `machine_version` cite in `interlock.py`'s docstring, which its
report names as stale. Every once-answering row passes r24k's and r24l's import check, r24i's two and the base's among them.

**Judge files:** the chains' hunks alone. `offline_run.py`: h1f3's `make_workspace` call and h1d2's rename;
`offline_world.py`: h1d2's rename. Nothing in the gate or the journeys.

## Gate, last lines
```
potter/warm: against 71ad67f8a: UNMOVED; derived UNMOVED
potter/web-priced: against 71ad67f8a: UNMOVED; derived UNMOVED
gate[parity+py+web]: 33 checks green in 546.9s (764.3s of checks, at 15498 MB free on 4 cores), 3 unchanged since green
```
Commit 3, the same command: 33 checks green, no leg moved. Commits 1, 2, 4 and 5, `--changed`: green (22, 24, 29, 29).

## Ledger and CHANGELOG
- Struck: **The registry's capacity is a callable of a count nothing varies by**, **`sweep_deaths` never restarts after
  a fault**, **A `Validated` hands its body what it located**, **A read row names no log it folds**, **Three terminal
  reads have no row**, **The browser says what each read stands on**, **A launch's filed `hop` is joined by the
  browser**, **The account feed never re-asks an exhibit's reads when the host's store moves**.
- Filed: **`Stores.stamps` has no caller** (r24k's). r24k's second row is not filed: r24l deleted `VALIDATED_READS`.
- The evidence-subject row is r24m's; the stat-walk row has r24k's Root and stays for h1d's links 3 and 4.
- Recounted: R06 `Stores` 514/76, R24, R30 `test_lines` 17,536 and `test_facts` 240. Five open R24 rows still say
  "Chain r24i", which has landed: re-tag them.
- CHANGELOG: h1f3, h1d2, r24k and r24l one line each, r24i its four.

## Owed
- r24l's three looks by eye: Account's spend moves, a Start's page moves onto its campaign, an inner run's page moves.
- Nothing ran on Windows.
- `wip/ln7` holds the same tree on a longer history: r24i was first pushed there without its regenerated files.
