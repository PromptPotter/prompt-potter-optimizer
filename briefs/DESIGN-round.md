# The round as one object (R13, R40, R22)

Read at `c1b3cc6ec1`. Spans are measured with an AST counter over `git show HEAD:<file>`; "guess" marks everything that is not yet written.
Of the new state types a full sketch exists (213 lines with blanks, 24 functions, 7 types; never run or type-checked), so that figure is counted:
(a private path)`.
This replaces the order and the slices of `DESIGN-candidate.md`. Nothing was run, gated or edited in a repo tree.

## 0. The claim, judged

**It holds. Do them as one root.** Three corrections to it, each of which shapes the object:

| Claimed | In the code |
|---|---|
| The five late facts are scattered collections of the state | True for three: unreplayed launches, the re-check, the held-out grade. The rate on the start's questions is a **comparison** (newest close's `origin_panel`), and the bill is priced off **another log** (the account's book). Both are joined at the one place that serves a candidate, never folded in |
| An arm holds everything | It does, with **three lifetimes**: what the round *ran*, what was *asked* of it, what was *paid* on it. One rule per part, not a flag per field, so R13's stop rule is not hit |
| An arm holds its look-ahead | No. `AheadArm` is "the head has this arm, the past moment you look at has not": two moments compared. Only an arm's open cells are its own |

**The three lifetimes, checked member by member.** Today 22 collections or cursors keep parts of a round:

| Part | What clears it | Members today |
|---|---|---|
| **Ran** | any entry into the round or one before it | `StandingRounds.rounds` `.arms` `.passes` `.series` `.decisions` `.walks` `.gene_sources` `.treatments` `.graded_under`; `Narration._arms`; `DashboardFold._rows_ran` |
| **Asked** | a rewind only | `.proposals` `.submitted` `.skipped` `.reads`; the audit: `_calls` `_warned` `_opened` `_closed` |
| **Paid** | nothing: a displaced walk cost what it cost | `ArmSends`, the verification marks, `labels_displaced` |

**One fact fits none of the three:** `CycleState._benched` is cleared by an entry, while the mark of the same pass is not. One pass, two
lifetimes. That is the bug shape in small; the grade joins its mark under *paid*.

**What stays outside the round, and why:** `bought` (what *this ledger* paid per round: a rewound round buys again, and the campaign sums it over
ledgers), `_own` and `_answers` (which rounds this ledger ran, which may show their audit). Facts of a ledger, not of a round. If a fourth turns up
while building, the shape is wrong: stop.

## 1. The root in one sentence

A cycle's state is its rounds, a round holds its arms, an arm holds its scores and its checks; every answer serves a part of that object, whole.

## 2. Census: who builds or completes an arm today

- `domain/narration.py::Narration` holds each arm's rows, state, fold and catch-ups (`_Announced` 26, `_Stated` 9), copying the last three from the close.
- `domain/cycle_state.py::StandingRounds` (115) holds nine maps of the same rounds; `CycleState.value` joins arms in by a key pair.
- `domain/dashboard_rows.py::ArmSends` (34) counts launches a third time, by (round, arm) for a walk and by (nothing, arm) for a check.
- **"Entering a round reopens it" is written six times:** `StandingRounds.displaced`, `CycleState._enter` (twice), `Narration.enter`,
  `DashboardFold.enter`, `store/campaign_store.py::EarnedRounds`.
- **Completed after it is made, five steps:** `ArmReading.on_line`, `.launches`, `.served`; `ServedRound.served`; `lineage_queries.py::read_cycle`,
  which copies in re-check and grade once more for the tree. Five fields are null in one answer and filled in the next.
- **The held-out grade: 18 types** in `domain/bench.py` (12) and `application/bench/line.py` (6). Most exist twice: once with the pair, once without.

## 3. The one shape

```python
class StandingRounds(NamedTuple):      # what CycleState holds, and the only copy
    held: dict[int, StandingRound]
    entered: int | None

class StandingRound(NamedTuple):
    number: int
    ran: Ran                           # dropped by any entry
    asked: Asked                       # dropped by a rewind
    paid: dict[ArmKey, Paid]           # dropped by nothing
    labels: int                        # one past the highest label a rewind displaced
    def entered(self, *, rewound) -> StandingRound      # THE rule, instead of five
    def reading(self, key) -> ArmReading                # off the arm and the close's election

