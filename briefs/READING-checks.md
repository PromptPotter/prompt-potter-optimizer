# READING-checks: what would we build if the checks did not exist?

Read at `pp-next` 3bf5e5d362 (`release/next`, clean), 2026-12-27. Nothing was run or changed. Two commits landed while I read
(25b789e3b3, 982d75b170): 9 lines in `scripts`, none in `tests`; the second makes each answer cheaper to file, so the times below are from before it. The operator's word of 22:45 sets the bar: a loss counts
only if it is **silent and cannot be undone**. A "leg" is one small campaign in its own process, with a real store and no model.

**Answer.** No, it is not simple enough yet. Of 104 legs, 24 hold every loss on the list. Of 52 rules over the legs, 17 do. Of 116 edge facts, 47 do.
That is about a fifth of today's processor time on GitHub and about 6,000 lines fewer. The engine need not change for it.

**How the numbers were taken.**
- GitHub: `gh run view 52117126941 --log` (main, nothing kept, 12-27), wall x cpu/wall of each check. Three other runs of the day read alike.
- Desk: `.gate_cache/legs/walls.json`, 102 leg walls, sum 7,895 s ("leg-s"). The two terminal legs are not in it (29 s each, from file times).
- Lines: spans off `ast`, and `wc -l`. A leg's processor time is NOT measured singly: I give it its share of the leg-s. **Those are estimates.**
- After-figures are the same shares of today's readings. No shape below was built or timed.

## 1. The losses

"Stoppers" are the separate checks that would go red. 13 of 20 losses are stopped three times or more, 3 twice, 4 once.

| # | The loss | What stops it today | Stoppers |
|---|---|---|---|
| 1 | A call is billed twice, never, or at another sum | `a_bill_is_what_its_world_answered` on every leg (`offline_run.py:1519`), 3 served-bill rules, `edges/run_bill`, `send_hold`, `priceless_bound`, `call_cost`, `connector_cells` | 9 |
| 2 | A run spends past its cap or the coupon | `a_send_never_bills_past_its_hold`, `served_cap_is_its_books_count`, 11 cap legs, `rules/money_admit`, 6 edge files | 9+ |
| 3 | The wrong account or key pays | `edges/host_coupon` (3 facts), `connector_cells:134`, `run_bill:183` | 3 |
| 4 | Charges vanish when run data goes | `edges/landing:308`, `spend_outlives:96` and `:163`, leg `upgraded` | 4 |
| 5 | A paid answer is lost (two writers, tidying) | `edges/measurement_archive`, a fact per way | 1 |
| 6 | A paid answer is bought again | `measurement_archive:115`, the resumed legs' cell counts | 2 |
| 7 | Two prompts' answers under one key | `rules/search_point`, `edges/search_point`, `measurement_archive:66`, `campaign_config` | 4 |
| 8 | A failed call counts as a wrong answer | `rules/fitness_fold`, `edges/n8n_cell`, `send_bound:122` and `:221`, legs `arm-unanswered`, `l4-seat-unreached` | 6 |
| 9 | A resumed run decides otherwise | 15 resumed legs of the matrix, `crossed-resumed`, `graded-fitness-resumed`, `stepped`, `l4-forked-resumed`, `edges/wiring` | 20 |
| 10 | Answers arriving in another order decide otherwise | 10 pressed legs, `paused-billed` | 11 |
| 11 | A closed round is played again, a cell scored twice | `no_closed_round_reentered`, `walked_once` | 2 |
| 12 | Two processes run one campaign | `edges/cycle_holds`, `reaper`, the terminal legs | 3 |
| 13 | A fork writes into its parent, or sees other held-out rows | 2 rules, `edges/fork`, legs `diverged`, `rebased`, `forked-origins`, `l4-forked-*` | 8 |
| 14 | A held-out row reaches the search | `rules/bench`, `rules/fence`, `no_bank_row_outside_the_fence`, `edges/draft_campaign` (2) | 5 |
| 15 | A comparison counts the wrong rows or another campaign's | `bench_counts_as_filed`, leg `controlled`, legs `joined-*`, `edges/served_reads` | 5 |
| 16 | The verdict's arithmetic is wrong | `rules/paired_reading`, `estimator`, `race`, `election` | 1 |
| 17 | An L4 edit is not what its inner run ran | 4 rules, 5 L4 legs | 4 |
| 18 | One account reads or acts in another's | one fact per door in 10 edge files | 1 |
| 19 | A key or secret leaves the box | `edges/sealing`, `log_redaction`, `api_perimeter:65` | 1 |
| 20 | An engine change moves decisions and nobody is told | `behaviour_keys.json` off 5 straight legs, `equals-main` (desk only) | 2 |

