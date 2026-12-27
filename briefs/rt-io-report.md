# rt-io (R37): a scored answer costs fewer openings; stopped above the one-fifth mark

`arc/rt-io`, two commits off `9cc85cda4b`. **R37 is reduced, not closed:** openings per scored cell fell 24 % (38.1 to 28.9), not to a fifth. I stopped on the brief's other condition: the next site would add code.

| | base | link 1 `1d5633bb1` | link 2 `71b033b9a` |
|---|---|---|---|
| lines, `promptpotter/` | | +102/-105 | +12/-14 |
| lines, tests | | 0 | 0 |
| openings per cell | 38.1 | 31.2 | 28.9 |
| locks per cell (`flock` + `fcntl`) | 31.1 | 25.1 | 21.2 |

- `test_lines` 16982 → 16982, `test_facts` 236 → 236, `package_lines` 111503 → 111498.
- **Seconds** (potter straight leg, 248 cells, median of five, base and tip alternated on one Linux box): 6.65 → 6.22 s, 26.8 → 25.1 ms a cell. The two ranges overlap (6.51-7.04, 6.18-6.73).
- **Windows: not measured.** Your desk pays about 0.5 ms an append, so I expect a larger saving there.
- **Link 1:** a take's flight, claim, fold basis and score land in one append; so do a stop's claims. A bought claim takes no campaign lock, since a key is a set member; a replay's check-then-meter keeps it. Gone: `_ScoringPhase.read`, `WalkState.claim_price`, `claim_campaign_price`. Come: `FlightGauge.moved`, `WalkState.claimed`, `bought_claim`, `claim_replay`.
- **Link 2:** a filed config is not looked up or locked again, the route price list is read once per file change, a round's line series lands with its close.
- **A user notices** nothing. No facts added, no wipes.

**Checks on the tip**
- `gate.py --against 9cc85cda4b`: 32 checks, 1 failed. Red is `offline-run`: "wrote promptpotter/assets/estimator_corpus.json", "wrote promptpotter/assets/behaviour_keys.json". The base writes the same keys; neither file is committed.
- `equals-main`: every leg UNMOVED. Legs that file no trace (`capo/gated`, `capo/interrupted*`, `potter/joined-needs-rows`, `potter/joined-verdict`) are compared on derived files alone.
- Digest moves: none.
- Kill proof (scratch, not committed): killed inside the joined append of takes 7 and 60, after 0 to 3 of its 3 lines, half lines included, then resumed. Always 100 cells bought, none twice, 102 bills, 102 priced keys, run ended.

**Decided in-run:** no buffer that holds a take's lines for the next start; no stamp-once context (below).

**Owed:** the Windows timing, and your word on the stamps row.

## Rows closed

None. R37 stays open at the figures above.

## Rows to file

**R37, what is left: a line stamps two subjects, each its own opening.** About 3,400 of the 7,169 openings left in potter's straight leg are `.stamp` files (the campaign's and its workspace's `campaigns/`), written by every append of the ledger and of each projection. Stamping once per act around `CycleEventLog.append` would save about 776 openings (11 %) for 12 to 14 more lines. Dropping stamp compaction (`.stamp-epoch`) would pay for them, but leaves an unnamed file in account folders a landing keeps. Needs a decision: whether the workspace is a subject of its own, or is heard through its campaigns.

## Symptoms

- `promptpotter/application/scoring/walk.py`, `WalkState.take`: a kill after an answer is billed and before its `priced_key` line lands makes the resume meter one replay (`ReplayMetered`) of a cell the run already paid for. No second bill, no second buy. The base does the same. Suspected root: the bill and the claim are two lines written at two times.
- `promptpotter/infrastructure/llm/spend_book.py`: about 3,500 stats of the money book a leg, mostly `allotment`, `reserve` and `count` each reading it again within one step.

## The census

Potter's straight leg, 248 scored cells, 5 rounds, counted by wrapping the calls. Same ledger record counts in all three.

| call | base | per cell | per round | link 1 | tip | per cell | per round |
|---|---|---|---|---|---|---|---|
| open | 9457 | 38.1 | 1891 | 7747 | 7169 | 28.9 | 1434 |
| stat | 12126 | 48.9 | 2425 | 12114 | 12189 | 49.1 | 2438 |
| fstat | 10384 | 41.9 | 2077 | 8187 | 7905 | 31.9 | 1581 |
| write | 7048 | 28.4 | 1410 | 5593 | 5557 | 22.4 | 1111 |
| flock | 6225 | 25.1 | 1245 | 4741 | 4245 | 17.1 | 849 |
| fcntl | 1488 | 6.0 | 298 | 1488 | 1016 | 4.1 | 203 |
| fsync | 519 | 2.1 | 104 | 519 | 519 | 2.1 | 104 |

Per round is the leg's total over 5, its start included.

Base openings by site:

| site | file | stamps | same fact as |
|---|---|---|---|
| cycle ledger append | 1436 | 2872 | one take's flight, claim and score: joined, link 1 |
| `readout.log` | 346 | 680 | follows the ledger's appends |
| money book | 519 | 517 | the bill; fsynced on its own, kept apart |
| route price list | 309 | | one unchanged file read per answer: link 2 |
| `.campaign.json.lock` | 257 | | the bought claim: gone, link 1 |
| archive `index.jsonl` | 248 | | a config already filed: link 2 |
| archive cell file | 248 | 248 | the answer itself |
| campaign start | about 900 | | rt-start's |

Base stats by site: money book about 3,535, `commands.jsonl` 2,362, `cycle_events.jsonl` 1,781.
