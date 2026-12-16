# r16c: an unknown price is never read as a smaller one: a replay of unknown price meters at the most its node's caps allow, a banked reply and a banked cell row record their sends that closed unread, and the replay of either reads unread

## House rules
**Model: Opus.** **BASE: `<BASE>`** = the sha `git rev-parse origin/scn/r16d` prints after a fresh fetch, frozen
by the lander: release/next with **r16e2's three links landed** (a stop files what it read; a part at no price is
counted as a part; an L4 outer row carries its inner run's bill as `step_tokens`, which r16e's brief called its
link B and r16b's its link 4), plus h16d's two holdout commits on top (legs `potter/arms-unread` and
`capo/dropped-replayed`, three rules red by design; h16d's link 1 is on release/next already). `<REL>` =
`git merge-base <BASE> origin/release/next`. Record both and use them everywhere.

**Every `path:line` below was recounted at `e6e37aeb8` (release/next BEFORE r16e2), and the def is the cite.**
r16e2 edits, of the files you read or own: `domain/spend_rollup.py` (`StopSpend.spent` and `StopSpend.metered`
gone; `SpendBucket` and `SpendRollup` gain a count of parts at no price a side), `domain/spend.py` (`StepUsage`
gains two defs; `TokenAccount.from_step_tokens`; `bill_is_floor`), `application/scoring/sample_measurement.py`
(`emit_replayed_step_tokens`, one hunk) and `application/maintenance/steps.py` (three steps at the tail). It
edits none of `domain/money_fold.py`, `domain/records/money.py`, `domain/cycle_state.py`,
`infrastructure/llm/spend_book.py`, `scoring/walk.py`, `infrastructure/backend.py`, `domain/scoring.py`: there the
lines below stand unless another landing moved them. Recount every one at your base, and read
`git show origin/out/r16e2-report:report.md` § For r16c before the census: it names the two defs on `StepUsage`,
link 2's two counts and their readers, how an unknown older row is marked, and what `emit_replayed_step_tokens`
reads.

`briefs/common.md` (`git show origin/brief/wave-5:briefs/common.md`) binds you; where it differs, this brief wins.
**It differs:**
1. **The base is not an ancestor of release/next** (two judge commits on top). Check instead that
   `git log --oneline <REL>..<BASE>` prints two lines and that
   `git diff --stat <REL> <BASE> -- promptpotter webapp examples docs` is empty (the freeze adds judge files
   alone). Either false: stop, NOT RUN (never build the base yourself).
2. You file NO ledger row and edit no line of `docs/specs/code-debt-cleanup.md`, `docs/specs/roadmap.md` or
   `CHANGELOG.md` (the lander's): each row closed, each line reworded and each CHANGELOG line rides your report,
   verbatim (§ Report).
3. `gate.py --against` takes a REVISION: `python scripts/gate.py --against <BASE>`. No xdist, no WSL gate. The
   co-author line names the model you run as.
4. Save every ~20 minutes: a `wip:` commit pushed to `wip/r16c`; commit as soon as a link's first edit compiles.
5. `scripts/complexity_ledger.py::BASELINE` and every generated file (`*.generated.*`, served values,
   `landing_key.json`) you regenerate on your own branch for your gates; the lander regenerates them after the
   cherry-pick and merges none of their hunks. A BASELINE raise names its reason in that link's commit body and in
   the report.
6. This chain builds what r16b's brief called its links 5 and 6
   (`git show origin/brief/wave-5:briefs/r16b-hold-sized-by-declared-caps.md`, § Link 5, § Link 6: read both; where
   this brief differs, this brief wins) in ANOTHER ORDER, D5 first, so every prefix is landable, and adds D6's cell
   half.

**NOT LANDED (defs, read on `origin/release/next`; a landing's subject names no chain, so never grep one):**
`git grep -c "unread_sends" origin/release/next -- promptpotter` prints nothing (links 2 and 3);
`git grep -c "0.0 if usd is None" origin/release/next -- promptpotter/domain/spend_rollup.py` prints 1 (link 1:
module-level `metered`, `:458` at `e6e37aeb8`); and
`git grep -c "closed_unread" origin/release/next -- promptpotter/infrastructure/llm/spend_book.py` prints nothing
(link 2). Otherwise stop, and say which link's mark is on release/next.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16c origin/scn/r16d`. If `origin/wip/r16c` exists,
continue from it (common.md § successor). Push only `wip/r16c`, `arc/r16c`, `out/r16c-report`.

**WAITS-ON (content checks on <BASE>; a false one stops you, said in the report):**
Every check is a def grep on `<BASE>`: never a commit subject (a landing's subject carries no chain id).
- r16b's links 1-3 are under you (true on release/next since r16b2 landed):
  `git grep -c "class SendWaiting" <BASE> -- promptpotter/domain/records/money.py` prints 1;
  `git grep -c "context_limit" <BASE> -- promptpotter/connectors/harbor.py` prints a count.
- **r16e2 is landed under you, all three links** (each of its prefixes is landable, so each link has its own
  mark; the figure in brackets is what the grep prints at `e6e37aeb8`, before r16e2):
  - link 1 (a stop files what it read): `git grep -c "spent: SpendRollup" <BASE> --
    promptpotter/domain/spend_rollup.py` prints nothing [1], and `git grep -c "LEDGER_SPEND" <BASE> --
    promptpotter/application/session.py` prints nothing [2];
  - link 2 (a part at no price is counted as a part): `git grep -c "EXPORT_ARTIFACT_VERSION = 10" <BASE> --
    promptpotter/domain/export.py` prints 1 [nothing], and `git grep -c "incurred_unpriced_tokens > 0" <BASE> --
    webapp/components` prints nothing [1]. (`unpriced_tokens` in `spend_rollup.py` prints a count before and
    after r16e2: it is no check.)
  - link 3 (an outer row carries its inner bill as `step_tokens`; a step an attempt of which left unreported
    replays `unread`): `git grep -c "sent_usd" <BASE> -- promptpotter/domain/l4/inner_facts.py` prints nothing
    [2]; `git grep -c "No .step_tokens." <BASE> -- promptpotter/application/inner/spawn.py` prints nothing [1];
    and `git grep -c "unreported_attempts" <BASE> -- promptpotter/domain/spend.py` prints 2 or more [1: the field
    alone; r16e2 adds its one read, in the first of two defs on `StepUsage`].
  Any false: stop, NOT RUN, naming the link whose mark is missing. Then read its report's § For r16c
  (`git show origin/out/r16e2-report:report.md`); where the report is absent or holds no such section, read the
  two defs on `StepUsage` and `emit_replayed_step_tokens` at `<BASE>` yourself and print them in the census.
- the holdout is frozen under you:
  `git grep -c "def an_unread_replay_meters_at_its_bound\|def a_replay_of_a_dropped_send_reads_unread\|def a_replay_of_a_dropped_cell_reads_unread" <BASE> -- tests/journeys/served_leg.py`
  prints 3; `git grep -c "ARMS_UNREAD\|DROPPED_REPLAYED" <BASE> -- scripts/offline_run.py` prints a count; and
  r16e2's judge is under it: `git grep -c "def a_replayed_outer_cell_is_metered" <BASE> --
  tests/journeys/served_leg.py` prints 1.
- the designed reds stand, alone: `python scripts/gate.py --only offline-run`, then
  `python -X utf8 -m pytest tests/journeys -q` fails exactly three facts:
  `test_an_unread_replay_meters_at_its_bound` (on `potter/arms-unread`: the arm's ceiling counts less than its
  priced replays plus its unread replays' bounds), `test_a_replay_of_a_dropped_send_reads_unread` and
  `test_a_replay_of_a_dropped_cell_reads_unread` (on `capo/dropped-replayed`: 0 unread of 1 dropped, each). Any
  other red stops you, named: a fourth red on either new leg from `round_bills_as_filed` or
  `row_spend_is_its_own_filed_bill` (both re-read by r16e2's freeze, neither yet read on these two legs) is the
  lander's to re-point in the freeze, never yours.
- print, never assume, the keys you leave: `promptpotter/infrastructure/landing_key.json` `key`, the tail of
  `steps.py::STEPS` (its last `Step`'s to-key, which must equal that key: unequal, stop, NOT RUN) and
  `promptpotter/presentation/api/served_contract.py` `SERVED_CONTRACT` (`c9fc8a09971cea9f` and a tail of
  `c9db3e7966ec41bb` at `e6e37aeb8`; r16e2 moves L three times and P once, and r10c or r10e may have landed
  steps too: you chain from what you print).

**Every link ends the same way:** `python scripts/gate.py --changed` green (the designed reds excepted until the
link that turns each), one commit whose subject names `r16c link N` and whose body keeps common.md's form (three
one-line bullets, under 1000 characters: probes before → after; the lines the report carries for the lander; smells
fixed), then `git push origin HEAD:refs/heads/wip/r16c`. A resume starts at the first link
`git log --oneline origin/wip/r16c` lacks. **No paid call.**

**ROOT. R16β, its second clause: an unknown price is never read as a smaller one** (`docs/specs/code-debt-cleanup.md`
§ R16; decisions D5 and D6 TAKEN 2026-12-16, `docs/specs/roadmap.md` § Forks left to the operator, the R16β entry:
build them, never reopen them). One rule, three sites:
- **D5. A replay of unknown price under a replay-pricing ceiling meters at the most its node's caps allow, served
  unpriced;** with no priced bound it is refused as a send no rate prices is (`no_rate`).
- **D6. A banked answer records its sends that closed unread, and a replay with any reads `unread`.** A banked
  REPLY (the operator's word: the reuse caches' older entries are cleared at that landing).
- **D6 for a CELL row (the lead, 12-16, on h16c's reading that a dropped cell POST is resent):** the row records
  them as a reply does; a row banked before the landing holds the count as UNKNOWN, and unknown reads `unread`.

**ROWS IT CLOSES** (the strike is the lander's, from your report):
- R16β is closed whole by this chain with r16b2 and r16e2: your report says "R16β: no row stands" or names the one that does.
- **D5's Compare-ceiling judge** and **D6's reply and cell judges** (h16d's): green at links 1, 2, 3.
- r16b's operator question 1 ("D6 for a cell row"): answered, built at link 3.

**ROWS THAT STAY, with the reason the ledger keeps:**
- **A send that may have billed and reported nothing closes on the book as a `release`, at no cost**
  (`spend_book.py::Admission.close`): the SENDING campaign's ceiling counts a dropped send as nothing while a
  replay of its answer now counts unread. It is `roadmap.md` § "honest — every bill reconciled with the
  provider's" (r16 placed it there), whose fix is the fetch of the real bill. Your report words it as a standing
  line with the two readings side by side on `capo/dropped-replayed`; you do not change `close`'s book lines.
- **A round recounts the spend book per send**: its **Waits** stands.

**FILE SET (every file the chain may edit; any other is a cut):**
- link 1 (D5): `promptpotter/domain/money_fold.py` (`MoneyFold._replayed`, `_cost_of`),
  `promptpotter/domain/spend_rollup.py` (the MODULE-LEVEL `metered` alone: `SpendRollup.metered` is another def,
  and no line of `SpendBucket`, `SpendRollup`, `MeteredSpend`, `KindSpend` or `BilledSpend` is yours),
  `promptpotter/domain/records/money.py` (`ReplayMetered`),
  `promptpotter/domain/cycle_state.py` (the one `reserve_usd` fold line),
  `promptpotter/infrastructure/llm/telemetry.py` (`emit_replay_usage`),
  `promptpotter/infrastructure/llm/spend_book.py` (`SpendBook.file_replay`),
  `promptpotter/infrastructure/llm/reuse_cache.py`, `promptpotter/infrastructure/llm/openai_compat.py` (one def:
  a request's bound, unsent), `promptpotter/application/scoring/sample_measurement.py`
  (`emit_replayed_step_tokens`), `promptpotter/application/scoring/walk.py` (its one call), and
  `promptpotter/application/bench/llm_call.py`, `promptpotter/application/scoring/judges/call.py`,
  `promptpotter/domain/run_handles.py` only where a signature moves them; `steps.py` if L moves.
- link 2 (D6, reply): `promptpotter/infrastructure/llm/base.py` (`LLMResponse`), `openai_compat.py`,
  `reuse_cache.py`, `spend_book.py` (`Admission`), `telemetry.py` (one def, below),
  `promptpotter/application/maintenance/steps.py` (one step), one step home.
- link 3 (D6, cell): `promptpotter/domain/scoring.py` (`PipelineData`, its `WireRecord`),
  `promptpotter/infrastructure/backend.py` (`CellSends`, `_Answered`, `_post_once`, `_post_until_answered`,
  `run_query`, the in-process pair), `sample_measurement.py` (`_send_cell`, `measure_sample`,
  `emit_replayed_step_tokens`), `promptpotter/domain/spend.py` (`StepUsage`'s first def from r16e2's link 3,
  only where the ONE def must stand beside it), `walk.py` (the one call), `steps.py` (one step), a step home
  where § Proof owes one, `promptpotter/infrastructure/llm/CLAUDE.md` (one rule line; no layer file states it
  today).
- **RUNS BESIDE (the `STEPS` tail apart: every chain appends its own steps there and the lander re-chains the
  from-keys; two chains share at most ONE other named file, your defs named, every other def there theirs):**
  - **r10e**: nothing but the `STEPS` tail.
  - **r10c**: ONE file, `application/bench/llm_call.py` (theirs: `_ledger_response_payload`, `_call_record`,
    `_answered_record` and where `llm_call` builds and appends its answered line; yours: the argument list of its
    one call of `LLMReuseCache.answer`, and only if `answer` must take the client, link 1). r10c READS
    `reuse_cache.py` and `data_root.py` and edits neither.
  - **r21b**: ONE file, `application/scoring/sample_measurement.py`, and in it ONE def both edit,
    `measure_sample` (theirs: its re-raise clause and that clause's import; yours at link 3: where it files the
    row's `unread_sends`, with `_send_cell`, `cell_billing` and `emit_replayed_step_tokens`). You never touch the
    `except` clauses of `measure_sample`.
  - For each of r10c, r10e, r21b: `git grep` its landing mark at `<BASE>` (each prints 1 at `e6e37aeb8` and nothing once its
    chain landed: r10c, `git grep -c '"type": call.label' <BASE> -- promptpotter/application/bench/llm_call.py`;
    r10e, `git grep -c "def _lever" <BASE> --
    promptpotter/application/optimizers/potter/dispatch/l1_wire_schema.py`; r21b, `git grep -c "def arm_layer"
    <BASE> -- promptpotter/application/inner/spawn.py`). One that is NOT under you and
    whose `origin/wip/<id>` exists: print `git diff --stat <BASE> origin/wip/<id> --
    promptpotter/application/bench/llm_call.py promptpotter/application/scoring/sample_measurement.py`; a hunk
    inside the lines you must edit stops that link on the green prefix, named.
  - **NEVER beside r16f or r16g** (neither has a brief yet; both dispatch after you land, the ledger's order
    "r16e2, r16c, r16f"): r16f holds `domain/records/money.py::SendWaiting`, `domain/cycle_state.py`,
    `spend_book.py::room` and `spend_rollup.py`'s sums, four of your files; r16g holds `money_fold.py::bill_paid`
    and `_refund` and `records/money.py::BankedSpend`. `git ls-remote origin 'refs/heads/wip/r16f'
    'refs/heads/wip/r16g'` prints nothing, or stop, NOT RUN: the order was broken.
  - r02b is landed (no `wip/r02b` stands): `money_fold.py::_filings` is read, never edited.
- **NOT in the set:** the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`); `tests/edges/test_landing_steps.py`;
  `application/inner/**`; `webapp/**`, `application/views/**`.

**THE BAR:** readability first; names distinct and self-describing; every decision is made below. Where the tree
contradicts one, stop that link on the green prefix and say which, never redesign.

## Proof, tests and the holdout
- **No link adds a test function** (`tests/CLAUDE.md`: the default is none). The judge is the holdout: link 1 turns
  `an_unread_replay_meters_at_its_bound`, link 2 `a_replay_of_a_dropped_send_reads_unread`, link 3
  `a_replay_of_a_dropped_cell_reads_unread`; `a_send_never_bills_past_its_hold`,
  `a_cost_no_bill_can_be_is_kept_unread` and `row_spend_is_its_own_filed_bill` stay green on every leg at every
  link. Each link whose step no committed home bites owes a **step home** (`tests/CLAUDE.md` § Step homes): the
  smallest tree the step reads, written by the code at the key the step leaves, bytes untouched after;
  `tests/edges/test_step_homes.py` walks it. A step whose translator is `None` owes none.
- **The holdout is not yours.** Where a judge file calls a def whose signature you change
  (`git grep -n "emit_replay_usage(\|emit_replayed_step_tokens(\|run_query(\|file_replay(" -- tests scripts` at
  base), a hit in a judge file is a re-point hunk, named in the commit body, and nothing else there moves; a hit
  under `tests/edges` or `tests/rules` is yours to re-point.
- **At the tip:** common.md § Proof at the tip, with `--against <BASE>` and `--digests` both sides.

## Symptoms at BASE (read before link 1)
1. `spend_rollup.py`'s module-level `metered` (`:452`; `0.0 if usd is None`, `:458`) meters an unpriced replay
   `0.0` through `money_fold.py::MoneyFold._replayed` (`:407`, its call at `:417`), with no hold to keep it: a
   `search_incurred` cap counts it free. On `potter/arms-unread` the replaying arm's $0.009642 ceiling counts
   $0.020184 under 13 unread replays whose bounds sum $0.250692 (h16d's figures at `9aabada72`, before r16b2 and
   r16e2: print yours, match none). `cycle_state.py:1069` folds an unread `reserve_usd` as
   `view.reserve_usd or 0.0`. `MoneyFold._cost_of` (`:450`) counts an overshoot on a raw `past > was` (`:458`), a
   float residue included.
   **Since r16e2's link 2 the rollup already SAYS such a replay:** an unread replay is one of its bucket's
   incurred parts at no price, so every incurred figure over it reads `≥`. What is still wrong is the ceiling's
   count alone.
2. A banked reply's `cost_usd` `None` means both "our rate prices every token" and "a send may have billed, its
   bill and tokens unknown" (`reuse_cache.py::LLMReuseCache.answer` prices the second at our rate on the answered
   send's tokens). On `capo/dropped-replayed` the second campaign's replay of `capo_init`, whose first send was
   dropped, reads `rate_priced` $0.00018; its four siblings read `reported`.
3. A cell row banks the answered send's `step_tokens` alone (`backend.py::_post_until_answered` loops
   `_post_once`; a POST dropped after it left closes its admission and is sent again;
   `sample_measurement.py::measure_sample` files what the last reply reported). On `capo/dropped-replayed` the
   second campaign replays that cell `reported`, as its 118 siblings.
4. The row already holds one such count, read in two places by hand: `domain/spend.py::StepUsage.unreported_attempts`
   (`:107`; a backend's own attempts that left and reported nothing) makes the SEND close unread
   (`sample_measurement.py::cell_billing`, `:196`, its hand spelling at `:213`, which r16e2 leaves for you), and
   since r16e2's link 3 `emit_replayed_step_tokens` (`:171`; signature unmoved by r16e2) files the replay of such
   a step `unread` through the first of its two defs on `StepUsage`, a step with no token and no cost included
   (before it, the replay priced that row from `cost_usd` / `rate_priced_usd` as if every attempt were read, and
   filed nothing for a step `_billed_steps` left out). Recount both readers at your base; the row's own resends
   (Symptom 3) are still read by neither.
5. `spend_book.py::Admission.close` (`:851`) does not say whether it closed unread: the state is spelled inline
   (`:859`, `reported is None and outcome.may_have_billed`) and its caller reads `booked_usd is None` (`:817`,
   `:871`), which a rate-priced part also gives.

## The keys
- **L (landing key): moves at every link.** **Link 1** (`ReplayMetered` gains the bound: at base it holds
  `replay_id`, `hold_id`, `ledger`, `price`, `timestamp` and none): one step whose translator is `None`, and an
  unread line written before, which holds no bound, makes its meter's sum UNKNOWN (r16's `usd_sum` rule), never
  `0.0` (§ Link 1). **Link 2** (`LLMResponse` gains a field): one step, which clears the reuse caches. **Link 3**
  (`PipelineData` gains a key): one step whose translator is `None` (§ Link 3, why). Check at every link:
  `python scripts/build_specs.py`; name old → new key per link.
- **T (`--digests`): expected unmoved**; re-read them at your base. A moved treatment digest voids every banked L4
  outer cell: name it, old → new, and go on.
- **P (`SERVED_CONTRACT`): expected UNMOVED at every link.** Link 1 needs no served field: r16e2's link 2
  already serves an unread replay as an incurred part at no price, worded `≥` (§ Link 1). Run
  `python scripts/build_ts_types.py` at each link and print that it rewrites nothing; a rewrite is regenerated
  (its generated files under `webapp/` included), never hand-merged, and named old → new with the served model
  that moved. **Unmoved at link 3 unless `git grep -l PipelineRecord -- webapp promptpotter/presentation`
  prints** (nothing, read on release/next). A HAND edit under `webapp/` is not yours: stop that link, named.
- **B and the legs, under `gate.py --against <BASE>`:** the three designed reds turn green, one per link.
  `potter/arms-unread` moves at link 1 (its second arm stops on its first unread replay's bound: decisions,
  derived); `capo/dropped-replayed` moves derived at links 2 and 3. **Every other leg: decisions and requests
  expected UNMOVED** (no existing leg replays an unread price under a replay-pricing ceiling, drops a send that
  left, or reads a row banked before); derived files move at link 3 on every leg (each fresh row files
  `unread_sends`). Name each leg that moves otherwise; a moved decision or request on an existing leg stops that
  link.
- **Named for the operator before it runs (the stub repeats it), in plain words:**
  - *After link 3:* every cell stored before it reads as cost unknown when reused, because the stored cell never
    recorded whether one of its requests was dropped and sent again (that was written only in the log of the run
    that paid, and a stored cell does not say which run that was). It follows D3 as he took it ("older banked rows
    replay unread"). A comparison under a dollar budget counts each such cell at the most it could have cost
    (offline about $0.019 against a bill of $0.002 or less), not at its recorded bill; a cell with no priced bound
    is refused `no_rate` there. **The overcount is permanent for a cell until it is measured again; nothing ages
    it out.**
  - *After link 1:* a paused comparison under a dollar budget whose log already holds a reused answer of unknown
    cost will refuse to resume (`no_rate`): its old line recorded no bound, so its budget's count is unknown, and
    an unknown count is never treated as zero. It is relaunched, not resumed.
  - *After link 2:* the reuse caches start empty. A cap on the `bill` meter counts no replay
  (`domain/spend.py::METER_PRICES_REPLAYS`) and is untouched; print which campaigns' caps read `search_incurred`.

## What the planner trialled, and what it did not
- **Read, on a scratch tree of `9aabada72` with h16d's legs built by hand:** Symptoms 1-3's figures; that the
  dropped cell POST and the dropped optimizer send each close as a `release` on the first campaign's book; that
  every rule but the three designed reds is green on both legs.
- **NOT trialled: every link as code.** Each link opens on a first step or a stop-if for that reason. Treat a
  prediction the build contradicts as a stop, never as a number to match.
- **The refresh (2026-12-16, at `e6e37aeb8`), read and not run:** every anchor recounted by grep; h16d's two
  commits composed onto r16e2's freeze by `git merge-tree` (§ Lander's checks 1: the conflicts are append sites
  alone). **No leg was built on r16e2's code:** the three reds and every figure quoted are h16d's at
  `9aabada72`. Whether r16e2's link 3 already turns part of a red (it files an unread replay for a step an
  attempt of which left unreported) is unread: the WAITS-ON run of the journeys says.

## Order
Census (no commit), link 1 (D5), link 2 (D6, reply), link 3 (D6, cell). **D5 goes first so that every prefix is
landable:** with D5 in, a replay that reads `unread` is counted at its bound, so links 2 and 3 only ever widen what
reads unread under a rule that already counts it. (r16b's order, D6 before D5, had a prefix that metered a newly
unread replay `0.0`.)

## Census (no commit; its output opens the report)
- Per leg of the base's store, the `replay_metered` lines by (`kind`, `read`), and for each `unread` one the USD
  its meter counted; the three designed red lines verbatim.
- Every place an `LLMResponse` is filed
  (`git grep -n "LLMResponse" -- promptpotter/infrastructure/data_root.py promptpotter/application/maintenance`)
  and every place a cell row's `PipelineData` is read back from disk
  (`git grep -n "PipelineData.from_wire\|_PIPELINE.read" -- promptpotter`), each placed in a link's Owns or named
  as a reader of the new key's default.
- Every path on which one cell is sent more than once, printed with how each earlier send's admission closes:
  `backend.py::_post_until_answered`'s `_Resend` arms (a transport error after the send left; a 5xx; a throttle;
  the 400 recover), `_in_process_until_admitted`'s `CellThrottledError` loop, and any connector that holds its
  own sends. Each is in link 3's count or named with the reason it cannot close unread.