**What stops nothing on this list.**
- Legs: `served-presses`, `resumed-tail`, `renamed-rows`, `every-adoption`, `seed-1`, `replicated` (2), `gated`, `worse-arm` (2), `banked-arms`, `authored-arm`,
  `limits-moved`, `healed`, `healed-cut`, `unhealed` (4), `every-judge`, `web-priced`, `root-refused-alike`, `l4-renamed-rows`, `l4-seat-refused`.
- 32 of the 52 rules are fed by ONE leg (`served_leg.py:2354-2423`). Such a rule is a case, not a property.
- 22 of 49 edge files whole (section 5).
- Gate checks: surface-ledger, size-tokens, undiffable, doc-claims, instruction-files, vendor-marks, definitions-open, help-imports, and the memory caps.
  They keep the repo tidy. That may be worth it, but it is another purpose.

**Same lines, many times.** By each leg's own list of lines it ran: 31,419 engine lines in all, 13,118 of them run by every leg. 58 of 104 legs run no line that
another leg does not run, all 30 legs of the optimizer matrix among them. Twelve legs reach 95.5% of the lines.

## 2. History

**GitHub, 10-05 to 12-27: 90 red runs** (`gh run list --workflow CI --limit 1000`, logs read by script, some by eye; a run can stand in two rows).

| Cause | Runs | A fault in the engine? |
|---|---|---|
| The gate's own memory cap | 32, 23 of them with no other failure my search found | no |
| Browser tests, deleted since | 19, plus 3 where the server never started | not opened |
| **A resumed leg decided otherwise (`levi`)** | **9** (10-11 to 10-15) | **yes**, d5e92e5b0f: every clamped call sent one seed, so two calls at once shared a reply. Silent. |
| A generated file not written again | 7 | no |
| A rule "held vacuously": its leg no longer reached the case | 5 | no |
| The built package started on a clean machine (`smoke_wheel.py`) | 4 | **yes, two**: a file missing from the wheel; health answered 500 |
| A test's own stand-in was wrong | 3 | no |
| Single facts | 8, one a flake | some may be (a lock file reused, an answer slot); causes not opened |
| Install, mypy, eslint, others | the rest | one mypy red was a half-landed rename |

- **Never red on GitHub:** layering, faults, surface-ledger, deptry, extras, definitions-open, schema-builds, refusal-words, help-imports, size-tokens, undiffable,
  lockfile, vendor-marks, optimizer-schemas, specs, optimizer-plugin, tsc, vitest, vite-build, ruff.
- **No rule over the legs was ever red on GitHub for an engine fault.** Its reds were vacuous or the memory cap.
- **At the desk** one leg is on record as finding something new: 942f554786, "`potter/capped` and `levi/capped` scored fewer cells at the same bill".
  Commit fd51d06dbe names another: `optimizer-plugin` on Windows met a path too long.
- **Most special legs were written after the fault was known**, "red at base": e55b1396f6, 2fdf6f25f9, 0610cbba04, e2fc205363, cc8d2f388b. They record; they did not find.
- **The limit of this:** a red run at the desk leaves no record. "Never red" means never on GitHub.
- **What the operator met on 12-27** (cut-off answers called healthy, a lead passed on one question, a cap moved and nothing started) was v0.9.3 or
  main just after it, green on GitHub.

So two kinds of check earn their place by record: **the pair (one run broken off and resumed, one not, same decisions)** and **the built package started once**.

## 3. The shape, thought through

Where a leg's time goes (file times of 105 legs, desk, 12-27): 16 to 17% until its first ledger line, 78 to 79% the run, 5% filing what it served. Together the legs walk 321
cycles, 1,017 rounds, 35,231 cells. That is about **30 ms of processor per cell with no model**. The cost is the number of cells, not the cold starts.

