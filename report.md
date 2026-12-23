# sp2: links 1-3 land; link 4 stopped, it moves three treatment digests

Base `399ab565a` (origin/main dated 2026-12-18 12:00 +0100). Tip `5be05aa` on `arc/sp2`.
**No run may be live at the landing:** old and new code lock different bytes of `keys.lock`.

| Link | Commit | package +/- | tests +/- |
|---|---|---|---|
| 1 a key's lock byte is its own hash | `3cac5fc` | +21 -57 | +2 -2 |
| 2 a book's room moves as a line lands | `411fca6` | +39 -18 | 0 |
| 3 a read's bank files no checkpoint | `49425ac` | +6 -12 | 0 |
| ledger R37 | `5be05aa` | 0 | 0 |

LEAN: package +66 -87. `test_lines` 16691 -> 16691, `test_facts` 227 -> 227. Facts added: none.
Holdout untouched; two `KeyedLocks.at` calls re-pointed in `test_measurement_archive.py`.

**Gate** `--py --web --against 399ab565a`: 32 green. equals-main: 112 lines, all UNMOVED. Digests, behaviour keys and
estimator equal base. Wipes: none.

**Measured** (four seats, 0.4 s, 50 s, two runs each, base -> tip):
- cells/s 9.68, 9.65 -> 9.72, 9.85; loop busy .830, .851 -> .834, .833. About 2% on Linux, near noise.
- `keys.lock` appends 1.1 a cell -> 0 (opens 0 on both); job-liveness probes 41-43 a cell -> 0.8.
- Windows is yours to measure, with a byte lock past the end of an empty file: untested here.

**Cap proof (link 2).** The lease drops only other jobs' holds and closed jobs' claims; a book counts neither. Were its own
job read dead, the new read still counts its holds: room is never larger. The door reads afresh. Two legs stopped at a
lowered cap beside a second process on the same book, killed mid-run: 725 room reads and 291 door reads answered both
ways, 0 differ.

**Decided in-run**
- Link 2 asks no liveness at all, where the brief asked it at a refusal: it could free no room.
- Link 3: the 500-line filings cost 0.2% of the loop, so they stay (they alone bound the money book's cold read). What
  went is a filing after each priced read, 89 in 45 s. A killed run's cold read equals a full refold.
- Link 4 is `982f573` on `wip/sp2`, not on the arc. `PoBBCheck.check` fits each field twice, 11% of the loop's CPU. The
  fix gives identical bytes on 250 random fields and leaves equals-main UNMOVED, but the behaviour keys hash that code:
  - capo `d81a038f` -> `04d815f2`, gepa `85efc2bd` -> `1664d545`, potter `e6e1fea6` -> `a7c0523d`.
  - It can ride `rc1`, which moves potter's; capo's and gepa's need your word.
- R37, since `ln12`'s brief gives R36 to op1.

## Rows closed
None.

## Rows to file
None beyond R37's one open row (link 4), filed on the arc.

## Symptoms
- `store/read_model.py::LedgerIndex.__init__`: a money book files all 22 declared folds, though few read it. Suspected
  root: the roster is the ledger's, not the file kind's.