- For the lander's line to the operator: over the base's leg store, `backend_warning` lines by `kind`
  (`transport_error` with `resending`, `server_error`): how rare the loss is that every older row is now priced
  for.
- How r16e2's link 3 landed an L4 outer row banked before it: rebuilt by node from its inner run's ledger where
  that is in the home (a priced row like any other), else ONE step under the row's `terminal_node` holding
  `unreported_attempts: 1` (and the row's old cost as `rate_priced_usd`, a floor served nowhere as a price),
  which replays one UNREAD part: the field and the step, from its report's § For r16c, checked against the step
  in `steps.py`. Link 3 reads that mark through `StepUsage`'s def; two marks for one state stops link 3, named.
- The two readings of one unread replay, side by side on `potter/arms-unread` at base: its bucket's incurred
  count of parts at no price (r16e2's link 2, by the names its report gives) and what its ceiling's meter
  counted for it.
- `python scripts/offline_run.py --digests` and `python scripts/complexity_ledger.py`'s `package_lines`,
  `test_lines`, `test_facts`.

## Link 1: a replay of unknown price meters at the most its node's caps allow, served unpriced (D5; turns `an_unread_replay_meters_at_its_bound`)
**Wrong (at base):** Symptom 1.
**Owns:** `records/money.py::ReplayMetered`; `money_fold.py::MoneyFold._replayed` and `_cost_of`;
`spend_rollup.py::metered`; `telemetry.py::emit_replay_usage` and its two callers (`reuse_cache.py`,
`sample_measurement.py::emit_replayed_step_tokens`); `SpendBook.file_replay` and `run_handles.py`'s declaration of
it; the `reserve_usd` fold line in `cycle_state.py`.
**The decision:** an unread replay is to a replay-pricing meter what an unread bill is to its hold: counted at its
bound, named unpriced.
- `emit_replay_usage` takes the bound a send of that node would hold (`SendBound`). For a reply: the client owns
  ONE def that answers a request's bound without sending it (`openai_compat.py`: what the send path computes after
  its awaited `hold_ceiling`, lifted so the send path and this read call the same def);
  `LLMReuseCache.answer` asks the client for it only where the banked reply reads `unread` (a priced replay awaits
  nothing new). Its two callers (`application/bench/llm_call.py`, `application/scoring/judges/call.py`) change only
  if `answer` must take the client: never a callable passed down, never a second bound computation. For a cell:
  the bound is `sample_measurement.py::cell_bound`'s for the walk's point, which the scoring phase already awaits
  once per walk (`scoring/turns.py`, its `cell_bound(session, walk.ctx.search_point.pipeline_params)` call) and
  the walk's `take` (sync, `scoring/walk.py`) is handed; a replayed cell awaits none of its own. **First step
  (printed):** every site that awaits `cell_bound` (`git grep -n "cell_bound" -- promptpotter`) and the path by
  which that one figure reaches `take`. `file_replay` files the bound on the `ReplayMetered` line only where the
  price is `unread` (a priced replay holds none).
- `MoneyFold._replayed` → `spend_rollup.py::metered`: a replay whose price is unknown counts its bound's USD on a
  meter that prices replays (`METER_PRICES_REPLAYS`), and its line joins what the ledger serves as unpriced
  (`Filed.unpriced`'s reading, so `SpendCount.unreported` and every count text say it); the `0.0 if usd is None`
  goes for replays. A bill meter is untouched (it prices no replay).
- **An unread line with no bound** (every unread `replay_metered` line a standing ledger holds from before this
  link; the step translates nothing) makes its meter's sum unknown, by `usd_sum`'s rule, never `0.0` and never a
  default bound; a USD replay-pricing cap over an unknown sum refuses as the no-bound case below does. So a
  paused Compare campaign holding such a line resumes refused: named for the operator (§ The keys).
- **No bound, no count:** an unread replay whose node declares no priced bound (`cell_bound` is `None`: an L4
  outer cell), under a ceiling that prices replays in USD, is refused as a send is
  (`SpendBook.refuse_unpriced`'s rule and words: `NO_RATE`), before the row is taken; the refusal names the cell
  and says it was measured before its bill was recorded.
- The `reserve_usd` fold: an unread one folds as unknown, never `0.0` (one edit; if its readers need more than
  that line, leave it and report it). `MoneyFold._cost_of`: the overshoot compare reads `usd_room` (a float
  residue is no overshoot).
**Probes:** `git grep -c "0.0 if usd is None" -- promptpotter/domain/spend_rollup.py` **1 → 0**;
`git grep -c "past := max" -- promptpotter/domain/money_fold.py` printed before → after.
**Proof:** the D5 rule green on `potter/arms-unread`; its unread `replay_metered` lines printed, each with the USD
its meter counted; two throwaways (printed, not committed): an L4 outer row with no bound replayed under a USD
Compare cap is refused `no_rate`, its words printed; a ledger written at base holding one unread `replay_metered`
line, landed, reads its meter unknown and its resume under a USD Compare cap refused, its words printed.
**Stop-if:** the cache cannot reach the client that would have sent without a parameter threaded through more than
those two callers; the walk's `take` cannot be handed the phase's bound without a callable, a second await or a
bound computed twice (name the def); the rule needs a reading this decision does not give (print the rule's line); a served model
must gain a field to say "unpriced replay" and a webapp file must change with it; an existing leg's decision moves.

## Link 2: a banked reply records its sends that closed unread, and its replay reads unread (D6; turns `a_replay_of_a_dropped_send_reads_unread`)
**Wrong (at base):** Symptoms 2 and 5.
**Owns:** `base.py::LLMResponse`; `openai_compat.py`'s booked accumulator and `_llm_response`;
`spend_book.py::Admission.close`; `reuse_cache.py::LLMReuseCache.answer`; one def in `telemetry.py`; one step; one
step home.
**The decision:** `Admission` says whether its close was unread (`closed_unread: bool`: `reported is None and
outcome.may_have_billed`, or a reply whose `ReportedSpend.unread` is set): the ONE reading of that state, which
link 3 reads too. `LLMResponse.unread_sends: int`: how many of the call's sends closed so; the client counts them
over the call's sends beside `cost_usd`. `telemetry.py` owns the one def that prices a replay of a banked answer:
`unread` (`CallPrice(read="unread", usd=None)`) where the answer holds any unread send, else `call_price` as today;
`LLMReuseCache.answer` calls it, and link 3's cell replay calls the same def.
- **`closed_unread` replaces, never joins, the reading that stood for it.** The expression `reported is None and
  outcome.may_have_billed` stands once, in `closed_unread`; `close` derives its unknown `booked_usd` from it
  (`cost_usd` stays `None` for such a call: r16's rule, an unknown part makes the sum unknown). No reader infers
  "a send closed unread" from `booked_usd is None` or `cost_usd is None`, which a rate-priced part also gives:
  print `git grep -n "booked_usd\|cost_usd is None" -- promptpotter/infrastructure/llm` before → after
  (`openai_compat.py:300`, `:387`, `:415` at `9aabada72`) and place each hit as a SUM or delete it.
- **The step:** `LLMResponse` is filed in the reuse caches, so L moves. No translator can tell an old entry's
  `None` cost apart, so **the reuse caches are CLEARED by the step** (`optimizer_reuse`, `judge_reuse`: the
  operator's word, D6): it deletes their entries, counts them, and the dry run lists the count. The reuse caches'
  own home (`data_root.py`'s `TypeAdapter(LLMResponse)`) is the one the step clears; any OTHER filed home of an
  `LLMResponse` the census printed is not covered by the operator's word: stop link 2, named.
**Probes:** `git grep -c "unread_sends" -- promptpotter` **nothing → ≥3 files**;
`git grep -c "reported is None and outcome.may_have_billed" -- promptpotter` **1 → 1** (moved into
`closed_unread`).
**Proof:** the reply's rule green on `capo/dropped-replayed` (1 unread of 1 dropped, 4 priced), the cell's still
red; how many entries the step home's walk cleared.
**Stop-if:** the rule needs a reading this decision does not give (print its line); a second reader of an old
reuse-cache entry exists; `potter/healed`'s banked `null`-cost replies move a decision.

## Link 3: a banked cell row records its sends that closed unread, and its replay reads unread (D6 for a cell; turns `a_replay_of_a_dropped_cell_reads_unread`)
**Wrong (at base):** Symptoms 3 and 4.
**Owns:** `domain/scoring.py::PipelineData` (and `_PIPELINE`, the infra-key set beside it);
`backend.py::CellSends`, `_Answered`, `_post_once`, `_post_until_answered`, `run_query` and its one caller
(`sample_measurement.py::_send_cell`), the in-process pair (`_in_process_until_admitted`, `_in_process_cell`);
`sample_measurement.py::measure_sample`, `emit_replayed_step_tokens` and its one caller (`walk.py`); one step.
**The decision (the reply's record, on the row):**
- `PipelineData.unread_sends: int | None`: how many of the cell's sends left and closed with their bill unread
  before the one that answered (`Admission.closed_unread`, link 2's reading). `None` is the class's own word for
  "a key the record did not carry": a row banked before this landing, whose count is UNKNOWN. A row measured from
  here on always writes the key, `0` included (as `StepUsage.estimated` is always written): `0` is a reading.
  `step_tokens` stays the only place a row's token counts live: this is a count of sends, no twin of it. Its
  comment says why it stands beside `StepUsage.unreported_attempts`: one loss counted by who sent. The backend's
  own attempt arrives in the reply, on its step; our resend of the whole cell cannot, and names no step.
- **Who counts:** `CellSends` (one cell's resends, which it already warns) counts each admission of the cell that
  closed unread; `_Answered` carries the count out; `run_query` returns it beside `spent`; `measure_sample` files
  it. The in-process path counts the same way over its own re-runs. Never through `CellBilling` (a callable the
  caller would steer the count by) and never as a key smuggled into the reply's `data`.
- **ONE def answers "a step of this row closed unread"**, and nothing reads either field but through it: the
  row's `unread_sends` is not `0` (`None` included: unknown is never read as none) or that step's
  `unreported_attempts` is above `0`. The step half is already a def on `StepUsage` in `domain/spend.py` (r16e's
  link B, decision 6: `TokenAccount.from_step_tokens`, `views/render/sample.py` and `views/measurement_log.py`
  read through it, and are not yours): yours reads the step through that def and never spells
  `unreported_attempts` a second time; `domain/spend.py` is in your file set for that one def if the row's half
  must stand beside it. `sample_measurement.py::cell_billing` reads it for the SEND's `ReportedSpend.unread` (it
  spells the `unreported_attempts` test by hand today, `:212`), and the replay reads it: no second reading of
  either field anywhere.
- **The replay:** `emit_replayed_step_tokens` takes the row's `PipelineData` and files **one line per step that
  is billed or that the def calls unread, as at base** (r16e's base: an older L4 outer row with no inner ledger
  holds one step that bills nothing and replays `unread`; "one line per billed step" would un-file it): a step's
  line reads `unread` (link 2's one pricing def) where the def above says so, else as today. So a row whose
  `unread_sends` is not `0` files as many unread lines as it has such steps (we cannot say which step the dropped
  send reached), each metered at its node's bound by link 1; the holdout's leg bills one step a cell, and its
  count of lines is checked on that. A row with no step files no replay part, as at base: say how many of the
  leg's rows are so.
- **The step:** L moves. Its translator is `None`, for this reason, which the step's line and the report state:
  a stored row records no sends (its `step_tokens` are the answered send's alone). The dropped ones were warned
  on the paying cycle's ledger (`domain/records/provider.py::BackendWarningRecord`, from `CellSends.warn`) and
  released on the book, and an answer carries no filer (`infrastructure/store/CLAUDE.md` § The archive is not
  scoped by campaign) and outlives the campaigns whose ledgers hold them: no step reads them back onto a row.
  So every stored row reads `None`, unknown, and only a row whose step holds `unreported_attempts` could already
  tell. No file changes. The landing's dry run counts the rows that will replay unread (every cell row filed
  before): print that count over a copy of the leg store's oldest home, for the lander.
- `promptpotter/infrastructure/llm/CLAUDE.md`, one rule line: a banked answer, reply or row, records its sends that closed unread; unknown
  replays unread.
**Probes:** `git grep -c "unread_sends" -- promptpotter/domain/scoring.py promptpotter/infrastructure/backend.py`
**nothing → 2 files**; `git grep -n "unreported_attempts\|unread_sends" -- promptpotter` printed before → after:
after, `unread_sends` is READ in the one def alone, and `unreported_attempts` in `StepUsage`'s def alone (r16e's;
its landing step's mark is a write).
**Proof:** the cell's rule green on `capo/dropped-replayed` (1 unread of 1 dropped, the rest priced); the first
campaign's row for the dropped cell printed with its `unread_sends: 1` and a sibling's `0`; a throwaway (printed,
not committed): a row filed at base, landed, replays `unread`.
**Stop-if:** a cell sent twice reaches the row by a path the census did not print; the count cannot leave
`backend.py` without a callable or a flag passed down (name the def that would need it); r16e's link B left a
second mark for "banked before" beside `unreported_attempts` (census); a served model reads the row's price and a webapp file must change; an
existing leg's decision or request moves.

## Lander's checks (on the desk; never the runner's)
1. `git diff <BASE> <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py` holds only the re-point hunks the commit bodies name.
2. The three rules green at links 1, 2, 3, in that order; no other fact moved.
3. A COPY of the desk home landed by `python -X utf8 -m promptpotter land-data --dry-run` at the arc's tip: the
   reuse-cache entries cleared and the cell rows that will replay unread, both counted, shown to the operator
   before the real landing.
4. Operator, in § The keys' plain words: before link 3 lands, every cell stored before reads cost unknown when
   reused, counted at its bound under a comparison's dollar budget, until measured again (with the census's
   count of `backend_warning` lines: how rare the loss is); before link 1, a paused dollar-capped comparison
   holding a reused answer of unknown cost will not resume; before link 2, the reuse caches are cleared.
5. § R16β in the ledger struck to what stands; `roadmap.md`'s R16β entry marked DONE with what D5 and D6 became,
   the cell half included; the standing `release` line filed under the roadmap item that owns it.
6. Step homes re-homed under the keys release/next then holds: rebuilt by the code at that key, never renamed.

## Report (`report.md`, pushed to `out/r16c-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) the three designed reds at base
and the link that turned each; (2) the census's four prints; (3) link 1's `no_rate` throwaway; (4) link 2's cleared
count; (5) link 3's two rows and its landed-row throwaway, and the dry run's count of rows that replay unread;
(6) `build_specs.py` / `build_ts_types.py` per link, each key old → new; (7) equals-main at the tip, each moved leg
named; (8) any stopped link and its green prefix. Then per link its commit, +added / −deleted under `promptpotter/`
and in test code (`git diff --shortstat`), `test_lines` and `test_facts` before → after, probes before → after;
`--digests` both sides.
**Appendices (no limit):** "Rows closed"; "Lander's lines, verbatim" (each ledger strike, the `roadmap.md` DONE
line, the CHANGELOG lines below); "Standing" (the `release` line, with the two readings); "Symptoms"; each step's
counts; the base sha and `git log -1 --format=%cd origin/main`.

## CHANGELOG (the lander files these under `[Unreleased]`; plain words)
- **Fixed: an unknown cost counts against a comparison's budget at the most it could have been, never as zero.**
  A comparison run reusing an answer whose cost was never learned counted it as free. (link 1)
- **Fixed: a reused model reply whose original call may have been billed twice reads as cost unknown.** The cache
  of reused model replies is cleared once by this update. (link 2)
- **Fixed: a reused measurement whose original request was dropped and sent again reads as cost unknown.**
  Measurements recorded before this version did not record that, so each reads as cost unknown when reused; a
  comparison run under a dollar budget counts each at the most it could have cost. That overcount stays until the
  measurement is taken again. (link 3)
- **Changed: a paused comparison under a dollar budget that had already reused an answer of unknown cost does not
  resume.** Its budget's count is unknown, never zero; start it again. (link 1)

## Questions for the operator (the runner asks none; the lander carries these)
None the root rule leaves open. One consequence is named for him before link 3 lands (§ Lander's checks 4).

## Symptoms demand
A smell in a file the link owns is fixed there and named in that link's "smells fixed" bullet; every other is one
line of the report's "Symptoms" appendix (`file:line`, symptom, suspected root), never a ledger row. Placed already:
`spend_rollup.py::metered`'s 0.0, the `reserve_usd` fold, `_cost_of`'s raw compare: link 1. `Admission.close`'s
unnamed unread close: link 2. `unreported_attempts` unread by a replay: link 3. `Admission.close`'s `release`:
stays (§ Rows that stay).
