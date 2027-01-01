# nx-fix: seven roots

Base `1cc6af25` (`origin/base/roots88`), tip `ff92981a` on `arc/nx-fix`. `origin/main` is of Mon Dec 28 15:51:58 2026 +0100.
**The gate is red at the tip on one journey, and the line it needs is the judge's, so I left it:** `scripts/offline_run.py:235`, `START_USD = 0.071` → `0.055`. `capped-at-start` was short of money only because the test's share was not cut; now it is (10 rows → 4), and $0.071 reaches round 1. In a scratch copy of the tip with that line alone `gate.py --py` is green; 0.050 passes the journey too, 0.059 and 0.063 do not.
Everything else in the full `gate.py` is green. Base against tip: all 31 legs close the same rounds on the same picks, all 61 filed requests are equal, the estimator digest stands. The five treatment digests move with their behaviour keys, by roots 4 and 6.
Size: package_lines 103513 → 103553 (+40), functions 6421 → 6425, types same; tests_lines 9669 → 9693, functions 484 → 486.

| Root, commit | Probe before | Probe after | `promptpotter/` |
|---|---|---|---|
| 1 `58369ea9` | 400 rows, $0.05, cells at $0.0001 / 0.00018 / 0.0004: $0.0161 / 0.0290 / 0.0644 set aside; 2 / 0 / 0 rounds | $0.0125 / 0.0124 / 0.0124 aside; 2 / 1 / 0 rounds | +96 −97 |
| 2 `1faedb2b` | other seed: 49 of 73 test questions already read; test set of 90: 10 | 0 of 76, 0 of 90; same split: same 80 rows, same cycle id; 150 asked: refused | +45 −26 |
| 3 `0bf3322e` | 100 cells, every 15th answer broken off: 6 filed wrong, the writer's half reply raced | 0 filed, 8 sends asked again, 111 of 111 sends billed | +9 −8 |
| 4 `6e7a9827` | writer cut twice: 40 cells raced on half an instruction | refused, 0 cells; an inner `<prompt>…</prompt>` is read whole | +28 −13 |
| 5 `0cfeacb9` | a host refusing on though left out: 302 sends of one question, 300 tags (my probe stopped it) | 2 sends, 1 tag | +3 −5 |
| 6 `0b33dd69` | 21 / 24 / 30 / 39 rows: writer reads 1 / 4 / 10 / 19 | reads 20 of them, races ask all; 40 rows as before (20 and 20) | +5 −2 |
| 7 `ff92981a` | `--from 1`, 120 rows: 0 sends, 11 ledger lines, round 2 gone | refused, ledger byte for byte the same; a rewind with questions left runs on | +23 −18 |

Root 6's number is 20 to read beside one race of 20: an unsplit table of 20 already gives the writer 20, so a split never shows fewer. A `questions_shown` set below 20 is kept. Root 5 landed after root 6.
Readers checked for root 4: CAPO, LEVI and potter share one (potter's `<change>` and `<settings>` too); GEPA's fence already ran first to last.
Tests added, one a root: `test_bench.py`, +5 lines in its one rule (a test question the start's line read: a wrong final number); `test_call_cost.py`, one fact (a cut answer filed wrong, or unbilled).

**Sentences that changed (old → new)**
- Stop: "the least cap a resume needs to run another cell is not known; a cap of $X leaves it $0.05 again", "a cap past $X … lets a resume run another cell" → "a cap of $X leaves a resume $0.05 again, beside the $Y set aside for the final test"
- Warning: "… is under what one round's arm walks can cost" → "… is under what the start and one round can need"; its detail counts the start and the test's share.
- Preview: "One round is expected to cost about X, more than the limit of Y: …" → "The start and one round are expected to need a limit of about X, more than the Y set: the run may stop before its first round ends."
- Preview: "The price of this test is set aside once the first cells are measured." → "Its price is set aside once the first cells are measured, at most 25% of the limit: where that pays for fewer questions, fewer are asked."
- New refusal (2): "the test set asks for 150 questions, and the run this starts from left 120 unread: set `config.dataset_split.bench` to at most 120, or add questions."
- New refusal (7): "Nothing was rewound: no unread question is left, so no round would follow round 1."
- New send failure (3): "<host> broke off its reply". The schema re-ask's "the provider stopped the reply on its own error" is gone.
- Manual 03, test set: + "and a run started from another run's prompt takes none that run has read"; limits: + "which asks fewer questions where that does not pay for all: the first answers give the price".
- Manual 03, rows: "Under 80 rows give one" → "40 to 79 rows give one"; "A table of 20 rows or fewer is not split" → "A table of fewer than 40 rows is not split, since 20 to read and 20 to compare on are the fewest that tell anything".

**Not proved, and limits**
- Root 1: roots of one comparison are not cut at the first price, since they must keep the rows they share; a root joining between that check and the filing is not guarded. At $0.0004 a round does not fit $0.05. The first run of an unpriced model got no warning beforehand.
- Root 4: an instruction naming one unpaired `<prompt>` is refused: nothing tells it from a cut one. Potter still refuses an instruction that adds these tags, as before; the whole read was shown on the reader, not on a run.
- Root 3: a schema reply a host broke off was asked again past that host; it is now sent again like any failed send, which may reach the same one. Every provider was the offline world's.

## Rows closed
None: no ledger row named these.

## Rows to file
- **A rewind by fork is not asked whether a round can follow.** `fork --rewind` goes through `launching.py::_Fork`, which does not ask `round.py::out_of_questions`. Read in the code, not run.

## Symptoms
- `connectors/dspy_module.py` does not read the stop its library reports, so root 3's rule does not reach a DSPy program's own sends. Read in the code, not run.
