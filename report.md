# ln14: rc1 and sp2 joined on ln13 + cv1, a cut arm leads nothing in capo-pobb

Base `587f3e2cd` (ln13 `b11d346ed` + cv1). Tip `arc/ln14` = `1d2eb140b`. origin/main: Fri Dec 18 12:00:05 2026 +0100.
cv1's eight links stand whole in the base (its diff matches `arc/cv1` line for line, but one merged row of `dispatch-hub.md`). No paid call.

| Step | Commit | `promptpotter/` | tests | Legs moved |
|---|---|---|---|---|
| cv1 (base) | `587f3e2cd` | +224 -188 | +4 -4 | 58, all potter's own, nested, controlled |
| rc1 | `c8aac4b37` `7ea0365d0` `3eaed43b3` | +85 -85 | +1 -1 | 59: the same and `controlled/lone` |
| sp2, held link included | `865609a56` `006614d35` `2e437a636` `d99dfda45` | +81 -91 | +2 -2 | 0 |
| a: a cut arm never leads | `6a31d0fbc` | +6 -6 | 0 | 0, CAPO's included |
| b: a leg walks the rolling race | `970d2845e` | 0 | 0 | 1: `potter/arrived` |
| c: ledger, CHANGELOG | `2cc015741` | 0 | 0 | - |
| regenerated | `1d2eb140b` | generated files | 0 | - |

**Gate** `--py --web --against b11d346ed` at the tip: 28 of 29 green. `equals-main` red: 59 of 113 legs moved, each named by a
step above. No leg of capo, capo-pobb, gepa or levi moved.

**Keys and digests**

| | `b11d346ed` | cv1 | rc1 | sp2 | a | tip |
|---|---|---|---|---|---|---|
| treatment capo | aabe4ea7 | same | a588f28e | b8637acf | 7320cde5 | 7320cde54990f5b0 |
| treatment capo-pobb | 04b6004c | same | 338906b9 | same | f37cc3bf | f37cc3bfb6b37915 |
| treatment gepa | 663d0940 | same | e023d62d | bc8c0514 | same | bc8c0514a3b75ebb |
| treatment levi | af8b90da | same | same | same | same | af8b90daf6f13e6c |
| treatment potter | 52bca190 | 36cd2439 | d3dc9973 | 66d78625 | same | 66d78625fb9fe4f8 |
| estimator | 543b0d8f | 8d9367e3 | same | same | same | 8d9367e32c14b7dd |

Landing key `54dac3c84a48c3c9`: unmoved. `SERVED_CONTRACT` `caf2be3592984306` -> `366c334b0efa29a4`.
**CAPO's digest moves with link a**, by the code of the member it shares with capo-pobb; no leg of it does.

**The cap, two processes on one book** (sp2's proof, rebuilt: it was never committed). Three legs stopped at a lowered cap (potter, potter
with a hold of room left, gepa) beside a second live job holding, billing, releasing and leaving holds open on the same book, SIGKILLed
mid-run. Each read answered off the fold and off the leased money with no memo: 1,193 room reads, 392 door reads, 555 stop reads, **0 differ**.
After the kill the two views did differ in open holds (1,151 reads), so the comparison was not empty.

**One fit a decision, on rc1's field:** potter asks 32 times and fits 16; capo-pobb 24 and 12.

**Net lines** (added - deleted)

| | code `promptpotter/` | tests | scripts | docs | webapp | research | all |
|---|---|---|---|---|---|---|---|
| `b11d346ed` | +26 | 0 | 0 | +42 | +2 | -1 | +73 |
| `origin/main` | -243 | -9,730 | +850 | -10,015 | +437 | +2,064 | -16,117 |

`package_lines` 110,515 -> 110,537: cv1 brings +36, the rest takes 14 off; I raised the ceiling and gave the reason in the commit body.
`test_lines` 16,779 and `test_facts` 228 stand. No fact added, none deleted.

**Decided in-run**
- **Link a keeps a cut arm in capo-pobb's population, ranked behind every whole one.** Left out, a population of one finds no donor (`Mating.propose`)
  and never mates again, reporting nothing. The crown and the lead ask `is_leader_eligible`. Probe: the cut arm was crowned before, the whole one is after.
- `spend_book.py`: sr1's figures on sp2's fold. `unpriced_as`, which sr1 added, reads the fold too; `spend_counts` keeps the leased read.
- rc1's root is **R38**: R35, R36 and R37 were taken.
- Link b is a holdout hunk, one knob line, asked for by the brief. Nothing on `brief/wave-5` had let the knobs go.
- `587f3e2cd` is not on `release/next` (`b11d346ed` is its tip); the brief names it, so I used it.
- `wip/ln14` holds the same tree with its two `wip:` commits unfolded.

**For the landing:** no run may be live (sp2 moves the lock bytes of `keys.lock`). Its byte lock past the end of an empty file is still
**untested on Windows**. Wipes: none run; banked capo, capo-pobb, gepa and potter origins re-key.

## Rows closed
R37 whole (**One decision fits its field twice**, never filed open here). R38 filed closed. rc1's symptom at `capo/members.py` and its unfiled **No leg runs a
rolling race** are closed by links a and b.

## Rows to file
None of mine. **cv1's two rows are not in the ledger**, and my brief names only rc1's and sp2's: "A repeat is refused by a word match, against the
wrong parent" (R27, beside cv2's files) and "No offline leg shows a solver without a trace" (R29). Full text: `origin/out/cv1-report`.

## Symptoms
- `docs/specs/code-debt-cleanup.md`, R30's row: quotes `test_lines` 16,691 and `test_facts` 227; ln13 raised them to 16,779 and 228.
- `scripts/gate.py --only offline-run,served-values,...`: `offline-run` read `ok` with 8 of 9 entries unbuilt and `behaviour_keys.json` stale; asked for
  alone it built them and went red. Suspected root: the check's verdict covers only the entries its siblings asked for.