| Shape | Saves | Can no longer see | Engine changes? | Verdict |
|---|---|---|---|---|
| Many legs in one warm process | at most 17% of leg time, no lines | state leaking from one run to the next hides | maybe: the data root is bound per process (`leg_env`, :4569); not traced further | no |
| A store in memory | unknown; appends were 94 of 606 s in one profile of the suite | losses 4, 5, 9, 11, 12 are about the disk | yes, a second store beside the first | no: a second way |
| **One campaign that meets many events, beside its unbroken twin** | 20 legs, 1,210 leg-s (15%) | which event broke it; drop a flag and run again to learn it | no: the flags exist (`--press --skip-at --skip-resumed --cell-usd`) | **yes** |
| Properties over made-up ledgers | `admission_holds`, 308 lines, against `rules/money_admit`, milliseconds | whether a door asks the book at all | no | yes for money; the rules tier is this already |
| Facts from the ledger alone | the served files' digests: 5% of leg time, 228 lines | a served read that moved while its ledger did not | no | yes for the digests; keep the bill rules on the served value |
| What the type checker proves | not counted; payload shapes and closed enums under `strict` | nothing | no | no such duplicate found, not searched in full |
| **One system per loss** | Windows legs and their judges: about 2,360 of 4,482 processor-s, a job of 743 s | a fault only Windows shows inside a long run | no | **yes**, but the 3 legs that kill a process stay on both |

**Built in.** `Log.append` already takes a `check` under its lock (`read_model.py:437`). Two rules can be refused there instead of looked for afterwards: a closed round entered
again, a cell scored twice in one walk (16 and 17 lines as rules). I did not check that the fold there knows both, so I cannot promise it costs fewer lines.
"A bill past its hold" must NOT be refused: a provider may bill more, and an honest trace files it.

**The 24 legs that stay** (1,844 leg-s, 23% of today, plus the two terminal legs):
- 5 straight runs, one per optimizer: loss 20.
- 5 pairs, one per optimizer: the unbroken run with a skip, and the same run billed, pressed, paused inside a walk and resumed. Losses 1, 6, 9, 10, 11.
- `controlled` (15), `rebased` (13), `capped` and `unpriced` (1, 2), `gate-lost` (11, 12), `interrupted` and `interrupted-twice` (12, real Ctrl+C).
- `l4-mixed` and `l4-forked-in-walk`: 1, 13, 17 for L4.

**The 17 rules that stay**, each over every leg: `closed_as_lined`, `walked_once`, `read_within_draw`, `no_closed_round_reentered`, `round_bills_as_filed`, `arm_bills_as_filed`,
`row_spend_is_its_own_filed_bill`, `a_bill_is_what_its_world_answered`, `a_send_never_bills_past_its_hold`, `served_cap_is_its_books_count`, `cells_as_filed`,
`fork_stands_on_its_parents_partition`, `bench_counts_as_filed`, `no_bank_row_outside_the_fence`, `a_fork_leaves_its_parent_and_replays_its_cells`,
`an_edit_reaches_the_seat_it_names`, `a_cut_seat_is_counted_and_billed`.

## 4. The gate's own code

32 commits since 11-26 moved a memory number in it; 99 of the 378 commits touched it (`git log -G`, `git log -- <files>`).

| Machinery | Lines | Needed when legs are cheap? |
|---|---|---|
| Leg store: keys, reach, what stands (`leg_store.py`) | 299 | mostly not. 24 legs fresh each time are about 340 processor-s on Linux. A folder per leg is enough. |
| Comparing every leg with a base revision (`offline_legs.py:94` to the end) | 275 | no. The committed key says "decisions moved"; `git diff` of two straight traces says where. |
| Digests of all a leg served (`DerivedCanon`, `seat_names`, `derived_files` and helpers) | 228 | no, they serve that comparison |
| Memory peaks and caps (`metering.py`, `Check.mb`, `owed_readings`) | 243 and part of `graph.py` | no. 32 red runs, no fault. One line keeping the pool narrow is enough. |
| Walls and pool order (`gate_upkeep.py`) | part of 117 | no, once the longest leg is not five minutes |
| Kept greens (`last_green.py`) | 139 | at the desk yes, for mypy and pytest; not for legs |
| Part runs (`--platform-bound`) | small | yes, it names what Windows alone can prove |
| The key of un-run code (`unrun`, `_unvouched`, `traced`) | 87 | yes for now: it holds loss 20 where the straight run does not go |
| `complexity_ledger.py` | 1,182 | stops no loss here, 15.5 s. It is the operator's size rule (`CLAUDE.md`). **The operator decides.** |