class Ran:   arms: dict[ArmKey, StandingArm]; sources; passes; decisions; close; series; treatment; graded_under; rows
class Asked: skipped; reads; proposed; submitted; audit: RoundAudit | None
class Paid:  unreplayed: int; verify: Check | None; bench: Check | None

class StandingArm(NamedTuple):         # today's _Announced, _Stated and StandingArm in one
    state; own; catch_ups; basis; told; folded; caught; asked; slots; block; walk; outer
    announced(record) · took(record) · closed(close, key)      # its only three writers

class Check(FrozenModel):              # today's VerificationMark, with what the pass read
    state; rows; scored; level; failed_as
    reading: VerifyReading | BenchReading | None        # null before its first graded pass
```

The one served form, built in one function in `served_dashboard.py`:

```python
class Candidate(FrozenModel):          # today's LineArm, grown whole; DashboardCandidate goes
    address; reading: ArmReading; in_flight; verify: Check | None; bench: Check | None
    unreplayed: int; spend: BilledSpend | None; overlap: LineRate | None
```

**How two lifetimes live in it without nulls.** `ArmReading` loses its five late fields, so it says only what the round settled and is whole wherever
it is made. The late facts sit on `Candidate`, which only the line serves. No answer holds a field that another one fills.

**The browser's "final" copy of a closed round survives as it is.** `/rounds/n` serves `ran.close` and its arms' readings, all of the part an entry
drops as a whole; nothing in it can arrive later. `reads.ts::roundRead` keeps its rule and needs no new one.

**Who folds what into it.** Only `CycleState`. The arm's three writers take the arm line, the scored row and the close. A pass opened, scored or
graded goes to `paid` of the arm's own round, not of the round in flight (`PassOpened.arm` names it). `Narration` keeps its words and the run's
holds, and is handed the round it speaks of. A fork takes the parent's rounds at the cut and drops their audits.

**One paid decision reads this and must not move:** "is a fresh check due" reads the rounds of the cycle's *own* checks, which no rewind clears and
no fork inherits (`held_out.py::_verified`). It becomes one number on the ledger's own part, the last round it verified. `VerifyLedger` goes.

**Doors.** Terminal (`answers.py`, `readout.log`, `dashboard.json`), run skill (the same files), embedded run, REST and web app all read
`StandingRounds` or a `Candidate` made of it. The tree reads the same rounds; its own reader goes.
**Laws.** 1: no new record, commands and events as they are, views only read. 2: one type per subject, whole when made, one address. 3: `Narration`'s
arms, `ArmSends`, `VerifyLedger`, `read_cycle` and both twin sets go in the landing that brings the new form.

**The held-out grade (R22).** Two different facts lie in today's 18 types, and only one belongs on the arm:
- *An arm's own level on the held-out rows* (`BenchReading`) sits on the arm, in `Check.reading`.
- *The comparison*, pick over start (`BenchScore`), is the line's. It becomes one type with an optional pair and one validator: `state` is `read`
  exactly where the pair reads and both levels stand. One `PassGrade` (state, stop, counts, reading) replaces read/unread and paired/unpaired.
- Go: `PassOutcome`, `PairedOutcomes`, `UnpairedOutcomes`, `ReadBench`, `UnreadBench`, `_Standing`, `BenchLineFacts`, `_ReadPass`, `_UnreadPass`,
  `_PairedLine`, `_UnpairedLine`. New: `PassGrade`, `_GradedPass`. **18 → 9, not 18 → 3:** the other seven are a level, an arm's level, a price or why
  there is none, a curve, the headline, the line and its members, and each says something the others do not.
- It changes a filed record (`bench_scored`), so **it moves the landing key, and nothing else in this root does**. It is a slice of its own because
  its files and its key are its own. With the one reset now decided it needs no reader for old rows and no further word.

**What the free key would also allow, and I leave out:** a close filing one map of arms instead of `arms`, `folds`, `caught`. It would delete two
field lines and touch the readers of `.arms` (181 uses of the name in 88 files). They are made together and never apart, so nothing is wrong there.

## 4. Deleted and added

Python. "Goes" is measured and includes what is rewritten; "back" is counted for the sketched types and a guess elsewhere.

| Slice | File: symbols | Goes | Back |
|---|---|---|---|
| G grade | `bench.py`: the 7 types above 75, closure `standing` and the three-way return 27 | 102 | 47 |
| | `bench/line.py`: 4 twin types, alias, `_level` 38, filling `BenchLineFacts` 10 | 48 | 5 |
| S state | `narration.py`: `_Announced`, `_Stated`, 13 methods | 123 | 8 |
| | `cycle_state.py`: `StandingRounds` 115, `StandingArm` 11, `_step` 59, `_enter` 29, audit 39, `dashboard` 16, `VerifyLedger` + lines 27, the grade's part of `feed` 11, fields 12, rest 29 | 348 | 128 |
| | `domain/standing.py` (new): 6 types, 23 functions, imports | 0 | 229 |
| | `dashboard_fold.py`: `served_rounds` 71, `build_candidate_rows` 31, pass and row handlers 53 | 155 | 72 |
| | `dashboard_rows.py`: `ArmSends` 34, `LaunchedCell` 1 · `round.py`: `arm_readings` 13 | 48 | 8 |
| | `lineage_queries.py`: `read_cycle` 43, `CycleArm`, `CycleRoundsRead` 18 · `held_out.py`: `_verified` 5 | 66 | 25 |
| C candidate | `arm_reading.py`: five fields, three completers | 25 | 0 |
| | `dashboard_rows.py`: `VerificationMark` 27, `LineArm` 8, `DashboardCandidate` 9, `ServedRound.served` and bill lines 23 | 67 | 35 |
| | `served_dashboard.py`: `line_arm` 17, `_ahead` 17, marks and stamp 12 · `dashboard_fold.py` 7 · `evidence/read.py`: `_spend_to_round` 20 | 73 | 46 |
| W why, check, price | `decided_on` 3 → `Election.why` 13, questions a check would ask 6, words 5 | 3 | 24 |
| P picks | `_subset_readings` 11, `subset_rate` + `FITNESS` 6, `SampleRounds` + `_sample_rounds` 9, `n_scored` 2 | 28 | 24 |
| **Sum** | | **1086** | **651** |

| Net, Python | Lines | Functions | Types |
|---|---|---|---|
| G | −98 | 6 → 1 | 11 → 2 |
| S | −270 | 63 → 38 | 8 → 6 |
| C | −84 | 16 → 7 | 3 → 2 |
| W | +21 | 0 → 1 | 0 |
| P | −4 | 3 → 1 | 1 → 0 |
| **All** | **about −435** | **88 → 48 (−40)** | **23 → 10 (−13)** |

If every guess (not the sketch) comes back a third larger, it is still about −290 lines. "Back" for functions and types is a guess too, outside the sketch.

**Web app, on top of the cut being laid in `pp-cut`:** `VerifyReading.tsx` 85 + css 9, `RoundVerdict` 10, the "winner" row 12, `costBills` + `CostBill` and
the merging of two candidate lists about 15 = 131 go; the check row, the reason line, the price and the adding-up picker come back at about 58. **About −73.**

**The three that filled up Python last time, each out of something that exists:**
- *The reason* is 13 lines over sentences the engine already has (`deciding_pair.decided_text`, `ROUND_ADVANCE_INFO`, `vs_reference`). It replaces three
  weaker spellings, one in Python and two in the browser (25 lines).
- *The price* needs no preview read (45 lines, dropped). Bill ÷ paid launches × questions; the first two are on the `Candidate`, the third is what
  `derive_verify_samples` gives the command itself. No bill known: "cost unknown", never zero.
- *The comparison* is no new mechanism. Today `subset_rate` refuses each arm that did not answer **all** picked questions. The rework takes the
  questions all compared arms answered instead, and serves the same `LineRate`. It replaces what it is made of.

**Forms.** Places that keep a part of a round 22 → 1 object in 3 parts. Entry rule 6 → 2 (`EarnedRounds` stays, see 9). Completion steps 5 → 0. Fields
null in one answer and filled in another 5 → 0. Launch counts 3 → 1. Named lines −3 (`VERIFY_LEDGER`, `BENCH_READINGS`, `LABELS_DISPLACED`).

## 5. What moves

| | G | S | C, W, P |
|---|---|---|---|
| Landing key | **yes, once** (`bench_scored`) | no | no |
| Behaviour keys | no | potter's as text, others maybe | potter's as text |
| Wire | the grade's two shapes become one | **nothing: the generated specs and served values must come out byte for byte the same** | dashboard, round and export answers |
| Stored files | that one record | none | `dashboard.json`, which nothing reads back (`layout.py:185`) |
| Offline legs: decisions, requests to models | none may move | none may move | none may move |

## 6. What the operator would see change (yes or no, each)

G and S change nothing visible.

1. **Nothing picked: the bars stay as they are today** (settled: no change). The second bar, the ∩ press and "N launches unreplayed" stay too.
2. **Picked rounds add up.** The second bar stands on the questions all compared candidates answered; left-out questions are marked; if there are
   none in common, it says so and draws none. Recommendation: yes (ruled today).
3. **A candidate says in one sentence why it won or lost.** The "winner" row and the line on rounds without a winner go. Recommendation: yes.
4. **A check's result is a row right under the first score;** the block at the foot goes. Recommendation: yes.
5. **Under Verify: how many questions at most and what they may cost** ("up to 40 questions, about $0.02", an example), or why it is refused, before the press. Recommendation: yes.
6. **A fork shows a check its parent paid for with its result** (today the mark without the number), and a past moment shows the checks it had
   then (today none). Recommendation: yes.
7. **The export carries each candidate's bill;** its rate on the start's questions moves from the reading to the candidate. Recommendation: yes.

## 7. Slices

After each the tree is whole and no two ways stand.

| | What | Needs from `pp-fold` | Needs from `pp-cut` |
|---|---|---|---|
| **G. One held-out grade** — **buildable tonight, now** | `domain/bench.py`, `application/bench/line.py`; a line or two in `evidence/head_to_head.py`, `scripts/offline_run.py`, `HeadToHeadVerdict.tsx`; generated specs | nothing | nothing; one shared file, `offline_run.py` (two lines), and the generated ones are built again at the merge |
| **S. The round as one object** — next | new `domain/standing.py`; `cycle_state`, `narration`, `activity`, `dashboard_fold`, `dashboard_rows`, `round`; `store/{lineage_queries,read_model,campaign_store}`; `hierarchy_subtree`, `held_out`, and about 20 readers that name a map of the state | **must be landed:** its pickled folds name today's types, and both edit `read_model.py` | nothing. Four shared files, small edits: `cycle_reads`, `read_params`, `offline_run`, `served_leg` |
| **C. The candidate served whole** | `arm_reading`, `dashboard_rows`, `dashboard_fold`, `served_dashboard`, `cycle_reads`, `evidence/read`, `render/{export,answers}`; `series.ts`, `CostLane`, `SpendPane`, `reads.ts`, `types/candidate.ts` | through S | **must be landed:** `series.ts`, `CostLane`, `reads.ts` |
| **W. Why, the check, its price** | `round.py` (`Election.why`), `hierarchy`, `hierarchy_listing`, `held_out`; `VerifyAction`, `VerifyReading` (gone), `RoundFacts`, `LeaderPane`, `SearchpointDocument`, `verify.css` | through S | must be landed: `VerifyAction`, `SearchpointDocument`, `LeaderPane` |
| **P. Picks add up** | `served_dashboard`, `dashboard_rows`, `mask/{tree_lens,load,record}`; `CandidatesPane`, `SampleSetControl`, `address.ts` | through S | must be landed: `CandidatesPane`, `SampleSetControl` |

- G and S share no file but `offline_run.py`, so a second builder may take S as soon as `pp-fold` lands. C follows S. W and P follow C, in any order.
- **S keeps the property name `rounds` for the closed rounds**, so the readers that ask only for those (most of 35 call sites) do not change.
- **S in two steps for the builder, one landing:** first the three parts and the one entry rule, then `Narration`'s arms move in. It is not two
  landings: between them the arms would stand twice.
- **How S proves itself without a new test:** the offline legs give the same decisions and requests, and the generated specs and values are identical.
- **The browser's one address needs no slice here any more:** in `pp-cut` nine records are down to `CandidatePick`, `DocumentAt` (which adds the cycle and a
  label) and the list filter `CellsPreset`.
- **With the other root (one patch):** shared `bench/fork.py`, `head_to_head.py`, `mask/load.py`, `origin.py`, `campaign_store.py`. Its change to what a fork files
  touches the mint, not the rounds. Whoever lands second rebases a few lines.

**Added by the master, 21:50, for whoever builds W** (from EVIDENCE-EP09.md, corrected 1.2 and new section 4):
- The page DID say that C3.2 and C5.4 had won, in the grey line under the chart and as "winner yes" below the fold. What fails: a click paints the dot
  red and removes its winner mark (`DendrogramStrip.tsx:40`), and the crown stands on the present leader alone. So W also keeps the winner mark on a
  picked dot; the sentence at the top stays right, its reason is that the fact stood where nobody looks.
- 4.6: "Lift vs origin: not measured" explains itself with held-out's sentence (`paired_reading.py:120`), though what is off is the start's questions
  (`origin_panel.py:82`). W words it by the right switch.
- 4.2 (the lead passes on one question, no look back at an earlier leader) is a question about the algorithm. Not here, and not without a measurement.

## 8. What already exists and is used

- `RoundAudit`, the filed shape of a round's audit, is held as it is, instead of four maps that build it on demand.
- `Round.read_arm`, the one maker of a reading; `CellSheet.filled_from`, the one fill of a walk; `outer_cells` for an inner run's cells.
- `origin_panel_cells` (default 20 since today), `LineRate`, `SampleCoverage`, `LineCells`: the comparison under a pick.
- `derive_verify_samples`, `decided_text`, `ROUND_ADVANCE_INFO`, `VerifyReading.said`, `PASS_REFUSAL_INFO`: price, reason, result, refusal.
- `series_moves`: checks now move the state, so the version of the closed line needs three parts instead of five.

## 9. The strongest objection

**S rewrites the fold everything reads, and by itself answers none of the eight things the operator saw.** C, W and P could be built on today's maps first,
and reach the page sooner. *Against it:* they would then add the joiner that S deletes, which is the second way we are told not to build. And S is
checkable to the byte, which a visible change never is.

**What would prove the shape wrong,** each found inside S, before anything visible is built on it:
1. A served value or an offline decision moves, and the reason is a lifetime not in the table of section 0.
2. A fourth fact needs its own rule for being cleared. Then "three parts" is a flag per field in disguise: stop, land G alone, and say so.
3. Reading the state gets slower on a long ledger. Today each read builds every arm anew; the new one copies maps of finished arms, so I expect it to
   be cheaper, but **I did not measure it**. R13 asks for the timing before and after on a large ledger; the builder owes it.

**Not checked.**
- Whether `EarnedRounds` can go too. After `pp-fold` its reason is gone, but reading the full state at a campaign's start would parse every line of its
  old ledgers. It wants a timing first.
- The ten named lines that only read one field of the state (`CYCLE_FACTS` alone has 36 mentions in 15 files). R13's first half; not in these numbers.
- Whether the four other optimizers' behaviour keys move.

## 10. The evidence of EP 09, item by item

| Item | Answered by |
|---|---|
| 1.1 why a candidate won | W: `Election.why`, one sentence at the candidate, the same at every door |
| 1.2 why a better-looking one did not, and that two **had** won | W: it opens with "Won round 3" or names who did, with both readings |
| 1.3 whether a run got better at all | mostly not by this root. "Lift vs origin" says it once the start's 20 questions are asked again, which is the default since today |
| 1.4 one to one with the start | with nothing picked: the second bar, as today, once those 20 are asked. Under a pick: P. A run of 0.9.3 never asked them, and says so |
| 1.5 the chart reads as a fall while winners win | **not by this root**, by today's ruling: own levels stay on their own questions. W says beside the bar that it won. Of two winners on file with a reading, one stands above the start and one below, too few to change the default on |
| 1.6 picking rounds | P: picks add up, the shared questions are found by the server, the rest is marked, the reference gets its bar |
| 1.7 a check during a run is refused | not by this root: the run holds the cycle (`verify_admission`), an act's admission (R01). W only says so before the press |
| 1.8 a check's price and its result | W: the price from the candidate's own bill; the result, `Check.reading`, right under the first score |

Nothing struck in section 2 of the evidence comes back: no speed at the start, no picture of the whole gain, no second round limit, no change to when a
weak candidate is cut, nothing on image pipelines, the slow app or the pick after a pause.
