# rm1: a cap holds what it says, and stops nothing it can count

You are chain **rm1**. Read `common.md` and `wave-8.md` (`git show origin/brief/wave-5:briefs/<file>`). This stub wins over all.

- **Model: Opus.** Your files: `application/bench/line.py`, `application/origin.py` where it sets the reserve aside, `domain/l4/proxies.py`, `domain/money_admit.py`,
  `application/head_to_head_price.py`, `domain/spend_book` readers you need. Money lines keep their format: bills, grants and the book are survivors.
- One commit a finding, in this order. Never a hold below what a send can cost; never a bill read twice; an unknown stays unknown where nothing bounds it.
- After them, sweep once for the same mistakes: a figure that is bounded on the book but read as unknown somewhere else, and a share computed for each of several
  holders from the same remainder.

## 1. Self-optimization run under a dollar cap: one unread bill in a held-out seat makes the bench set-aside unknown, and every later send is refused, on each resume too
`promptpotter/application/bench/line.py:721` · important, introduced

**What happens.** State: an L4 outer run with a dollar cap and held-out seats. During the origin's held-out pass, one attempt inside one seat's inner run (hundreds of calls) times out or answers 5xx and reports no bill, or a seat errors before any call.

Path: domain/l4/proxies.py:240 files that step with cost_usd None. `_to_send_again` (line.py:721, called at 754) sums what the rows recorded. An L4 connector has no node figures (sample_measurement.py:366 answers None), so nothing bounds the unread step and the whole reserve is usd=None. origin.py:138 sets that aside, the share's count becomes unknown, and SpendBook refuses every send with NO_RATE.

Why this is a defect and not the 'unknown is unknown' rule: the unread attempt is already counted on the book at its hold's bound, so the spend is bounded; only the forecast of a repeat pass is unknown. The base reserved what the pass metered, always a number.

Outcome: after paying for its origin and held-out pass the run can send nothing. A resume takes the banked pass, whose reserve_usd is null, and is refused again. The only way offered is to lift the dollar cap.

Reach: the promptpotter-self datasets (research/, so checkout only): family.yaml has `bench_trigger: every_adoption` and a $2.5 budget, and debug/screen/smoke hold out seats. Of 39 seat rows the L4 pilots kept on this machine, 1 has such a step (`backend_cell`, 7 unreported attempts). That one is a search-panel row; held-out seats run the same way.

**What the second reader found.** Ran the candidate's own `inner_step_tokens`, `_to_send_again` and `SpendBook` under a $2.50 cap. Two clean seats: reserve usd=0.2, and round 1's first optimizer call is sent. One unread attempt in 1,001: reserve usd=None, and the call is refused NO_RATE ("an unknown dollar figure set aside for the bench"). An errored seat: usd=None and tokens=None, refused as well, so it is wider than reported: a second backend hole, a crashed inner run or an unread held-out area does the same (an inner run that hits its own cap does not, it halts the outer walk). Path: proxies.py:240 files the step's cost as null -> bench/line.py:754 -> origin.py:138 sets it aside unconditionally -> spend_book.py:492 yields NO_RATE for every kind of send. On L4 `node_figures` is None, so nothing bounds the gap. A resume reuses the banked pass (`HeldOutPass.answers` is true for a whole pass) with its null reserve, and `reserve_selection_pass` returns early on it. promptpotter-self ships `usd: 2.5` with `bench_trigger: every_adoption`, so its default is exposed; the pp-l4a pilot archive holds one real seat row with such a step. The base reserved the bench bucket's metered delta, always a number, and its `_room` never answered NO_RATE. Changed by 20eb2d816. The way out the message names (lift the dollar cap, bound in tokens) works for an unread step, not for an errored seat, whose tokens are unknown too.

**A fix it proposes.** File an L4 seat's cost as what its own run's book counted, an unread send at its hold's bound and an errored seat's run included, so `_to_send_again` always sums figures and never a null.

**Ruled:** the seat's own run already counted the unread send at its hold's bound: read that figure, do not invent a second estimate. The row still says that it holds an unread bill.

## 2. Raising a campaign's ceiling while two of its cycles run gives each cycle the whole raise, so together they may spend up to twice the ceiling
`promptpotter/domain/money_admit.py:523` · important, pre_existing

**What happens.** State: two cycles of one campaign are running. This is a supported state: decisions.md:24 says a campaign's live cycles share one ceiling, a steered fork is an offshoot whose parent can be started again (phases.py:320-331 refuses only a superseded cycle), and admission refuses only the same cycle or a full machine or account.

