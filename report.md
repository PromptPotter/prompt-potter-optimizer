# r24f report: served words read as served

Base `a5a57159b52952abecf0e32a2aef003cfb70ee67` (origin/release/next at claim); `git log -1 --format=%cd origin/main`:
Sat Dec 12 01:54:04 2026 +0100. Arc `arc/r24f` = `f873a33c4` (6 commits, links 6, 1, 2, 3, 4, 5). `wip/r24f` holds the
same trees; its link 5 commit (`d171df995`) and link 6 subject (73 chars) were reworded before the arc push, trees identical.

## Census
- **(a)** 52 formatter lines at base. Estimates (link 1): FitnessRankSummary:53, RoundFileView:68, MeasurementRun:123,216,
  SearchpointDocument:224, SubjectHeadline:24, VerifyReading:32,46, paired-reading.ts:26. Plotted (link 5, `fmtPlotted`):
  AccountActivityTab:85, CandidatesPane:317, Forest:95,102,144,353,357, EvidenceCharts:58, candidate-views.ts:24.
  Scalars (links 2-4): the other 33. Survivor: `RoundFileView.tsx:65` `fmtSigned(value, 3)` over `headline.fitness_terms`
  (a formula's unitless terms; no unit row words it).
- **(b)** Recorded: MeasuredLift, AbilityReading, ReadBench/UnreadBench, BackendWarningRecord, TokenAccount → computed words.
  Not recorded: EvidenceVariance, CellRow, Cell, DatasetItem (built words); the rest computed. Terminal: answers.py mean
  fitness and narration.py prefix share read the word; `ansi.py:289,302-303` (r24f-2), `ansi.py:67` and
  `answers.py:281-294`'s price cell (r24i) still format by hand.
- **(c)** Base p_served 9 / p_unread 1 matched link 6's table; the counter takes no test file as a reading site.
- **(d)** No: the head-to-head read serves no `ClimbRate`; `_BenchScore.lift_per_usd_text` is served (link 2).
- **(e)** Every word rides its model to all five entry points; terminal lines as (b).
- **(f)** Chromium present (`chromium-1243`); shots are the lander's (Shots owed).

## Checklist
- Link 1 moved words: run (CHANGELOG appendix). Link 3 body sizes: NOT RUN (no served cells body captured at base).
- Raw homes byte-equal per leg: run, 89/89 legs `UNMOVED`. `--against a5a57159b`: run; every moved entry is a derived
  `served.json` addition `audits[].nodes.<node>.prefix.share_text` (l1_critique 40, capo_crossover 27, gepa_reflect 12,
  levi_seed 10, capo_init 1 served files); 0 entries only in base. equals-main reads red on that move alone, as designed.
- `--digests` both sides: run, line-equal (estimator e0fa60466fbdbb3b, potter 283d96c52150a752 …). No optimizer's
  decisions, requests or digests moved.
- L `2cabee657cab06b5` unmoved at every link. SERVED_CONTRACT: 6, 1 `2121a36535af42cb`; 2 → `06f0e0700c1637ac`;
  3 → `e63e15d2c48e5320`; 4 → `7f762e008f2ec4a4`; 5 unmoved. p_served: 6: 9 → 5; 1-5: 5.
- Full gate at tip: 31 checks green. Shots owed (all four of link 5's, 390×844 first).

## Per link (+/- under promptpotter/; test code)
| Link | Commit | promptpotter | tests | test_lines | test_facts |
|---|---|---|---|---|---|
| 6 | eb9bbe5eb | +5 -1 | 0 | 17521 | 233 |
| 1 | 81439b5fe | +3 -3 | 0 | 17521 | 233 |
| 2 | 63a5ea1db | +62 -9 | 0 | 17521 | 233 |
| 3 | 403b62a43 | +103 -13 | 0 | 17521 | 233 |
| 4 | 0a3d88031 | +82 -17 | 0 | 17521 | 233 |
| 5 | f873a33c4 | +2 -2 | -360 | 17499 | 232 |

LEAN: promptpotter +255 -43, the words' own substance (each a computed/built field); webapp hand code +126 -212.
No fact added. Wipes: none. Decided in-run: `measured_datasets` ×3 stays a survivor (serving its why needs a stored
field on the recorded BenchReading, moving L); `MeteredSpend.replay_share` deleted (unread once its word served).

## Appendices
### Words added
Computed: MeasuredLift.rate_a_text/rate_b_text (paired-reading.ts, SearchpointDocument, OverlapTriggers);
AbilityReading.pinned_share_text (EvidenceDetail); CandidateFacts.lens_value_text (FitnessRankSummary);
OriginEntry.origin_fitness_text (DatasetPickList; ansi.py:67 by hand, r24i); RunStanding.search_usd_text (WinnerStanding);
_BenchScore.lift_per_usd_text (HeadToHeadVerdict); CellSpan seconds/cost_usd/rate_priced_usd_text, Cell.seconds_text,
CellsResponse.mean_fitness_text (OpenedCell, MeasurementsPane); BackendWarningRecord.wait_s_text (BackendRetries);
TokenAccount.input_text/output_text (SearchpointDocument); PrefixReading.share_text (NodePane; narration.py reads it);
ModelCapability context_length/max_output_tokens/input_usd_per_mtok/output_usd_per_mtok_text (NodeConfigEditor);
KindSpend/MeteredSpend metered/billed/rate_priced/incurred_usd_text (SpendBuckets, HeadToHeadVerdict; ansi.py:289,302-303
by hand, r24f-2); LifetimeSpend.billed_tokens_text (AccountSpend); SampleLookahead.cell_reserve_usd_text (SamplesInFlight);
HeadToHeadPrice.usd_text (HeadToHeadArms; answers.py:281-294 by hand, r24i); SubjectReading.spend_to_round_text (LeaderRoster).
Built: EvidenceVariance cell_effect/subject_effect/residual_sd_text (EvidenceDetail); CellRow/Cell.fitness_text,
DatasetItem.mean_fitness_text (columns.tsx, HardSamplesPreview; answers.py reads it).

### Ledger lines for the lander
Strike "`lib/format.ts`'s unit formatters". Survivors for the header probe: `NodeConfigParam.permitted_stated` (r10c),
`SpendRollup.total_incurred_usd` (r24f-2), `BenchPass`/`NoiseFloorPass`/`VerifyPass.measured_datasets`.
Lander's hunk, verbatim: `scripts/gatehouse/graph.py:64` `_ESTIMATE_WORDS` and its two uses (path now deleted; gate green).

### CHANGELOG lines
- `### Fixed` A candidate's fitness, composite and verify difference read in their own unit on every pane and in the
  terminal. (Moved: own fitness `0.62` → `62%` on a rate; verify difference `+0.05` → `+5.0 pts`.)
- `### Changed` Every rate, price, token count, duration and fitness a person reads is worded once by the server.

### BASELINE rows moved
6: package_lines 107659→107662, p_served 9→5, p_unread_fields 1→0. 2: package_lines →107715. 3: →107805,
piece_edges 398→399 (spend.py→paired_reading.py). 4: →107870. 5: test_lines 17521→17499, test_facts 233→232.

### Fields of link 6
already_measured, pass_role: unchanged (marked). ranked_by: `_READ_UNSEEN` naming `UnreadPair.decided_text`.
launches_unreplayed: shown (export.py arm line, MeasurementRun tally). opened_from_origin: ingest.py reads it by name.
measured_datasets ×3, permitted_stated, total_incurred_usd: survivors.

### Symptoms
1-7: met and closed by their links. 8 (`served_dashboard.py:613-615`): no link moves it; `SpendRollup` holds no computed
word, and the passes' `Estimate` words predate this chain. Suspected root: the stamp should hash `filed_dump`.

### Rows closed
**`lib/format.ts`'s unit formatters**.

### Rows to file
- R24 · `views/render/ansi.py:289,302-303` words `incurred_usd`/`rate_priced_usd` by hand where `*_usd_text` is served (r24f-2).
- R24 · `ansi.py:67` and `render/answers.py:281-294` word origin fitness and a price cell by hand (r24i).
- R24 · `RoundFileView.tsx:65` prints `fitness_terms` by `fmtSigned`; the terms carry no served word.
- R24 · `served_dashboard.py:613-615` stamps from `model_dump(mode="json")`, computed words included.