## 5. Recommendation: what to delete, dearest first

Seconds are processor-s on GitHub (Linux share after row 1), then leg-s at the desk. Lines are leg builders plus their rules, a floor: table rows, flags, names and the fakes only
they use come on top.

| # | Delete | GitHub | Desk | Lines |
|---|---|---|---|---|
| 1 | **Legs and journeys on Windows**, but `interrupted`, `interrupted-twice`, `gate-lost`. The suite job runs them; the legs job goes. | ~2,360 | - | few |
| 2 | **Nine L4 legs**: `l4`, `-pin`, `-authored`, `-levers-reversed`, `-replayed`, `-renamed-rows`, `-seat-refused`, `-seat-unreached`, `-forked-resumed`, with `nested_reads_as_top`, `candidates_its_own` and 8 one-leg rules | 342 | 1,894 | 586 |
| 3 | **20 matrix legs**: `warm`, `pressed`, `resumed`, `pressed-resumed` for each of 5. The pair that stays gets `--press --cell-usd` on its resumed half; `paused-billed` goes with them | 227 | 1,260 | ~0 |
| 4 | **Repairs, gates, seeds**: `diverged`, `gated`, `seed-1`, `replicated` (2), `dropped-replayed`, `unhealed` (4), `healed`, `healed-cut`, `worse-arm` (2) | 143 | 795 | 287 |
| 5 | **Joins, presses, single forks**: `joined-verdict`, `joined-needs-rows`, `root-refused-alike`, `renamed-rows`, `served-presses`, `resumed-tail`, `authored-arm`, `banked-arms`, `criteria`, `forked-origins`, `forked-drifted`, `resumed-edited`, `bench-paused`, `bench-refused`, `arm-unanswered` | 136 | 751 | 980 |
| 6 | **Judges and crossover**: `every-judge`, `graded-fitness-resumed`, `graded-unanswered`, `crossed` (3), `every-adoption`, `stepped` | 118 | 656 | 24 |
| 7 | **Single money cases**: `capped-room`, `-room-apart`, `-graded`, `-unmeasured`, `-after-arms` (2), `web-priced`, `coupon-clamped`, `limits-moved`, `arms-unread` | 79 | 437 | 240 |
| 8 | **69 edge facts** (below) | 65 to 95 of 158, both systems, by their number | not split | 3,178 |
| 9 | `controlled-bare`, `controlled-refused` | 34 | 187 | 80 |
| 10 | Digests of what a leg served, and `equals-main` | ~5% of what stays | - | 503 |
| 11 | `upgraded` and `journeys/test_landing.py`, once the next release has landed where it must | 13 | 70 | 130 |
| 12 | Rules `stop_as_declared`, `round_files_are_the_closes` | - | - | 30 |
| 13 | Leg store, memory caps, walls | - | - | up to 542 |

**Sum:** at least 6,000 lines without row 13 (31,324 in `scripts` and `tests` today). GitHub from 4,482 processor-s to about 800 to 900. The rest is then eslint, mypy, pytest and
the legs, near equal. At the desk the legs' 1,052 s come to about 250 s, or about 330 s at three quarters of the width.

**Edge facts that stay, 47 in 27 files** (line of each):
`account_spend` 52 · `api_perimeter` 19, 65 · `bearer_tokens` 46, 74 · `call_cost` 61 · `ceiling_admission` 35 · `cycle_holds` 28 · `delegation` 76, 120 · `docker_host` 25 ·
`draft_campaign` 21 · `exhibit` 101 · `host_coupon` 237, 285, 329 · `host_surface` 35 · `job_registry` 25 · `landing` 112, 267, 308 · `log_redaction` 34 · `mcp_door` 46 ·
`measurement_archive` 66, 115, 146, 240, 289, 371, 426 · `priceless_bound` 154 · `run_bill` 139, 183 · `sealing` 18, 48 · `send_bound` 179 · `send_hold` 40, 99, 148 ·
`served_reads` 16 · `sign_in` 63, 181 · `spend_outlives` 96 · `store_layout` 33, 58 · `wiring` 35, 116.