Path: set-limits -> change_run_limits -> change_budget -> `reshare`. For each live claim it computes ceiling - spent - what the OTHERS held before the move, so each claim receives the full difference. At a send, SpendBook compares only its own cycle's ledger with its own claim; nothing reads the campaign's total.

Outcome: with a $20 ceiling split 10/10, raising it to $30 lets each cycle spend $20, $40 in all. Lowering it and then putting it back is worse: at $12 both shares drop to $0 with nothing spent, so both runs stop, and back at $20 each may spend $20, twice the ceiling.

**What the second reader found.** Ran the real registry, `admit_job` and `change_budget`: two live cycles at $10 each under a $20 ceiling, set-limits to $30, and each claim becomes $20. I then opened each run's own book (`open_spend_book`) and billed $1 sends until it refused: each stopped at $20, so $40 was billed under a $30 ceiling. No send is asked at the campaign's total, since a cycle's book reads only its own claim and its own ledger. Lowering to $12 and raising back to $20 also leaves $20 each. Cause: `reshare` computes every share against what the others held before the move, so N live cycles each get the whole raise. Reachable: an account may run two cycles at once by default (OPENING_RUN_LIMIT = 2), a steered fork is an offshoot whose parent is not superseded and can be resumed beside it, and the fork can start on a higher budget. It contradicts decisions.md line 24 (live cycles share one ceiling). A comparison's roots are separate campaigns with their own ceilings, so the new comparison shape does not widen it. The base's `reshare` is the same arithmetic and gave the same numbers when I ran it. No debt-ledger row covers it.

**A fix it proposes.** In `reshare`, divide what the moved ceiling leaves once among the live claims (each keeps what it holds plus its part of the change, or each is computed against the claims already restated before it), so their sum never passes the ceiling.

**Ruled:** after any move the live claims never sum past what the ceiling leaves. Lowering and raising back ends where it began.

## 3. The start preview's 'It costs at most $X' leaves out LLM graders and origin replicates for a comparison, so the bill may pass it
`promptpotter/application/head_to_head_price.py:272` · minor, introduced

**What happens.** State: previewing a comparison (two or more roots) on a dataset graded by an LLM, or with `origin_replicates` set.

Path: `start_cost` ('The most *plan* may bill') adds only backend cells at `cell_bound` past the cap (lines 272 and 274). A comparison's cap counts the kinds optimizer, backend and judge only. A held-out row's grader is filed as bench and the noise floor as diagnostic, so both are billed past the cap and appear nowhere in the figure. At 0 rounds with no cap, the origin's graders are missing too.

Outcome: `new --preview` and the webapp's start form state a maximum that the run is allowed to pass. In practice the real bill passes it only where the grader is dear next to the target model, or replicates are asked for, because the cell figure is itself a worst case. The ledger's row on `start_cost` says only that it can read high.

**What the second reader found.** Read `start_cost` and ran it. Past the cap it adds only backend cells at `cell_bound`, whose figures cover pipeline nodes alone (`node_figures`), no grader. A comparison's cap counts optimizer, backend and judge spend only, while a held-out row's grader files as `bench` and the origin replicates as `diagnostic`, both outside it. With one grader and 5 replicates at 50 held-out rows: rounds 0 says "at most $0.0280" while graders may hold $0.108 more and replicates cost up to $0.040 more; rounds 3 with a $0.05 cap says "$0.0900" against $0.154 and $0.040 more. Three wider cases on the same lines: a single origin-only start with no dollar cap leaves its graders out too; `_bench_passes` counts two held-out passes even under `every_adoption`, which buys one per adoption; and the saturation verify, also `diagnostic`, is left out. The sentence shows in the CLI preview, the check-in's Start and the campaign Duplicate dialog. The ledger row on this function says only that the bound can read high, not low. The base had no such sentence; f5aa73625 added it. Impact is limited: a false promise about cents, only where a grader, replicates or a verify is in play, and cells usually bill below their bound.

**A fix it proposes.** Have `start_cost` price every pass the start sends outside its cap (each held-out row with its graders' request bounds, one pass per possible adoption, the replicates and the verify), and answer why nothing bounds it, instead of "at most", where one of them has no bound.

**Ruled:** `ln22` holds ln21's `_cell_bounds` in the same file: build on it. Price what the start really sends; where one part has no bound, say that instead of a number.