**Files that go whole, 22, 2,053 lines:** `admission_holds` 308, `queued_grants` 219, `connector_cells` 180, `command_log` 150, `search_point` 123, `optimizer_manifest` 106, `pass_cancel` 106,
`closed_rounds` 82, `reaper` 82, `open_cycle` 80, `fork` 77, `mint` 76, `campaign_config` 72, `n8n_cell` 71, `measurement_log` 64, `visits` 56, `tabular_ingest` 48,
`launch_refusals` 42, `campaign_ceiling` 34, `gate` 28, `rates_refresh` 27, `optimizer_members` 22.

**The rules tier stays** (52 facts, 3,166 lines): pure arithmetic, no store, and it holds loss 16 alone.
**`smoke_wheel.py` stays**: a published version cannot be taken back.

**End state, in ten lines.**
1. Types and the store's own refusals come first.
2. 52 pure facts hold the arithmetic of the verdict and of admission.
3. 47 facts hold the archive, the doors between accounts, and money when several write at once.
4. Each optimizer has one straight run. Its key is committed.
5. Each optimizer has one pair: unbroken, and broken off in every way at once. A new optimizer gets both for free.
6. Seven more legs: a comparison, a fork, a cap, no price, a lost child, Ctrl+C once and twice. Two for L4.
7. 17 rules read every leg. None is written for one leg only, but the three that need L4 or a comparison.
8. Linux proves everything. Windows proves locks, signals, paths and process death.
9. The built package starts once on a clean machine.
10. The gate runs these in order, with no store of legs, no memory book and no walls.

**Order. Each slice ends smaller.**
1. Rows 1 and 2. They need nothing new and take the most: about 2,700 of 4,482 processor-s.
2. Row 3. First show for one optimizer that skip, press, pause and bill together still leave the decisions unmoved. **I did not check that**; if a press moves where a skip lands,
   keep the skip out and use it in one optimizer's pair.
3. Rows 4 to 7, 9 and 12, one commit. The surviving rules' feeding legs (`served_leg.py:2342-2423`) must be pointed at the 24, or they fail as "vacuous".
4. Row 8. 5. Rows 10, 11, 13. 6. The two rules into `Log.append`; then try `ROUNDS = 3` (`leg_store.py:40`), one number, for about a quarter off the straight runs and pairs.

Cuts in `tests/journeys` and `INVARIANTS` are a commit of their own, by someone who writes none of the engine change beside it.
Dropping `seed-1` may move capo's committed key once (`rules/offline_run`: a key reads every straight draw). Not checked.

**What I give up.** 12% of the engine lines the legs run today (31,419 to 27,667). Most lie in the served presses, the draft builder, the repair ladder of a reply, pacing after a
refusal, and the terminal's launch prices. A fault there shows on screen or stops the run. Not so for a replay whose first price was lost: it could read as known again.

## 6. The strongest argument against me

**Running a line is not holding a loss.** Many of the 35 rules I drop stand for a real fault that careful reading found between 12-18 and 12-25: a fork's cell billed on its parent, a
seat that measured nothing, a dropped send read as priced. Each was silent. GitHub may never have shown them red because the desk stopped them first, and the desk keeps no record. If
one returns, nobody will know which week it came. One campaign with five events also fails as one: its first difference hides the next.

My answer: in the commits I read, reading found the fault and the leg came with the fix. I expect the general rules (the bill is what the world answered, the resumed run decides alike)
to show several of them. I have not proved that rule by rule. **Before slice 3, take five of the dropped rules, put their old fault back, and see whether the 24 legs go
red.** If two or more stay green on a money fault, keep `capped-unmeasured` and `dropped-replayed`: 114 leg-s.

## 7. Not checked

- No leg, test or gate was run. The after-figures are shares, not readings. The split of the suite's time between edge facts is unknown.
- The skip, press, pause and bill flags together (slice 2). Whether `Log.append`'s fold knows closed rounds and scored cells.
- The causes of the 19 browser reds and of 4 single facts. The bodies of most edge facts: I judged by name, first line and file, not line by line.
- `test_resume.py`, `test_spend.py`, `test_straight.py` in `journeys` read legs that go. Their facts on the press, the L4 siblings, the bench pause, `capped-room`, `replicated` and `gated`
  go too, 6 of 11 facts; the twin table (`test_resume.py:55-63`) shrinks to its `SKIPPED` row. Not in the line counts.
- Which helpers fall with the cuts (`spend_world.py` 476, `offline_world.py` 1,584, `factories.py` 649). Likely several hundred lines more.
