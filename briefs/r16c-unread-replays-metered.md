# r16c: an unknown price is never read as a smaller one: a replay of unknown price meters at the most its node's caps allow, a banked reply and a banked cell row record their sends that closed unread, and the replay of either reads unread

## House rules
**Model: Opus.** **BASE: `<BASE>`** = the sha `git rev-parse origin/scn/r16d` prints after a fresh fetch
(`eae7abe46`), frozen by the lander: release/next `2edb72be8` with **r16e2's three links landed** (a stop files
what it read; a part at no price is counted as a part; an L4 outer row carries its inner run's bill as
`step_tokens`, which r16e's brief called its link B and r16b's its link 4), plus h16d's two holdout commits on top
(legs `potter/arms-unread` and `capo/dropped-replayed`, three rules red by design; h16d's link 1 is on release/next
already). `<REL>` = `git merge-base <BASE> origin/release/next` (`2edb72be8`). Record both and use them everywhere.

**This is run 2.** Run 1 stopped at link 1 before any edit, on two of its stop-ifs (`git show
origin/wip/r16c-run1-out:report.md`: read it whole; never push to a `-run1` ref). The lead's decisions are built
in below and win over every other line. After run 1: **the walk owns its own bound** (§ File set, § Link 1) and **no
unknown sum enters a meter** (§ Link 1, § The keys). After the run-2 critique and the planner's census
(2026-12-17):
- **No carrier marks an old unbounded line: link 1's step DROPS it, with the CAMPAIGN it names, whole** (§ Link 1,
  The step): a new step def, `_wipe_campaigns`, built from `_wipe_cycles`' mechanics, never a flag on it. It
  removes everything but the campaign ceiling's `hold` lines, which stay on the book as `delete_campaign` leaves
  them (the lead, after the run-3 critique; r16f's row 4). `Filed` gains nothing.
- **A row's count is written from its own facts where they prove it.** Only an L4 outer row proves one (§ Link 3,
  The step).
- **An unread replay meters at `(unread_sends + 1) ×` its node's figure** where the count is known. **A `None`
  count meters at the most the cell path's caps allow, and no cap bounds it** (§ Link 3, Each unread line's
  bound): a throttled send is resent with no cap and can close unread. So the lead's rule refuses it `no_rate`
  under a dollar replay-pricing level: "If a loop on the path has no cap, those rows have no bound and are
  refused `no_rate`". The paying-ledger join that would clear some rows is declined (§ Questions).
- **The repair-rung undercount (once a Symptoms line) is a row for r16f under R16** (§ Rows it closes, row 3).

Run 1's census at BASE, which you re-print and never assume:
L `2a9d18bc048cc5b8`, P `32ed1103196596fa`; digests estimator `e0fa60466fbdbb3b`, capo `7ea7909a2388c935`,
capo-pobb `ce74c16be9bee767`, gepa `045470ed6fd28203`, levi `b24bd7c82c9c56bd`, potter `df8ccae69bc1d2ee`;
`package_lines` 109319, `test_lines` 17874, `test_facts` 241; every WAITS-ON and NOT-LANDED check below held; the
three designed reds alone (its appendix holds them verbatim).

**Every `path:line` below was recounted at BASE for run 2; the def is the cite, the number a hint.** Read
`git show origin/out/r16e2-report:report.md` § For r16c before the census: it names the two defs on `StepUsage`
(the first is `StepUsage.left_unreported`, `domain/spend.py:112`, which `emit_replayed_step_tokens` reads at
BASE), link 2's two counts and their readers, how an unknown older row is marked, and what
`emit_replayed_step_tokens` reads.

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
`git grep -c "await cell_bound(" origin/release/next -- promptpotter/application/scoring/turns.py` prints 1
(link 1: `run_walks`' fold, `:161`, which link 1 replaces with the per-node await); and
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
  `promptpotter/presentation/api/served_contract.py` `SERVED_CONTRACT` (run 1 printed L `2a9d18bc048cc5b8` and P
  `32ed1103196596fa` at BASE; you chain from what you print).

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
  them as a reply does; a row banked before the landing holds the count as UNKNOWN unless its own facts prove it,
  and unknown reads `unread`. The lead, after the run-2 critique: D5's "the most its node's caps allow" holds for
  an unknown count too. The cell path's throttle resend has no cap, so an unknown count bounds nothing (§ Link 3).

**ROWS IT CLOSES** (the strike is the lander's, from your report):
- **ONE ledger row by title, at link 3: "An unknown older row's floor sits in a field named for a rate price"**
  (`docs/specs/code-debt-cleanup.md` § R16, the row naming chain r16c). Link 3's step drops the floor (§ Link 3, The
  step), so no `rate_priced_usd` holds a value no rate priced (its re-test).
- **The R16β paragraph's clause "D5 and D6 are chain r16c's …"**: the lander strikes it from your report's line "D5
  and D6 landed by r16c". Every other row under R16β stands with its owner. None of them is D5's or D6's.
- **D5's Compare-ceiling judge** and **D6's reply and cell judges** (h16d's): green at links 1, 2, 3.
- r16b's operator question 1 ("D6 for a cell row"): answered, built at link 3.
- **Rows to file (never closed here), verbatim in the report for the lander, each under R16, owner r16f:**
  1. (the lead's decision 2, after run 1) **An unknown amount has no home in `Budget`.**
     - `domain/spend.py::Budget.plus` raises on `usd=None`, and an amount and a bound share one type.
     - So an unpriced bill whose hold holds no USD counts none (`money_fold.py::_unpriced_of`).
     - The bench reserve folds unknown as `0.0` (`cycle_state.py:1069`, `view.reserve_usd or 0.0`).
     - A replay's bound is served inside the ceiling count's `billed` part (`spend_book.py::SpendBook._spent` reads
       `Filed.metered` whole as `used_usd`).
     - An unread replay line filed with no USD bound meters none, yet its ledger's count is unknown. From link 3 on,
       the code writes such lines routinely wherever no dollar replay-pricing level refuses them: a reused older cell
       (count `None`) or an L4 outer cell (no figure). `SpendBook._spent`,
       `money_admit.py::CampaignShare.spent`/`.metered` (`_share`, `reshare`, the launch admission) and
       `campaign_store.py::_metered` (`metered_spend` → `spend_book.py::spend_counts`; `cycle_metered` →
       `bench/fork.py::cut_run_fork`) read that count as known, a dollar cap armed later included.
     - Root: a meter amount can be unknown.
     - **Re-test:** a dollar cap armed after such a line reads its ledger's count unknown.
  2. (after r21b; the lead's decision 3) **A cell row a raise filed carries no count of its unread sends.**
     - `measure_sample`'s `except` clauses (r21b's) and `_send_cell`'s `_answered_nothing` path never see
       `run_query`'s count: `run_query` raises `FailedSendError(answer.outcome)` (`backend.py:339`) and drops it.
     - So such a row reads `None` and replays unread, refused under a dollar replay-pricing level.
     - Root: a raised send carries what its cell's sends closed.
     - **Re-test:** a charged error after a dropped request files its row's `unread_sends: 1`.
  3. (the lead's decision 4, after the planner's census) **An unread reply's replay drops a priced rung's price
     and bounds an unread rung below its own.**
     - `LLMResponse.cost_usd` is the call's one price, `None` once any send is unread (`base.py`), and
       `RepairAttempt` (`domain/round_audit.py`) banks a rung's tokens, never its price. A cell row is the same:
       an earlier send that closed priced (a 5xx or 429 whose reply reported usage) is in neither its
       `unread_sends` nor the `+1`.
     - So link 2's replay meters `(unread_sends + 1) ×` the request's send bound: a rung that failed its schema
       and was priced is in neither the count nor the `+1`. An unread rung is bounded at the request's bound,
       while its own messages carry the failed answer.
     - It is inside this chain's root (a replay's figure), but closing it takes more than one edit across link
       2's files (a read price kept beside the unread count, and a rung's own bound), so it is filed here.
     - Root: a banked reply keeps each send's read price beside its unread count, and a rung is bounded by its
       own request.
     - **Re-test:** a replayed reply whose priced rung failed its schema, and whose next send closed unread,
       meters the rung's price plus that send's own bound; and a replayed cell whose first send closed priced on
       a 5xx meters that price beside its answered steps.
  4. (the lead's decisions 3 and F3, after the planner's census and the run-3 critique) **A campaign's delete
     leaves its hold on the book, at both doors.**
     - `campaign_store.py::CampaignStore.delete_campaign` releases its pointer, banks its cycles' stops, and
       removes its inner trees and its directory, but it never touches the account's book.
     - Link 1's step door, `steps.py::_wipe_campaigns`, leaves the book the same way, so both doors leave one
       shape. The campaign ceiling's `hold` lines (`on: campaign`, `hold_id` the campaign's directory, restated
       on each ceiling move by `money_admit.py::reshare`) outlive the campaign.
     - Root: a campaign's delete releases its hold in the same write, at both doors.
     - **Re-test:** after a delete, the book holds no hold line naming the campaign.
- **Symptoms lines (the report's "Symptoms" appendix, suspected root R16, owner r16f proposed; never a ledger row
  from you):**
  - S1, a web search: `sample_measurement.py:222-229`, `cell_billing` bills a web search as a `Billed` part on
    node `web_search`, but `emit_replayed_step_tokens` replays `step_tokens` alone. So a replay of a cell that
    paid a search files no part for it, and no replay line ever meters a web node's figure.
  - S2, a wiped cycle's spend: `steps.py::_MintedCycle.spent()` reads `spend.spent`, which
    `_stops_file_what_they_read` drops at `e1c020f8 → 4bfc9499`. A wipe at a later key (r14c's `_dropped` →
    `_wipe_cycles`) words every wiped cycle "its spend unknown (no stop reported one)". Suspected root R14;
    owner: r14c's lander.

**ROWS THAT STAY, with the reason the ledger keeps:**
- **A send that may have billed and reported nothing closes on the book as a `release`, at no cost**
  (`spend_book.py::Admission.close`): the SENDING campaign's ceiling counts a dropped send as nothing while a
  replay of its answer now counts unread. It is `roadmap.md` § "honest — every bill reconciled with the
  provider's" (r16 placed it there), whose fix is the fetch of the real bill. Your report words it as a standing
  line with the two readings side by side on `capo/dropped-replayed`; you do not change `close`'s book lines.
- **A round recounts the spend book per send**: its **Waits** stands.

**FILE SET (every file the chain may edit; any other is a cut):**
- link 1 (D5): `promptpotter/domain/money_fold.py` (`MoneyFold._replayed`, `:407`; `_cost_of`, `:450`),
  `promptpotter/domain/spend_rollup.py` (the MODULE-LEVEL `metered`, `:479`, alone: `SpendRollup.metered` is
  another def, and no line of `SpendBucket`, `SpendRollup`, `MeteredSpend`, `KindSpend` or `BilledSpend` is yours),
  `promptpotter/domain/records/money.py` (`ReplayMetered`),
  `promptpotter/infrastructure/llm/telemetry.py` (`emit_replay_usage`),
  `promptpotter/infrastructure/llm/spend_book.py` (`SpendBook.file_replay`, `:626`; ONE def that refuses a replay,
  and `refuse_unpriced`, `:554`, whose words and category it shares, spelled once), `promptpotter/domain/run_handles.py` (its declaration of
  `file_replay`, where the signature moves it),
  `promptpotter/infrastructure/llm/reuse_cache.py` (`LLMReuseCache.answer`),
  `promptpotter/infrastructure/llm/openai_compat.py` (one keyless def: a request's bound, unsent, lifted from what
  `_chat`, `_one_attempt` and `_admitted_send` compute; all three call it), `promptpotter/infrastructure/llm/registry.py` (read only:
  `openai_compat_spec`), `promptpotter/application/scoring/sample_measurement.py` (`cell_bound`, `:285`, split
  by node with its signature and return unmoved; `emit_replayed_step_tokens`, `:178`),
  `promptpotter/application/scoring/walk.py` (`Walk.take`, `:409`; `WalkState.claim_price`, `:163`, only where
  the order needs it), **`promptpotter/application/scoring/turns.py`** (the lead's decision 1: `run_walks`, `:138`,
  its fold at `:161`; `_ScoringPhase`, `:234`, one per-walk record beside `cell`, `:244`; `take_head`, `:512`;
  `_catch_up`, `:112`, and its one caller `start_catch_ups`, `:684`), `promptpotter/application/bench/llm_call.py`
  (the argument list of its one `cache.answer` call, `:293`: `call.request`, never `call.client`) and
  `promptpotter/application/scoring/judges/call.py` (`ask`, `:19`: its one request built once and handed to
  `hash_call`, `answer` and `_sample`, which builds it again today; the replay's refusal converted),
  `promptpotter/application/maintenance/steps.py` (one step; the new `_wipe_campaigns`; the mechanics it shares
  with `_wipe_cycles`, `:2076`, lifted out of it into named defs that both call (§ Link 1, The step), with
  `_wipe_cycles`' signature and writes unmoved; read through `_MintedCycle`, `:1794`, `_parent_ledger`, `:120`,
  `_ledgers`, `:67`, `_account_of`/`_held_on`, `:939`/`:945`, and `_inner_trees_wiped`'s removal, `:1229`), one
  step home, and the `tests/edges` re-points § Proof names.
  **NOT link 1's** (decision 2): `Filed`, `Budget`, `SpendCount`, `SpendBook.count`, `SpendBook._spent`,
  `SpendBook._reading`, `domain/cycle_state.py` (r16f's).
- link 2 (D6, reply): `promptpotter/infrastructure/llm/base.py` (`LLMResponse`), `openai_compat.py`
  (`_admitted_send`, `:354`, its booked accumulator at `:390`/`:422`; `_one_attempt`, `:595`, which returns it;
  `_ParsedReply`, `:246`, beside `booked_usd`; `_climb_retry_ladder`, `:489`; `_chat`, `:440`; `_llm_response`,
  `:290`: the count rides beside `booked` through each), `reuse_cache.py`,
  `spend_book.py` (`SendOutcome`, `Admission`), `telemetry.py` (two defs, below: the replay's pricing def and its
  bound's multiplication), `promptpotter/connectors/harbor.py`
  (one read, `:1106`: an agent's dropped send, read by hand as `exc.outcome.may_have_billed`),
  `promptpotter/application/maintenance/steps.py` (one step), one step home, `tests/edges/test_search_point.py`
  (`:53`, `:60`) where a signature moves it.
- link 3 (D6, cell): `promptpotter/domain/scoring.py` (`PipelineData`, its `WireRecord`, `MeasuredCell.replayed`
  `:271`, `_SAYS_EVERYTHING`), `promptpotter/application/scoring/row_diagnostics.py`
  (`extract_sample_diagnostics`, its one `pd == PipelineData()` read, `:40`),
  `promptpotter/infrastructure/backend.py` (`CellSends`, `_Answered`, `_post_once`, `_post_until_answered`,
  `run_query`, the in-process pair), `sample_measurement.py` (`_send_cell`, `measure_sample` outside its `except`
  clauses, `cell_billing`, `emit_replayed_step_tokens`), `promptpotter/domain/spend.py` (`StepUsage`'s first def
  from r16e2's link 3, only where the ONE def must stand beside it), `walk.py` (the one call), `steps.py` (one
  step; it reads the key as `steps.py::_INNER_REPORT`, r16e2's spelling, never an import of `proxies.py`), one
  step home,
  `promptpotter/infrastructure/llm/CLAUDE.md` (one rule line; no layer
  file states it today), and the `tests/edges` re-points of `run_query` and `emit_replayed_step_tokens`.
- **RUNS BESIDE: none running.** Every chain that overlaps you has landed or is landing on release/next, which is
  about to be `ebdc81ee4` (L `e3e6a5ea63811154` once r24h and r14c land, P `5417ca6f05b258d0`). Your BASE stays
  `scn/r16d`; the lander re-chains your steps' from-keys onto the tip's L. The `STEPS` tail and each chain's own
  step def above it stay apart: every chain appends its own step there, and a chain shares at most ONE other named
  file, your defs named, every other def there theirs.
  - **Landed or landing on release/next AFTER your base: r10e, r24f-2, r02c, r14b, r21b, r24h and r14c.** Your
    base lacks all of them, and the lander composes your links onto them by cherry-pick. Print each overlap below
    with `git diff <BASE> origin/release/next -- <file>`. A hunk of theirs inside a def you must edit stops that
    link on the green prefix, named.
    - **r10e** (`cabc247b2`): the `STEPS` tail alone among your files. It edits `bench/node_context.py`, an
      `open_walk` caller, so `WalkOpening`, `open_walk` and `WalkState`'s fields stay unedited (§ Link 1).
    - **r14b** (`aa01e6694`): the `steps.py` tail; `campaign_store.py`, which you read and never edit.
    - **r21b** (`170973ed2`): `sample_measurement.py`'s `shared.errors` import block and `measure_sample`'s
      `except` clause (theirs; you never touch the `except` clauses); `run_stop.py::run_end`, which you read only
      through `budget_cut`; the `steps.py` tail.
    - **r24h**: in `steps.py`, its step def `_param_rows_state_no_stated` and `_PARAM_ROWS_FILED` above `STEPS`,
      and the tail; its other files are none of yours.
    - **r14c**: in `steps.py`, `_null_levels_say_why` and its helpers (`_dropped` among them), `_on_top` lifted to
      module level out of `_fork_asks_are_starts`, and the tail. `_wipe_cycles` is untouched there (its text hashes
      equal at BASE and on `arc/r14c`). Put your lifted defs and `_wipe_campaigns` after `_wipe_cycles`, so no
      hunk of yours touches `_fork_asks_are_starts` or r14c's insert.
    - **r24f-2** (`398f4b024`): ONE shared file, `promptpotter/domain/spend_rollup.py`.
      - Yours: module-level `metered` (`:479` at BASE, `:482` on release/next, untouched by r24f-2) and, if
        `metered` needs a name, the `from promptpotter.domain.spend import (…)` block, which r24f-2 also edited.
        The lander resolves that one block.
      - Theirs: `SpendBucket`, `SpendRollup` (its `billed_beside_incurred`), `MeteredSpend`, `KindSpend`,
        `BilledSpend`, `_buckets_line`, the `money_text` import, and `money_text.py::billed_beside_incurred_text`
        (not yours).
      - It moved `SERVED_CONTRACT` (P `32ed1103 → 127a734f`) and the generated webapp files. The lander
        regenerates them after your cherry-pick.
    - **r02c** (`50807c6ac`): `run_phase_control.py`, `initialization/scoring_scope.py`,
      `initialization/open_cycle.py`, `bench/held_out.py`, `commands/measuring.py`; none is yours. `turns.py`
      imports `run_phase_control.py` (read, never edited) and `open_cycle.py` awaits `cell_bound` (its line
      unmoved by r02c; its signature and return stay yours unmoved, so that call never moves).
  - **r10c** (landed under you): `application/bench/llm_call.py` (theirs: `_ledger_response_payload`,
    `_call_record`, `_answered_record` and where `llm_call` builds and appends its answered line; yours: the
    argument list of its one call of `LLMReuseCache.answer`, link 1).
  - r21b's one shared def: `measure_sample` (theirs: its re-raise clause and that clause's import; yours at link
    3: where it files the row's `unread_sends`, with `_send_cell`, `cell_billing` and `emit_replayed_step_tokens`).
  - r10c's landing mark: `git grep -c '"type": call.label' <BASE> -- promptpotter/application/bench/llm_call.py`
    prints nothing (it printed 1 at `e6e37aeb8`, before r10c landed).
  - **NEVER beside r16f or r16g** (neither has a brief yet; both dispatch after you land, the ledger's order
    "r16e2, r16c, r16f"): r16f holds `domain/records/money.py::SendWaiting`, `domain/cycle_state.py`,
    `spend_book.py::room` and `spend_rollup.py`'s sums (three of your files, and the line decision 2 files for
    it); r16g holds `money_fold.py::bill_paid`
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
  `tests/edges/test_step_homes.py` walks it. All three steps translate (link 1 drops, link 2 clears, link 3 writes
  an outer row's count and drops its floor), so each owes one unless the census names a committed home it bites.
- **Each link's proof is two commands:** `python scripts/gate.py --only offline-run`, then
  `python -X utf8 -m pytest tests/journeys -q -k <rule>`. The rule's red line is what must stop printing, and
  every other fact stays as it printed at base.
- **The holdout is not yours.** Where a judge file calls a def whose signature you change
  (`git grep -n "emit_replay_usage(\|emit_replayed_step_tokens(\|run_query(\|file_replay(\|\.take(\|cache.answer(\|LLMResponse(" -- tests scripts`
  at base), a hit in a judge file is a re-point hunk, named in the commit body, and nothing else there moves; a hit
  under `tests/edges` or `tests/rules` is yours to re-point. At BASE the grep finds no judge hit, and these
  `tests/edges` ones: `emit_replayed_step_tokens` at `dspy_child.py:253`, `test_call_cost.py:106`,
  `test_run_bill.py:206` (links 1 and 3: give it ONE final signature at link 1, the row's `PipelineData` and the
  walk's per-node figures, so link 3 moves no caller); `file_replay` at `test_run_bill.py:40`; `cache.answer` at
  `test_search_point.py:60` (it gains the request, never a client: § Link 1, A reply) and `LLMResponse(` at `:53`;
  `run_query` at `dspy_child.py:68`, `:210`,
  `spend_world.py:342`, `test_connector_cells.py:116`, `test_send_bound.py:73`, `:166`.
- **At the tip:** common.md § Proof at the tip, with `--against <BASE>` and `--digests` both sides.

## Symptoms at BASE (read before link 1)
1. `spend_rollup.py`'s module-level `metered` (`:479`; `0.0 if usd is None`, `:485`) meters an unpriced replay
   `0.0` through `money_fold.py::MoneyFold._replayed` (`:407`, its call at `:417`), with no hold to keep it: a
   `search_incurred` cap counts it free. On `potter/arms-unread` at BASE (run 1's print): the replaying arm's
   $0.009642 ceiling counts $0.020184 under its 11 priced replays' $0.0 and its 13 unread replays' bounds
   $0.250692; the unread ones are cells alone (`backend` 7, `bench` 6; no optimizer or judge replay reads unread
   there). `MoneyFold._cost_of` (`:450`) counts an overshoot on a raw `past > was` (`:458`), a float residue
   included. (`cycle_state.py:1069`'s `view.reserve_usd or 0.0` is r16f's, filed by your report: decision 2.)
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
4. The row already holds one such count, read in two places: `domain/spend.py::StepUsage.unreported_attempts`
   (`:109`; a backend's own attempts that left and reported nothing) makes the SEND close unread
   (`sample_measurement.py::cell_billing`, `:213`, spelled by hand at `:230`,
   `any(usage.unreported_attempts …)`, beside the def `StepUsage.left_unreported`, `:112`), and since r16e2's
   link 3 `emit_replayed_step_tokens` (`:178`) files the replay of such a step `unread` through
   `left_unreported`, a step with no token and no cost included. The row's own resends (Symptom 3) are still read
   by neither.
5. `spend_book.py::Admission.close` (`:851`) does not say whether it closed unread: the state is spelled inline
   (`:859`, `reported is None and outcome.may_have_billed`), its caller reads `booked_usd` (`openai_compat.py:390`,
   `:422`), which a rate-priced part also leaves unknown, and `connectors/harbor.py:1106` spells it a third way on
   a raised send (`exc.outcome.may_have_billed`).
6. **(run 1's stop 1)** `turns.py::run_walks` (`:161`) awaits `cell_bound` for each walk's point and each prior's,
   then keeps only their `_dearest` (`phase.cell`): the walk's own figure is dropped, so `Walk.take`, the one place
   a replay is filed (`:418`), cannot read it. Fixed at link 1 (the lead's decision 1).
7. A replay claims its price before it files it: `Walk.take` calls `WalkState.claim_price` (a write, the campaign's
   `PricedKeyRecord`) before `emit_replayed_step_tokens`; `LLMReuseCache.answer` calls `claim_call_price` before
   `emit_replay_usage`; `emit_replay_usage` appends the ledger line before `SpendBook.file_replay`. A refusal raised
   after any of them leaves the key priced with no metered line, and every later read of it free. Fixed at link 1
   (the order).
8. `cell_bound` answers a cell's SUM, while a replay files one line per step, each naming its node
   (`emit_replay_usage(node=…)`): on a row with k unread steps, each line at the cell's sum meters k times the most
   the cell could cost. `cell_bound`'s loop computes each node's figure and drops it. Fixed at link 1 (the figure is
   per node).

## The keys
- **L (landing key): moves at every link.**
  - **Link 1** (`ReplayMetered` gains `bound`; at base it holds `replay_id`, `hold_id`, `ledger`, `price`,
    `timestamp`, and no bound): one step.
    - A priced line written before reads `bound` `None` and needs none.
    - An unread line written before never had its bound read. `None` in the new shape says "no bound exists"
      (a node with no figure), so writing `None` would mix two states, and a `0.0` would be an unobserved zero.
    - So the step DROPS each such line and the campaign it names, whole (§ Link 1, The step), by the lead's
      decision and the operator's word of 2026-12-17.
  - **Link 2** (`LLMResponse` gains a field): one step, which clears the reuse caches.
  - **Link 3** (`PipelineData` gains a key): one step. On an L4 outer row it writes `unread_sends: 0` and drops the
    row's floor; every other row is left `None` (§ Link 3, The step).
  - Check at every link: `python scripts/build_specs.py`; name old → new key per link.
- **T (`--digests`): expected unmoved**; re-read them at your base. A moved treatment digest voids every banked L4
  outer cell: name it, old → new, and go on.
- **P (`SERVED_CONTRACT`): expected UNMOVED at every link.** Link 1 needs no served field: r16e2's link 2
  already serves an unread replay as an incurred part at no price, worded `≥` (§ Link 1). The ceiling's count
  serves the bound inside its `billed` part, as it serves every metered replay's price today: r16f's line, never
  built here (decision 2). Run
  `python scripts/build_ts_types.py` at each link and print that it rewrites nothing; a rewrite is regenerated
  (its generated files under `webapp/` included), never hand-merged, and named old → new with the served model
  that moved. **Unmoved at link 3 unless `git grep -l PipelineRecord -- webapp promptpotter/presentation`
  prints** (nothing, read on release/next). A HAND edit under `webapp/` is not yours: stop that link, named.
- **B and the legs, under `gate.py --against <BASE>`:** the three designed reds turn green, one per link.
  `potter/arms-unread` moves at link 1 (its second arm stops on its first unread replay's bound: decisions,
  derived); `capo/dropped-replayed` moves derived at links 2 and 3. **Every other leg: decisions and requests
  expected UNMOVED** (no existing leg replays an unread price under a replay-pricing ceiling, drops a send that
  left, or reads a row banked before); derived files move at link 3 on every leg (each fresh row files
  `unread_sends`).
  - One move is expected and NAMED BEFORE link 3: a leg that replays a row a raise filed (count `None`, § Link 3)
    under a dollar replay-pricing level is refused `no_rate` at that replay from link 3 on. The census prints each
    such leg and replay. A named one moves as named.
  - Name each leg that moves otherwise. Any other moved decision or request on an existing leg stops that link.
- **Named for the operator before it runs (the stub repeats it), in plain words:**
  - *After link 3, cells stored before it:*
    - Every cell stored before the update reads cost unknown when reused, except an L4 outer cell. A stored cell
      never recorded whether one of its requests was dropped and sent again; that was written only in the log of
      the run that paid, and a stored cell does not say which run that was. This follows D3 as he took it ("older
      banked rows replay unread").
    - **The line for him, verbatim (the lead's, 2026-12-17):** "A head-to-head under a dollar cap on search spend
      stops at the first cell measured before this release, since how many times it was resent is not on file;
      `compact-archive reclaim --dataset <d> --apply` clears that dataset's stored cells so the next run measures
      them fresh. Cells measured from this release on carry their count."
    - (`search_incurred` is that cap's meter; the stop is `no_rate`, D5's "refused as a send no rate prices is".)
    - On the desk that is 249,261 of the 249,399 stored cells. The 138 L4 outer cells read 0: they send no request
      of their own that could be dropped. The box is not counted.
    - A comparison with no dollar budget on that meter, or with a cap on the `bill` meter (which counts no reuse),
      reuses them as before.
    - **No walk measures a stored cell again.** A walk reuses a cell by content (`walk.py::WalkState.replay`, "a
      pair is measured once"), and only the noise-floor pass opens with no replay feed (`pass_kinds.py`, `fresh`).
      So a dataset's older cells stay refused until the operator reclaims it (`compact-archive reclaim --dataset
      <d> --apply`, his to ask), which deletes every cell stored for that dataset. Nothing ages it out.
    - Older cells of the other connectors that make their own requests (dspy, harbor, dbllmbench) read unknown
      too: nothing in such a row says which connector wrote it.
    - A cell whose measurement ends in an error it is charged for (a halt, a refused request) records no count of
      dropped requests, before or after the update, so it is refused the same way.
  - *After link 1:*
    - A comparison under a dollar budget counts a reused answer of unknown cost at the most it could have cost.
      It refuses one that nothing bounds (`no_rate`), as it refuses to send one.
    - **The update deletes every campaign, whole, in which a run's record already holds a reused answer of
      unknown cost:** that record named no bound, so its budget's count can never be known, and the campaign's
      other runs would count under a budget that lost it. Deleted with it: every run and fork in it, and the L4
      inner runs they own. **Such an answer reused inside an L4 inner run deletes the outer campaign that ran it,
      whole:** every replay line on the desk's book sits on an inner run's ledger, so that is the case a home is
      likeliest to hold.
    - On the desk that is none: 0 of the 50,680 reused answers on its book were of unknown cost. The box's home is
      not counted. The lander counts it on a copy before its landing (§ Lander's checks 3).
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
- **Run 1 (2026-12-17) ran the base:** the three reds alone, verbatim in its report; r16e2's link 3 turns none.
- **The run-2 revision (2026-12-17), read at BASE and not run:** every def § Link 1-3 cites, and these facts the
  links lean on: `Walk.take` has two callers, both in `turns.py` (`:127`, `:515`); `_catch_up` one
  (`start_catch_ups`, `:695`); `cell_bound` four awaits (`mint.py:418`, `open_cycle.py:60`, `:233`,
  `sample_measurement.py:500`, plus `turns.py:161`); `LLMResponse(` is built in `openai_compat.py::_llm_response`
  alone (`harbor.py:1121` builds harbor's own class); the dropped optimizer send on `capo/dropped-replayed` is resent
  inside one `chat()` (`scripts/offline_run.py::dropped_once`; `openai_compat.py::_admitted_send`'s loop); a
  `WireRecord` key of type `int | None = None` writes `0` (`domain/wire_record.py`: "Where the default is None, a
  zero and an empty container are statements"), so `unread_sends` needs no `BY_HAND`.
- **The revision after the run-2 critique (2026-12-17), read at BASE and on the desk home, nothing run but reads:**
  - **The desk home's count**, landed at L `9943b7c03b521b20`, run from the checkout with the home's path
    for `<home>` (`.venv/bin/python` on Linux):
    `.venv/Scripts/python.exe -I -c "import json,sys,glob,collections as c; r=c.Counter(); u=c.Counter(); [(r.update([l['price']['read']]), l['price']['read']=='unread' and l.get('bound') is None and u.update([l['ledger']])) for b in glob.glob(sys.argv[1]+'/projects/*/money_book.jsonl') for l in map(json.loads, open(b, encoding='utf-8')) if l.get('record_type')=='replay_metered']; print('replay_metered by read', dict(r), '| unread, no bound:', sum(u.values()), 'lines on', len(u), 'ledgers')" <home>`
    It printed `replay_metered by read {'reported': 50680} | unread, no bound: 0 lines on 0 ledgers`: one book,
    0 cycles and 0 campaigns to drop. Every one of the 50,680 lines names an L4 inner tree's cycle ledger
    (`../../.inner/<owner>/<tenant>/campaigns/<c>/cycles/<y>/.runtime/cycle_events.jsonl`). The box is unread.
  - **The desk's cell rows, by what proves a row's count:** run from the checkout with the home's path for
    `<home>`, reading every ledger's `sample_scored`, `backend_warning` and `provider_hold` lines and the
    archive's rows:
    `.venv/Scripts/python.exe -I -c "import json,sys,glob,collections as c; s=c.Counter(); n=c.Counter(); W=c.defaultdict(list); T=c.Counter(); F=c.defaultdict(list); outer=lambda r: 'inner' in (((r.get('pipeline_data') or {}).get('cell_report')) or {}); [(W[f].append((l.get('query') or '')[:80]) if l['record_type']=='backend_warning' else T.update([f]) if l['record_type']=='provider_hold' else F[f].append(l['result'])) for f in glob.glob(sys.argv[1]+'/**/campaigns/*/cycles/*/.runtime/cycle_events.jsonl', recursive=True, include_hidden=True) for l in map(json.loads, open(f, encoding='utf-8')) if l.get('record_type') in ('backend_warning', 'provider_hold') or (l.get('record_type')=='sample_scored' and l.get('result'))]; ok=lambda f, r: not r.get('cached') and f not in T and (r.get('query') or '')[:80] not in W[f]; clear={r.get('answer') for f, rs in F.items() for r in rs if ok(f, r)}; cls=lambda r, fresh: 'proven 0 (L4 outer)' if outer(r) else 'unknown, raise-filed' if r.get('error') else 'unknown, a join could clear' if fresh else 'unknown'; [s.update(['ledger: '+cls(r, ok(f, r))]) for f, rs in F.items() for r in rs]; [(s.update(['archive: '+cls(r, r.get('answer') in clear)]), n.update(((r.get('pipeline_data') or {}).get('step_tokens') or {}).keys())) for g in glob.glob(sys.argv[1]+'/projects/*/measurements/cells/*.jsonl') for r in map(json.loads, open(g, encoding='utf-8'))]; [print(v, k) for k, v in sorted(s.items())]; print(len(F), 'ledgers;', sum(T.values()), 'provider_hold lines on', len(T), ';', sum(map(len, W.values())), 'backend_warning lines on', sum(1 for f in W if W[f]), '| archive rows by step node', dict(n))" <home>`
    - It printed, for the archive (249,399 rows under `measurements/cells/`): 138 proven `0` (L4 outer), 20
      unknown raise-filed, 120,160 unknown in the declined join's class (§ Questions), 129,081 unknown.
    - For the ledgers' `sample_scored` rows (164,721): 136 proven `0`, 120,160 in the declined join's class,
      44,425 unknown.
    - 112 ledgers; 0 `provider_hold` lines; 34 `backend_warning` lines on 24 of them.
    - Archive rows by step node: `llm_only` 249,191, `agent` 50, `l1_critique` 138.
    - **Proven 138, derived 0, still unknown 249,261 (20 raise-filed).** Nothing derives a count. A row's step
      facts (`StepUsage.unreported_attempts`, `left_unreported`) count the backend's own attempts inside a node,
      never our resend of the cell, and a row files no other count. The desk's oldest archive row is from
      2026-12-02, after every resend arm below existed.
  - **What the cell path's caps allow (D5 for a `None` count), each read where it is declared:**
    - `SendBudget.attempts`, drawn as `Connector.cell_attempts` (`connectors/protocol.py:256`, default
      `send_pacing.py::SEND_ATTEMPTS`; harbor's `_CELL_ATTEMPTS` 3), bounds the resends after a 5xx or after a
      transport error once the send left. It has held one value, 5: `MAX_429_ATTEMPTS` 5 from `0074a6cb4`
      (2026-04-27; 5xx and transport resends under it from `6b26a7caa`), `MAX_SEND_ATTEMPTS` 5 at `004cae65e`,
      `SEND_ATTEMPTS` 5 at `67d510db2` (`git log -G "SEND_ATTEMPTS(: int)? = [0-9]"`, and the same for each
      earlier name). The 400 session recovery adds one send outside it (`_resend_wait`, `sends.recovered`): 6.
    - **The throttle arm has no cap.**
      - `_post_once` answers `PROVIDER_THROTTLED` with `_Resend(0.0)`, and `_post_until_answered` sends again
        with no attempt spent ("a 429 spends none", `send_pacing.py:27`). `ProviderHoldRecord.gives_up_at` is a
        clock, never a count.
      - Such a send can close unread, by three defs here: `_post_once` reads `billed(data)` on every reply,
        before that branch (`_reply_data` reads the body's `data` whatever the status: `domain/connector.py::
        data_envelope`); `cell_billing` reads an unreported attempt in its `step_tokens` as
        `ReportedSpend.unread` (`:230`); and `Admission.close` books an unread part on it. That part is the
        reply's own report of an attempt that left with no usage, which `may_have_billed`, read off the status
        alone (`spend_book.py::replied`), cannot see (§ Link 2, a send its status calls unbilled).
      - Read outside this repo, not provable from it: the TermNorm backend answers a step's failure, a 429
        included, with every step's `step_tokens` so far.
    - So by the lead's rule ("If a loop on the path has no cap, those rows have no bound and are refused
      `no_rate`"), a `None` row has no bound. A row names no connector, and a throttle's `provider_hold` names no
      query, so the rule takes every unknown archive row (249,261 on the desk). The 164,585 ledger rows stay
      `None` and no replay reads them (`walk.py::WalkState.replay` reads the archive alone).
    - **The repair ladder's rungs** (`openai_compat.py::_climb_retry_ladder`) sit on a reply's path, never on a
      cell's. Our cell path sends one POST and resends it, and the backend's own attempts are in its node's
      figure (`_attempt_bound` times `spend.attempts`). A reply never holds a `None` count, since link 2's step
      clears the caches. So no rung enters a `None` bound; a rung's place in a known count is row 3 (§ Rows it
      closes).
    - **The in-process re-run (`_in_process_until_admitted`'s `while True` on `CellThrottledError`) has no cap
      either**, but no built-in connector's re-run closes a cell admission unread:
      - harbor, and dbllmbench since `db6024c6f` (2026-12-03), hold their own sends, so there is no cell
        admission;
      - dbllmbench before that (from `5237f9b57`) settled a throttled run on its `step_tokens`, always a mapping.
      - A plugin connector that holds none of its sends and raises `spent=None` could.
      - No desk archive row carries dbllmbench's `query_writer` step: 249,191 rows carry `llm_only`, 50 `agent`
        and 138 `l1_critique`.
  - **What a bound would have charged, had one stood (the lead asked for it plainly):** over the desk book's
    134,721 cell sends with a bound and a reported bill (`backend_cell` holds against their bills), the bound is
    a median $0.021812 against a median bill of $0.0000147. That is 1,482 times at the median, 878 at p10 and
    2,181 at p90; sum over sum it is 1,268. Run with the home's path for `<home>`:
    `.venv/Scripts/python.exe -I -c "import json,sys,glob,statistics as st,collections as c; h={}; b=c.defaultdict(float); u=set(); [(h.__setitem__(l['hold_id'], l['bound']['usd']) if l['record_type']=='hold' and l.get('node')=='backend_cell' and isinstance((l.get('bound') or {}).get('usd'), (int, float)) else (u.add(l['hold_id']) if l['price'].get('usd') is None else b.__setitem__(l['hold_id'], b[l['hold_id']]+l['price']['usd'])) if l['record_type']=='bill' else None) for f in glob.glob(sys.argv[1]+'/projects/*/money_book.jsonl') for l in map(json.loads, open(f, encoding='utf-8'))]; p=[(h[k], b[k]) for k in h if b[k]>0 and k not in u]; r=sorted(x/y for x, y in p); print(len(p), 'cell sends | bound median', round(st.median(x for x, _ in p), 6), '| bill median', round(st.median(y for _, y in p), 7), '| bound/bill median', round(st.median(r)), 'p10', round(r[len(r)//10]), 'p90', round(r[len(r)*9//10]), 'sum/sum', round(sum(x for x, _ in p)/sum(y for _, y in p)))" <home>`
    At the capped arms' 6 sends, a reused older cell would count about $0.13, about 8,900 times its bill, and a
    $2.50 ceiling (the desk campaigns' hold) would admit about 19 of them.
  - **A replay's price lives on the book alone:** its ledger line holds the `ReplayPart` (`replay_id`, `kind`);
    the book's `ReplayMetered` holds `price` and names the ledger relative to the account
    (`ChargeBook.held_on`). It is filed under that ledger and each spawner's above it (`MoneyFold._filings`), and
    a campaign's count sums the ledgers under its directory (`Money.filings_under`).
  - A check-in's reply can replay under `paid_call` (`meters="bill"`) on a draft's ledger
    (`commands/launching.py:456`, `datasets/origin_resolve.py:86`; `task_context.py::run_checkin` reads
    `optimizer_reuse`).
  - **The one wipe a step has:** `_fork_asks_are_starts` → `_wipe_cycles` (tombstones, owned inner trees,
    pointers, a job in flight refused), its `on_top` closure, and `_ForkMend`'s wiped-take half. It wipes cycles.
    No step def deletes an outer campaign (`delete_campaign` runs through live stores, never a `StepTree`: § Link
    1, The step), hence `_wipe_campaigns`.
  - **The desk book's campaign-level holds:** 4 `hold` lines `on: campaign` (`hold_id` the campaign's directory);
    no other line names one as `parent` or `hold_id`. `CampaignStore.delete_campaign` leaves its campaign's on the
    book.
  - **An L4 outer row proves itself:** `domain/l4/proxies.py::inner_facts_of`: "Written by the recursion alone, so
    a row carrying it IS an L4 outer row" (`INNER_FACTS_KEY = "inner"`), and r16e2's step finds one the same way
    (`steps.py::_outer_row_billed`). On an outer row's step, `rate_priced_usd` beside `unreported_attempts` is
    r16e2's floor alone: its floor branch writes that pair, its rebuild (`_rebuilt_steps`) one or the other, and a
    fresh row (`proxies.py::inner_step_tokens`) neither rate.
  - **A replay resolves no key:** `llm_call.py::_Call.client` reads "a replay goes out on no key, so no coupon
    refuses it". `openai_compat.py::_request_params` reads only the spec, the provider, the request and the
    ceiling, and `registry.py::openai_compat_spec(provider)` is keyless.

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
- **Three checks the planner could not close (the lead's, after the planner's census), each with what a miss
  does:**
  1. **A throttled `/matches` reply's `step_tokens`.** Read-only, in the TermNorm-excel repository's source if
     this run can reach it: `backend-api/main.py::http_exception_handler`, the step dispatch in
     `backend-api/api/research_pipeline.py` that raises `HTTPExceptionWithData`, and
     `backend-api/core/llm_providers.py::_left_unreported`. Print whether a 429 carries `data.step_tokens` with an
     `unreported_attempts`, or "unverifiable: not reachable". The refusal of a `None` row rests on the three
     in-repo defs either way, since any backend's reply may carry them. **Stop-if:** one of those defs reads
     otherwise at BASE: `_post_once` does not read a 429's `data`, `cell_billing` sets no `unread` from a step, or
     `Admission.close` adds no unread part for it. Stop link 3, named.
  2. **A mint reusing a wiped campaign's id: closed in the brief (the run-3 critique).**
     `campaign_store.py::CampaignStore.claim_campaign_id` (`:215`) draws again while `bank.deleted(campaign_id)` or
     any charged ledger lies under the campaign's directory. `_wipe_campaigns` files `Subject(<c>)`, and the book
     keeps every other line under `campaigns/<c>/` (the ceiling's `hold` lines included), so a fresh mint never
     repeats a wiped id. Link 1's step home prints that nothing stands under `campaigns/<c>/`. **Stop-if:** that
     def reads otherwise at BASE. Stop link 1, named.
  3. **`provider_hold` per strike.** Read `send_pacing.py`'s backpressure (`throttled`, and where
     `ProviderHoldRecord` is appended). Print whether every throttled send files one on the sending cycle's ledger,
     or only an episode's open and its strikes. **On a miss:** the lander's rarity count (§ Lander's checks 4)
     says throttles are counted by episode, not by send. No stop: nothing the links build reads it.
- For the lander's line to the operator: over the base's leg store, `backend_warning` lines by `kind`
  (`transport_error` with `resending`, `server_error`) and `provider_hold` lines: how rare the loss is that every
  older row is now refused for under a dollar replay-pricing level.
- How r16e2's link 3 landed an L4 outer row banked before it: rebuilt by node from its inner run's ledger where
  that is in the home (a priced row like any other), else ONE step under the row's `terminal_node` holding
  `unreported_attempts: 1` (and the row's old cost as `rate_priced_usd`, a floor served nowhere as a price),
  which replays one UNREAD part: the field and the step, from its report's § For r16c, checked against the step
  in `steps.py`. From link 3 such a row reads unread by its step's half of the one def alone: its `unread_sends`
  is `0`, as an outer row's, and link 3's step drops its floor. That is expected, no stop. A third mark (a field
  or key no def reads) stops link 3, named.
- The two readings of one unread replay, side by side on `potter/arms-unread` at base: its bucket's incurred
  count of parts at no price (r16e2's link 2, by the names its report gives) and what its ceiling's meter
  counted for it.
- For link 1:
  - Per leg, every `replay_metered` line's ledger by shape (a workspace cycle's, an inner tree's cycle's, a
    draft's, one whose campaign no longer stands, or other), and the unread lines among them with the subject
    link 1's step would drop for each (§ Link 1, The step). A shape outside the table stops link 1, named.
  - Per leg, the cycles of each campaign holding an unread line (the step home's source, § Link 1).
  - Whether a committed step home holds an unread line.
  - On `potter/arms-unread`, each replaying walk's per-node figures beside its cell's (`cell_bound`), and the
    first arm's hold bounds by kind (the judge's `bounds`).
- For link 3:
  - Per leg, the cell rows a raise out of `run_query` filed (`measure_sample`'s `except`, `_send_cell`'s
    `_answered_nothing` path) that hold a step and a charged category (`domain/phases.py::ERROR_CATEGORY_INFO`,
    `charged`). From link 3 on they read `unread_sends` `None`, which bounds nothing.
  - Which of those rows a walk replays under a dollar replay-pricing level, each refused `no_rate` from link 3
    (§ The keys, B: the one named move).
  - Per leg, the rows carrying `cell_report["inner"]`, which link 3's step writes `0`, and the floors it drops.
  - The answered rows whose `PipelineData` equals the empty record at BASE (the `== PipelineData()` readers,
    § Link 3).
- `python scripts/offline_run.py --digests` and `python scripts/complexity_ledger.py`'s `package_lines`,
  `test_lines`, `test_facts`.

## Link 1: a replay of unknown price meters at the most its node's caps allow, or is refused `no_rate` (D5; turns `an_unread_replay_meters_at_its_bound`)
**Wrong (at base):** Symptoms 1, 6, 7, 8.
**Owns:** `records/money.py::ReplayMetered`; `money_fold.py::MoneyFold._replayed` and `_cost_of`;
`spend_rollup.py::metered` (module level); `spend_book.py::SpendBook.file_replay`, one `SpendBook` def that holds
the replay refusal, `refuse_unpriced` (the words both raise), and `run_handles.py`'s declaration of
`file_replay`; `telemetry.py::emit_replay_usage`;
`reuse_cache.py::LLMReuseCache.answer`; `openai_compat.py`'s one keyless def answering a request's bound, and its
three callers `_chat`, `_one_attempt` and `_admitted_send`;
`sample_measurement.py::cell_bound` and `emit_replayed_step_tokens`; `walk.py::Walk.take` (and
`WalkState.claim_price` where the order needs it); `turns.py::run_walks`, `_ScoringPhase` (its per-walk record,
`take_head`, `start_catch_ups`) and `_catch_up`; the argument list of `llm_call.py`'s `cache.answer` call;
`judges/call.py::ask` and `_sample`; one step in `steps.py`, the new `_wipe_campaigns`, and the mechanics it shares
with `_wipe_cycles` lifted into named defs both call (§ The step); one step home; the `tests/edges` re-points
(§ Proof).
**The decision:** an unread replay is to a replay-pricing meter what an unread bill is to its hold: counted at its
bound, named unpriced. **The lead's decisions (after run 1, and after the run-2 critique) bind every bullet
below:**
- **The walk owns its own bound.** `run_walks` awaits a point's figure ONCE for each walk and each prior, where it
  awaits `cell_bound` at BASE (`:161`), and keeps each in ONE record on `_ScoringPhase`, by turn index for the walks
  and by prior key for the priors, complete before the phase's first turn: no field is ever unset. `phase.cell` is
  `_dearest` over the kept figures' folds (below), never a second await. `Walk.take` is handed its walk's figures
  at each of its two call sites: `take_head` (the turn's), and `_catch_up`'s `commit`, which `start_catch_ups`
  hands the prior's. A value handed in, never a callable or a flag. `WalkOpening`, `open_walk` and `WalkState`'s
  fields are untouched (their callers include r10e's `bench/node_context.py`); `search_point_scorer.py::reread_cells`
  opens a walk that never takes and holds no figure.
- **The figure is per node** (D5's words: "its node's caps"; Symptom 8). One async def in `sample_measurement.py`
  answers a point's figure by node, the figures `cell_bound`'s loop computes today (`_node_spends`; an LLM node's
  `_attempt_bound` times its `attempts`; a web node's `queries` times `usd_per_query`; a node that cannot spend,
  no spend bound and not an LLM node, at zero; an LLM node with no served bound with no USD), `None` where
  `cell_bound` answers `None` (`holds_own_sends` with no `sent_spend_bound`: an L4 outer cell). The per-node
  record also holds which nodes served a bound. ONE sync def folds them into the cell's and reads that record for
  `cell_bound`'s `served` test (`sample_measurement.py:310`, `if not (served and bounded)`): a cell whose nodes are
  all non-spending is UNBOUNDED, never a zero sum, and zero figures alone cannot say so. `cell_bound` is that fold
  over that await, its signature and return unmoved, so `mint.py`, `open_cycle.py` (r02c's) and `_send_cell` move
  not at all. A step whose node has no figure, or a figure with no USD, is a replay with no priced bound. T and B
  unmoved prove the fold is `cell_bound`'s.
- **No unknown sum enters a meter.**
  - Not yours: `Filed`'s fields and `plus`, `Budget`, `SpendCount`, `SpendBook.count`, `SpendBook._spent` and
    `SpendBook._reading`.
  - A replay whose price is unread meters at its line's bound.
  - One with no priced bound is refused `no_rate` at its own door, before anything is written (below).
  - A line written before this link never read its bound, so link 1's step drops it with the campaign it names,
    whole (The step, below): no such line stands after the landing.
  - A line filed from here on with no USD bound (under no dollar replay-pricing level, which refuses nothing)
    meters no USD. That is r16f's row 1 (§ Rows it closes), never built here.
**The build:**
- `ReplayMetered` gains `bound: Budget | None` (the domain type `Hold.bound` holds; `SendBound.budget` gives it):
  the bound the replay read where its price is unread; `None` where none exists (a priced line needs none; an
  unread line of a node with no figure). `emit_replay_usage` takes it; `SpendBook.file_replay` files it.
- **The step (the lead's decision after the run-2 critique; the operator, 2026-12-17: "its fine if any data is
  gone. we want a clean beautiful codebase").**
  - The rule:
    - Every unread `replay_metered` line on every account's book (`projects/*/money_book.jsonl`) is dropped, and so
      is the subject its `ledger` names (relative to the account, `ChargeBook.held_on`).
    - A priced line stands as it is.
    - The step reads the line's ledger path; never live config.
  - The table, closed (a ledger of any other shape refuses the landing, named, with the line):

    | the line's ledger is | the step drops, beside the line |
    |---|---|
    | a workspace cycle's, on disk or not, whose `campaigns/<c>/` stands (`campaigns/<c>/cycles/<y>/.runtime/cycle_events.jsonl`) | its campaign `<c>`, whole (`_wipe_campaigns`): every cycle and fork in it, the L4 inner trees they own, its directory and manifest. The campaign ceiling's `hold` lines stay on the book, as `delete_campaign` leaves them (row 4, § Rows it closes) |
    | an L4 inner tree's cycle's, on disk or not (`../../.inner/<owner>/<tenant>/campaigns/…`), whose owner's workspace campaign stands | that workspace campaign, the one the tree's owner path starts at (`store/layout.py::inner_tree_owner`, its first hop's campaign), as the row above; its wipe takes the tree |
    | an L4 inner tree's cycle's, where the tree stands but its name spells no owner (`inner_tree_owner` answers `None`) or its owner's campaign stands no more | the tree alone, removed through `_remove_trees`, no tombstone: no workspace holds its owner |
    | a draft's (`drafts/<d>/.runtime/…`: a check-in's reply replayed under `paid_call`, a `bill` book that counts no replay) | the draft, its directory removed through `_remove_trees` (a draft names no cycle) |
    | a ledger whose campaign directory no longer stands, and for which no tree or draft of the rows above stands | nothing more: the line alone |

  - **Why the whole campaign (the lead, after the planner's census).** Dropping a cycle alone leaves its siblings
    counting under the campaign's ceiling, which sums the book lines filed under the campaign's directory, gone
    ledgers included (`Money.filings_under`), and no longer holds the dropped lines: an undercount.
    - The operator's delete verb cannot serve: `campaign_store.py::CampaignStore.delete_campaign` (`:424`) runs
      through live stores (`_release_pointer`, `campaign_cycle_hops`, `_bank` →
      `account_trail.py::bank_before_removal`, which reads each ledger through `LedgerIndex.of(…).view(_Trail)`
      and appends through `CycleEventLog.open_workspace`; then `delete_inner_tree`, `rmtree_robust`). Its one
      maintenance caller, `landing.py::apply_landing` (`:558`), builds `Stores` and calls it under
      `opening.py::destroying` for a torn mint, outside the step walk.
    - A step (`migration.py::Step.translate`, a `Callable[[StepTree], None]`) gets a `StepTree` alone, on data
      not yet at the shape those stores read, and `steps.py` imports nothing from `campaign_store.py`.
  - **`_wipe_campaigns(tree, cycles, campaigns, boxes)`, a new def beside `_wipe_cycles` (no name collides: `git
    grep -n "_wipe_campaigns"` prints nothing at BASE or on release/next).** It is never a flag on `_wipe_cycles`,
    which keeps its signature, its meaning and its writes byte for byte: r14c calls it unedited, and the proof's
    diff on `437e5045` says so. `cycles` is the home's `_MintedCycle` map, as `_wipe_cycles`
    takes it; `campaigns` the workspace campaign directories the table names; `boxes` the box logs. For each
    campaign it wipes, it does what `delete_campaign` does, in a step's terms, the way `_wipe_cycles` already
    banks an inner campaign:
    - every cycle and fork under `campaigns/<c>/cycles/`, read through `_MintedCycle`;
    - ONE tombstone, `Subject(<c>)`, banking every cycle's stops (as `delete_campaign`'s `_bank` over
      `campaign_cycle_hops`), stamped at the latest last ledger line among its cycles (a step has no clock);
    - each L4 inner tree a cycle of it owns: a tombstone per inner campaign (`Subject(…, inside=owner)`), then the
      tree;
    - the active pointer, where it names a cycle of `<c>`: removed (no ancestor survives in a removed campaign);
    - its directory, manifest included, through `_remove_trees`, as `_wipe_cycles` removes a root.
    - It leaves the campaign ceiling's `hold` lines on the account's book (`on: campaign`, `hold_id` the
      campaign's directory; a ceiling's move restates it as another such line, `money_admit.py::reshare`), as
      `delete_campaign` leaves them. Both delete doors then leave the book in one shape, and r16f's row 4 releases
      it at both (the lead's call on the run-3 critique).
  - **The mechanics both defs share, lifted out of `_wipe_cycles` into named defs that both call, so the lander
    keeps one copy when r14c's call composes.** The names are free at BASE and on release/next:
    - `_refuse_jobs_in_flight`: the box-log refusal over the cycles held;
    - `_banked_stops`: the `stops` closure, a cycle's `run_phase` stops;
    - `_inner_tombstones`: the inner trees a cycle owns, as roots, with a tombstone per inner campaign;
    - `_bank_tombstones`: the workspace bank's read, its standing subjects, and the filing of each new tombstone;
      it appends to the caller's `banks`, and every write stays after the loop, as `_wipe_cycles` writes today
      (`StepTree.write` writes at once, so a write inside the loop would leave tombstones behind a later refusal);
    - `_remove_trees`: each root's files through `tree.remove`, then `rmtree_robust` (and the emptied `.inner`
      parent).
    - `_wipe_cycles` calls them in its present order. Its pointer move to the nearest surviving ancestor stays
      its own, since `_wipe_campaigns` removes the pointer.
  - The refusals, each named, before any write:
    - a job in flight on a cycle of the campaign (`_refuse_jobs_in_flight`): a landing waits for a pause, and it
      never kills a run;
    - a parent edge that crosses the campaign's edge, either way, read off `_MintedCycle.parent` (`_parent_ledger`)
      alone, never through `on_top`:
      - a cycle outside it whose parent lies inside it (it would stand on a removed cycle);
      - a cycle inside it whose parent lies outside it, since that parent's `cycle_superseded` take would name a
        removed cycle, and mending it is `_ForkMend`'s, which this step does not call.
      - The census prints, per leg and on the desk home, every parent edge that crosses a campaign. Any such edge
        touching a campaign the step wipes stops link 1, named; the others are printed
        (`CycleMintedRecord.cut_from_another_tree` exists, so an old home may hold one).
  - These defs read raw lines written at the older key. The census prints each key they read, against a ledger and
    a box log written at BASE:
    - `cycle_minted.parent` and `.fork.trigger` (`_parent_ledger`, `_MintedCycle`);
    - `run_phase.state.stop_reason` (`_banked_stops`);
    - the box log's `event`/`job_id`/`workspace`/`hop`.
    - A key BASE does not write stops link 1, named, never a reader of two shapes.
  - The step reads every book first and returns before any ledger read where no unread line stands (the desk
    case), as `_fork_asks_are_starts` returns on `if not old`.
  - Every line and every subject is read before the first write, as `_wipe_cycles` reads, so a refusal removes
    nothing.
  - Its `did` counts:
    - lines dropped, by ledger shape;
    - campaigns wiped, each named with its cycles and their closed rounds. Its spend stands on the book's lines,
      which the step keeps; `_MintedCycle.spent()` reads `spend.spent`, gone from every stop since r16e2's step,
      and is not called;
    - inner trees and drafts dropped; active pointers removed.
  - On the desk home it drops nothing (§ What the planner trialled).
  - It owes a step home (§ Proof), written by the code at the key it leaves:
    - an unread line on a workspace cycle whose campaign also holds a sibling cycle and a fork on top, all
      wiped, with nothing left under `campaigns/<c>/`;
    - where a leg files one, an unread line on an inner tree's cycle.
    - Build it from the leg the census finds holding an unread line on a campaign with more than one cycle. Where
      none does, the home holds `potter/arms-unread`'s replaying arm (capo, one cycle) wiped whole, and the report
      names the sibling-and-fork row unwalked, as it names the inner row where no leg files an inner one.
- **A cell:** `emit_replayed_step_tokens` takes the row's `PipelineData` and the walk's per-node figures (its one
  final signature: link 3 reads `unread_sends` off the row and moves no caller); a step's line that reads `unread`
  carries its node's figure (link 3 multiplies it by the row's count). A replayed cell awaits nothing of its own.
- **A reply:** `openai_compat.py` owns ONE keyless def answering a request's bound unsent: its spec, provider and
  request; what `_chat` reads after its awaited `hold_ceiling` (`:442`) and `_request_params`, `_one_attempt`
  turns into `sent`/`max_tokens` (`:616-625`), and `_admitted_send` into `send_bound` (`:368`). The send path calls
  it too.
  - `LLMReuseCache.answer` takes the request (it holds `provider` already). It awaits that def, the spec read by
    `registry.py::openai_compat_spec`, only where the banked reply's price reads `unread` AND a book files the line
    (`emit_replay_usage` files `ReplayMetered` only under `run_scope().book`), so `test_search_point.py:60`'s
    re-point needs no client.
  - A replay never resolves a key (`llm_call.py::_Call.client`: "a replay goes out on no key, so no coupon refuses
    it").
  - `llm_call.py:293` hands `call.request`. `judges/call.py::ask` (`:19`; its `cache.answer` call at `:41`) builds
    `_request(stage, prompt)` once and hands it to `hash_call`, `answer` and `_sample` (`:99`, which builds it again
    today).
  - No client crosses.
- **The order (Symptom 7): refused before claimed, claimed before filed.** A replay this reading would meter (its
  campaign's first: `telemetry.py::campaign_priced` false) reads the refusal below FIRST; only then
  `claim_campaign_price` (through `WalkState.claim_price`) or `claim_call_price`; only then the ledger line and the
  book line (`emit_replay_usage`). A replay its campaign already priced meters nothing and is refused nothing. A
  refusal leaves no claim, no ledger line, no book line.
- **The refusal (decision 2, "refused `no_rate` where it would be metered"):** ONE `SpendBook` def holds the rule:
  a level whose meter prices replays (`METER_PRICES_REPLAYS[book.meters]`), that binds the kind and holds a USD
  allotment cannot count a replay whose price is unread and whose bound holds no USD (`None` included). It refuses
  in `refuse_unpriced`'s words and category (`NO_RATE`; the words spelled once, raised by both defs). The coupon's
  reserve plays no part (a replay draws no wallet); a bill meter refuses no replay (`refuse_unpriced` as written
  reads neither). It is read at a FRESH replay's door, on `bound_book()` at every level its line would be metered
  on (`_levels`), before the claim; the words name the cell or call and say it was measured before its bill was
  recorded. No other door reads it: no line it would refuse stands on a book after the step.
- **Where it lands:** out of `Walk.take` before the row is taken, as a refused send's `NO_RATE` travels
  (`run_stop.py::budget_cut`, `RUN_STOPS`); out of `answer` in `llm_call.py` as a send's refusal does; in
  `judges/call.py::ask`, the `SendRefusedError` → `CellSendRefusedError` conversion its `send` makes today moves to
  wrap `cache.answer`, so a replay's refusal and a send's convert once. Print the stop the throwaway ends on.
- `MoneyFold._replayed` → `spend_rollup.py::metered`: a replay whose price is unread counts its line's bound USD on
  a meter that prices replays; a priced one counts its price, as today; a bill meter is untouched. A line whose
  bound holds no USD was filed under no dollar replay-pricing level (every one refuses it first) and counts no USD,
  as at BASE: r16f's row 1, named, never built here.
- `MoneyFold._cost_of`: the overshoot compare reads `usd_room` (a float residue is no overshoot).
**Probes:** `git grep -n "0.0 if usd is None" -- promptpotter/domain/spend_rollup.py` before → after (a bill's
unpriced part may still reach it; no unread replay with a USD bound does); `git grep -c "past := max" --
promptpotter/domain/money_fold.py` before → after; `git grep -n "await cell_bound(" -- promptpotter` before →
after: `turns.py` leaves it (it awaits the per-node def, once per point), the other four stay;
`git grep -n "keyed_client\|\.client\b" -- promptpotter/infrastructure/llm/reuse_cache.py` prints nothing after;
`python -X utf8 -m promptpotter land-data --dry-run` on a copy of the step home prints the step's `did`.
**Proof:**
- `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q -k
  an_unread_replay_meters_at_its_bound`: the red line stops printing on `potter/arms-unread`.
- Print its unread `replay_metered` lines, each with its bound and the USD its meter counted.
- The step home is walked by `tests/edges/test_step_homes.py`. Print its `did`: lines dropped by shape, the
  campaign wiped (its sibling cycle and the fork on top included, where the home holds them) and the inner tree
  taken. Print that nothing stands under `campaigns/<c>/` after the walk.
- **`_wipe_cycles` unmoved, read in bytes** (`test_step_homes.py` holds no golden tree). Walk two copies of
  `tests/edges/step_homes/437e5045d3700d5a` as `test_step_homes.py` walks them (`walk_steps(replace(Root.from_env(),
  home=copy), steps_from("437e5045d3700d5a", "03f23c97cd1c9e0c", STEPS))` under the deploy lock), one with BASE's
  `steps.py` and one with link 1's. Its `_fork_asks_are_starts` wipes two forks through `_wipe_cycles`.
  - `diff -r` of the two trees prints nothing.
  - The two `migrated` lines are equal: "… 1 cycle(s) wiped: … class (a) …, 1 cycle(s) wiped: … class (c) …, 2
    tombstone(s) filed …".
- One throwaway (printed, not committed): a cell row with an unread step, replayed under a USD Compare cap on a
  point `cell_bound` answers `None` for, is refused `no_rate` before its row is taken. Print its words and its
  stop. `campaign_priced` reads false for its cell after.
**Stop-if:**
- The cache cannot reach the request without a parameter threaded past its two callers.
- The bound cannot be read without a keyed client (name the line).
- The walk's figures cannot reach `take` but by a callable, a second await, an unset field or a bound computed
  twice (name the def).
- `cell_bound`'s fold over the per-node figures moves a T digest or a leg's decision (print which).
- The refusal or the meter needs a field, type or def of `Filed` changed, or `Budget`, `SpendCount`,
  `SpendBook.count` / `_spent` / `_reading` (print the line).
- The mechanics cannot be lifted out of `_wipe_cycles` without moving a byte the older step writes, or without
  a flag that steers the shared def (name the def).
- A line's ledger is of a shape outside the table (print it).
- A served model must gain a field and a webapp file must change with it.
- An existing leg's decision moves.

## Link 2: a banked reply records its sends that closed unread, and its replay reads unread (D6; turns `a_replay_of_a_dropped_send_reads_unread`)
**Wrong (at base):** Symptoms 2 and 5.
**Owns:** `base.py::LLMResponse`; `openai_compat.py`'s booked accumulator and the defs it rides, the count beside
it through each (`_admitted_send`, `:390`, `:422`; `_one_attempt`, which returns it; `_ParsedReply.booked_usd`;
`_climb_retry_ladder`; `_chat`) and `_llm_response`; `spend_book.py::SendOutcome` (one def) and `Admission.close`;
`harbor.py`'s one read (`:1106`); `reuse_cache.py::LLMReuseCache.answer`; two defs in `telemetry.py` (the pricing
def, the bound's multiplication); one step; one step home.
**The decision:** whether a send closed unread (`closed_unread`: `reported is None and may_have_billed`, or a reply
whose `ReportedSpend.unread` is set) is ONE def, readable both on a closed `Admission` and on a raised send's
`SendOutcome` (`FailedSendError.outcome`): `Admission.close` reads it, and `harbor.py:1106` reads it in place of
`exc.outcome.may_have_billed` alone; link 3 reads it too. The def's home (`SendOutcome`, with `Admission` exposing
its close's) is yours; one spelling of the expression is not. `LLMResponse.unread_sends: int`: how many of the
call's sends closed so; the client counts them beside `booked`, where `_admitted_send`'s loop closes each attempt
(the dropped send on `capo/dropped-replayed` is resent there, inside one `chat()`: `dropped_once`), summed over
`_climb_retry_ladder`'s attempts as `booked` is. A call that raises out of `chat()` banks nothing (`answer`: "a send
that raises keeps and meters nothing"). `admitted()`'s `finally` closes an unclosed admission `UNREAD_SEND`
(`spend_book.py:886`), after its body: a count read inside the `with` misses that close, so it is read where every
attempt's close is explicit. `telemetry.py` owns the one def that prices a replay of a banked answer:
`unread` (`CallPrice(read="unread", usd=None)`) where the answer holds any unread send, else `call_price` as today;
`LLMReuseCache.answer` calls it, and link 3's cell replay calls the same def.
- **The replay's bound (the lead's decision, D5: "the most its node's caps allow").** A replayed reply that reads
  `unread` meters at `(unread_sends + 1) ×` its request's send bound (link 1's one keyless def), where
  `unread_sends` counts the unread sends of every rung its call climbed and the `+1` is the send that answered.
  - The multiplication is ONE def in `telemetry.py`, beside link 2's pricing def. It answers a replay's bound from
    one send's bound and the answer's count: `(count + 1) ×` it, `None` where either is `None`. The product is
    built from the bound's fields, and no `Budget` def moves.
  - `LLMReuseCache.answer` calls it with the keyless def's bound and `LLMResponse.unread_sends`. Link 3's
    `emit_replayed_step_tokens` calls it with a node's figure and the row's `unread_sends`.
  - The keyless def in `openai_compat.py` never knows the count.
  - A reply always has a count: the step clears every older entry.
  - The call's priced repair rungs (`schema_repair_errors`) sit outside the count, and an unread rung is bounded
    at the request's bound: row 3 for r16f (§ Rows it closes), filed by the lead's decision 4, never built here.
- **`closed_unread` replaces, never joins, the reading that stood for it.** The expression `reported is None and
  outcome.may_have_billed` stands once, in `closed_unread`; `close` derives its unknown `booked_usd` from it
  (`cost_usd` stays `None` for such a call: r16's rule, an unknown part makes the sum unknown). No reader infers
  "a send closed unread" from `booked_usd is None` or `cost_usd is None`, which a rate-priced part also gives:
  print `git grep -n "booked_usd\|cost_usd is None\|may_have_billed" -- promptpotter/infrastructure/llm
  promptpotter/connectors` before → after (`openai_compat.py:300`, `:390`, `:422`; `harbor.py:1106` at BASE) and
  place each hit as a SUM, a writer of an outcome, or a read through the one def, or delete it.
- **A send its status calls unbilled (`may_have_billed` False) closes unread only on its own reply's word, and
  the close is not changed (the lead, 2026-12-17, after the planner's census).**
  - Every holder at BASE (`git grep -n may_have_billed -- promptpotter`): `spend_book.py` (the field `:112`;
    `UNREAD_SEND` `:125` and `answered` `:150`, both True; `replied` `:166`, `not refused` from the status; the
    close `:854`/`:859`), `send_failure.py` (`:27` never sent, `:30` an ungenerated request, both False with
    `reported` `None`; `:46`, whether the send left), `backend.py` (`:494`, `:501`, the in-process closes, True)
    and `harbor.py:1106` (a read, link 2's already).
  - Every `ReportedSpend(` at BASE (`git grep -n "ReportedSpend(" -- promptpotter`), four:
    - `spend_book.py:125`, `UNREAD_SEND`: unread, `may_have_billed` True;
    - `spend_book.py:150`, `answered`: one read bill or none, never unread, `may_have_billed` True;
    - `connectors/dspy_module.py:166`: one read bill, never unread;
    - `sample_measurement.py:231`, `cell_billing`: unread where a step's own `unreported_attempts` says an attempt
      inside the backend left and reported nothing.
  - A send that could not have billed (`may_have_billed` False) with no report closes at zero today:
    `Admission.close` books `None` only where `reported is None and outcome.may_have_billed`.
  - So the one close that pairs `may_have_billed` False with an unread part is a cell reply, a throttled one
    included, that reports such an attempt in its own `step_tokens`. Its status says this POST was refused; its
    body says an attempt inside the run may have billed, with no usage. Closing it at zero would write an
    observed unknown as a zero (architecture §0), so `closed_unread` reads it as unread, and the close stands.
    Every other refused send closes at its reported parts, or at zero with none, as today.
  - From link 3 on, that close alone raises a new row's `unread_sends` among refused sends. A 429 whose reply
    reports no such attempt raises none.
  - No edit here, so `--against` moves no leg for it. The census prints, per leg, the closes that pair the two.
    Any other pairing stops link 2, named.
- **The step:** `LLMResponse` is filed in the reuse caches, so L moves. No translator can tell an old entry's
  `None` cost apart, so **the reuse caches are CLEARED by the step** (`optimizer_reuse`, `judge_reuse`: the
  operator's word, D6): it deletes their entries, counts them, and the dry run lists the count. The reuse caches'
  own home (`data_root.py`'s `TypeAdapter(LLMResponse)`) is the one the step clears; any OTHER filed home of an
  `LLMResponse` the census printed is not covered by the operator's word: stop link 2, named.
**Probes:** `git grep -c "unread_sends" -- promptpotter` **nothing → ≥3 files**;
`git grep -n "may_have_billed" -- promptpotter` before → after: after, every hit writes an outcome
(`send_failure.py`, `spend_book.py`'s outcome builders, `backend.py`'s in-process closes) or is the one def; no
read of it stands outside the def.
**Proof:**
- `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q -k
  a_replay_of_a_dropped_send_reads_unread`. The rule goes green on `capo/dropped-replayed` (1 unread of 1 dropped,
  4 priced); the cell's rule stays red.
- The replayed reply's line printed with its bound (2 × its request's send bound).
- How many entries the step home's walk cleared.
**Stop-if:** the rule needs a reading this decision does not give (print its line); a second reader of an old
reuse-cache entry exists; `potter/healed`'s banked `null`-cost replies move a decision.

## Link 3: a banked cell row records its sends that closed unread, and its replay reads unread (D6 for a cell; turns `a_replay_of_a_dropped_cell_reads_unread`)
**Wrong (at base):** Symptoms 3 and 4.
**Owns:** `domain/scoring.py::PipelineData` (and `_PIPELINE`, the infra-key set beside it; `MeasuredCell.replayed`,
`:271`; `_SAYS_EVERYTHING`); `row_diagnostics.py::extract_sample_diagnostics` (its `pd == PipelineData()` read,
`:40`); `backend.py::CellSends`, `_Answered`, `_post_once`, `_post_until_answered`, `run_query` and its one caller
(`sample_measurement.py::_send_cell`; the `tests/edges` callers § Proof names), the in-process pair
(`_in_process_until_admitted`, `_in_process_cell`); `sample_measurement.py::measure_sample` (never its `except`
clauses: r21b's), `cell_billing`, `emit_replayed_step_tokens` (its body: its signature is link 1's) and its one
caller (`walk.py`); one step; one step home.
**The decision (the reply's record, on the row):**
- `PipelineData.unread_sends: int | None`: how many of the cell's sends left and closed with their bill unread
  before the one that answered (link 2's one def). `None` is the class's own word for "a key the record did not
  carry": a row banked before this landing, whose count is UNKNOWN (an L4 outer row apart: § The step). A row whose `run_query` returned writes the
  key, `0` included (as `StepUsage.estimated` is always written): `0` is a reading, and `WireRecord` writes it
  (an `int | None = None` key's `0` is a statement: no `BY_HAND`). **A row a raise filed carries no count**:
  `measure_sample`'s `except` clauses (r21b's) and `_send_cell`'s `_answered_nothing` path (a `FailedSendError`
  read as an answer) never see `run_query`'s count, so their rows read `None`, unknown, never `0`; the census
  prints, per leg, those that hold a step and a charged category (they replay unread from here on, refused under a
  dollar replay-pricing level; r16f's row 2 is their root, filed after r21b). A hole a later
  walk refills is a new measurement: its row counts its own sends; the hole's dropped one stays the `release` on
  the first ledger's book (§ Rows that stay).
- **The empty record.** `MeasuredCell.replayed` and `row_diagnostics.py::extract_sample_diagnostics` read "the row
  carried nothing" as `== PipelineData()`; an answered row that writes `unread_sends: 0` is never equal to it, so
  both would move on an answered row that carried nothing else (a replay's `total_time` `0.0` for `None`;
  diagnostics computed for an empty row). That reading becomes ONE def on `PipelineData`, which both call; the
  census prints how many answered rows per leg it reads empty. A moved replay or diagnostic on an existing leg
  stops link 3.
  `step_tokens` stays the only place a row's token counts live: this is a count of sends, no twin of it. Its
  comment says why it stands beside `StepUsage.unreported_attempts`: one loss counted by who sent. The backend's
  own attempt arrives in the reply, on its step; our resend of the whole cell cannot, and names no step.
- **Who counts:** `CellSends` (one cell's resends, which it already warns) counts each admission of the cell that
  closed unread, a throttled send's included (it can close unread: § What the planner trialled, the caps; its
  `provider_hold` names no query, and no `backend_warning` is filed for it); `_Answered` carries the count out; `run_query` returns it beside `spent`; `measure_sample` files
  it. The in-process path counts the same way over its own re-runs. Never through `CellBilling` (a callable the
  caller would steer the count by) and never as a key smuggled into the reply's `data`.
- **ONE def answers "a step of this row closed unread"**, and nothing reads either field but through it: the
  row's `unread_sends` is not `0` (`None` included: unknown is never read as none) or that step's
  `unreported_attempts` is above `0`. The step half is already a def on `StepUsage` in `domain/spend.py` (r16e's
  link B, decision 6: `TokenAccount.from_step_tokens`, `views/render/sample.py` and `views/measurement_log.py`
  read through it, and are not yours): yours reads the step through that def and never spells
  `unreported_attempts` a second time; `domain/spend.py` is in your file set for that one def if the row's half
  must stand beside it.
  - The row def is read by the replay alone.
  - `sample_measurement.py::cell_billing` reads the STEP half alone, `StepUsage.left_unreported`, for the SEND's
    `ReportedSpend.unread`, replacing its hand spelling (`:230`).
  - Why the send reads no row half: a reply's `PipelineData` (`_reply_spend`, `_SPEND_KEYS`, `:149`/`:155`)
    carries no `unread_sends`, so the row def there would read every send unread. The cell's resends each closed
    their own admission in `_post_once`.
  - No second reading of either field anywhere.
- **The replay:** `emit_replayed_step_tokens` (the row's `PipelineData` and the walk's per-node figures since
  link 1) files **one line per step that is billed or that the def calls unread, as at base** (r16e's base: an
  older L4 outer row with no inner ledger holds one step that bills nothing and replays `unread`; "one line per
  billed step" would un-file it): a step's line reads `unread` (link 2's one pricing def) where the def above says
  so, else as today. So a row whose `unread_sends` is not `0` files as many unread lines as it has such steps (we
  cannot say which step the dropped send reached); the holdout's leg bills one step a cell, and its count of lines
  is checked on that. A row with no step files no replay part, as at base: say how many of the leg's rows are so.
- **Each unread line's bound (the lead's decision, D5: "the most its node's caps allow", for a `None` count too).**
  - Where the row's count is known, the line meters at `(unread_sends + 1) ×` its node's figure, through link 2's
    multiplication def in `telemetry.py`. The node's figure already counts its attempts.
  - Where the count is `None`, no cap bounds it. The budgeted resends allow 6 sends a cell, but the throttle arm
    resends with no cap, and its send can close unread (§ What the planner trialled, the caps). By the lead's
    rule ("If a loop on the path has no cap, those rows have no bound and are refused `no_rate`"), the line has
    no bound. A dollar replay-pricing level refuses it `no_rate` at its door (link 1's refusal); under no such
    level it files with `bound` `None` (r16f's row 1). Nothing multiplies a `None` count: the one def answers
    `None` for it, as it does for a missing figure.
  - Count the cells the census finds warned `resending` more than once.
- **The step:** L moves. A stored row records no sends of its own: its `step_tokens` are the answered send's alone.
  - The dropped sends were warned on the paying cycle's ledger
    (`domain/records/provider.py::BackendWarningRecord`, from `CellSends.warn`) and released on the book. An
    answer carries no filer (`infrastructure/store/CLAUDE.md` § The archive is not scoped by campaign) and
    outlives the campaigns whose ledgers hold them, so no step reads them back onto a row.
  - The row's own step facts (`StepUsage.unreported_attempts`, `left_unreported`) count the backend's attempts
    inside a node and never our resend of the cell, and a row files no other count of its sends. So they prove
    no row's count (on the desk: proven 138, derived 0, unknown 249,261; § What the planner trialled).
  - So a stored row stays `None`, unknown, with ONE exception the row proves itself.
  - **The step's translator, over both homes r16e2's step walks** (archive cells and each ledger's `sample_scored`
    result, as `steps.py::_outer_rows_carry_their_inner_bill` does):
    - **An L4 outer row** (its `pipeline_data.cell_report` holds `"inner"`, read as `steps.py::_INNER_REPORT`,
      r16e2's spelling of `proxies.py::INNER_FACTS_KEY`, never an import of `proxies.py`: a step imports no live
      rule; `proxies.py::inner_facts_of`, "a row carrying it IS an L4 outer row") gets `unread_sends: 0`. Such a cell is
      never admitted as a whole (`backend.py:479-481`, `reserved` for `holds_own_sends`), so no send of ours to
      it could close unread, and a fresh outer row writes `0` by the same count.
    - The step reads the row alone: never live config, never a dataset's connector.
    - **The same walk drops an outer row's floor** (the R16 row "An unknown older row's floor sits in a field
      named for a rate price", which names this chain).
      - The floor is exactly an L4 outer row's step that holds BOTH `rate_priced_usd` and `unreported_attempts`:
        r16e2's floor branch writes that pair (`steps.py::_outer_row_billed`). Its rebuild branch writes one or
        the other, never both (`_rebuilt_steps`: `unreported_attempts` for an unread node, else `rate_priced_usd`
        for a rate-priced one, a measured price that stays). `proxies.py::inner_step_tokens` writes neither rate.
      - On that step alone, `rate_priced_usd` goes.
      - The synthetic step itself stays: it files the older row's one replay part, unread by its
        `unreported_attempts`.
    - Every other row is left as it is (`None`), counted.
  - Its `did` counts, per home, the outer rows written `0`, the floors dropped and the rows left `None`. The dry
    run prints them for the lander (on the desk: 138 outer and 249,261 other archive rows; 136 outer and 164,585
    other ledger `sample_scored` rows).
  - It owes a step home (§ Proof): one outer row with a floor, one outer row rebuilt from its inner ledger (a
    rate-priced step included where a leg files one: it keeps its `rate_priced_usd`), and one plain cell row, at
    the key it leaves.
- `promptpotter/infrastructure/llm/CLAUDE.md`, one rule line: a banked answer, reply or row, records its sends that closed unread; unknown
  replays unread.
**Probes:** `git grep -c "unread_sends" -- promptpotter/domain/scoring.py promptpotter/infrastructure/backend.py`
**nothing → 2 files**; `git grep -n "unreported_attempts\|unread_sends" -- promptpotter` printed before → after:
after, the row's `unread_sends` is READ in the row def alone (`LLMResponse.unread_sends` is link 2's, read by its
pricing def), and `unreported_attempts` in `StepUsage`'s def alone (r16e's; the landing steps' marks are writes).
**Proof:**
- `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q -k
  a_replay_of_a_dropped_cell_reads_unread`. The rule goes green on `capo/dropped-replayed` (1 unread of 1
  dropped, the rest priced).
- Print the first campaign's row for the dropped cell with its `unread_sends: 1` and a sibling's `0`, and its
  replay's line with its bound (2 × its node's figure).
- The step home is walked. Print its `did`.
- One throwaway (printed, not committed): a plain row filed at base, landed, is refused `no_rate` under a USD
  Compare cap and replays `unread` with `bound` `None` under none.
**Stop-if:**
- A cell sent twice reaches the row by a path the census did not print.
- The count cannot leave `backend.py` without a callable or a flag passed down (name the def that would need it).
- A third mark for "banked before" stands beside `unread_sends` and `unreported_attempts` (census).
- A reader of an outer row's `rate_priced_usd` moves a leg or a served value when the floor goes (name it, keep
  the floor, and re-own the row to r16f in the report).
- A served model reads the row's price and a webapp file must change.
- An existing leg's decision or request moves, other than the census's named refusals (§ The keys, B).

## Lander's checks (on the desk; never the runner's)
1. `git diff <BASE> <arc> -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/leg_store.py
   scripts/gatehouse scripts/gate.py` holds only the re-point hunks the commit bodies name.
2. The three rules green at links 1, 2, 3, in that order; no other fact moved.
3. A COPY of each home to be landed (the desk's, and the box's before its own landing), landed by
   `python -X utf8 -m promptpotter land-data --dry-run` at the composed tip. The three steps' `did` lines give:
   - link 1: the unread `replay_metered` lines dropped; the campaigns wiped whole with them, each named; the inner
     trees and drafts dropped; the active pointers removed (the desk read 0 before; the box is unread);
   - link 2: the reuse-cache entries cleared;
   - link 3: the outer rows written `0`, the floors dropped, the rows left `None`.

   Shown to the operator before the real landing. Before that, the one-liner in § What the planner trialled,
   run on a copy of the box's home, prints its count of unread lines.
4. Operator, in § The keys' plain words, before the links land:
   - before link 1, every campaign holding a run whose record holds a reused answer of unknown cost is deleted
     whole (the count from check 3);
   - before link 2, the reuse caches are cleared;
   - before link 3, word for word: "A head-to-head under a dollar cap on search spend stops at the first cell
     measured before this release, since how many times it was resent is not on file; `compact-archive reclaim
     --dataset <d> --apply` clears that dataset's stored cells so the next run measures them fresh. Cells measured
     from this release on carry their count."
     - On the desk that is 249,261 of 249,399 cells; L4 outer cells read 0 dropped requests.
     - Give the census's count of `backend_warning` and `provider_hold` lines (the desk: 34 on 24 of 112 ledgers,
       and none): how rare the loss is that every older cell is now refused for.
   - The same holds for a cell whose measurement ended in a charged error after a dropped request, before or after
     the landing.
5. § R16β in the ledger struck to what stands; `roadmap.md`'s R16β entry marked DONE with what D5 and D6 became,
   the cell half included; the standing `release` line filed under the roadmap item that owns it.
6. Step homes re-homed under the keys release/next then holds: rebuilt by the code at that key, never renamed.
7. Fold r14c's `_dropped` router into r16c's, so one def routes a ledger to what it drops, with the drop policy.
   The two route a ledger by the same shapes and take opposite policies on an inner tree with no standing owner
   (r14c refuses, r16c drops); a step drops what it cannot translate and never holds a landing (the operator,
   2026-12-17), so r16c's policy stands. The report carries this line for the lander, verbatim.

## Report (`report.md`, pushed to `out/r16c-report`, in common.md's form)
**The 400 words:** first line a checklist, each item `run` or `NOT RUN: <why>`: (1) the three designed reds at base
and the link that turned each; (2) the census's prints; (3) link 1's throwaway (the fresh `no_rate` refusal with
its key unclaimed) and its step home's `did` (lines dropped, the campaign and the inner tree wiped); (4) link 2's cleared
count; (5) link 3's two rows, its landed-row throwaway, and its step home's `did` (outer rows `0`, floors dropped,
rows left `None`);
(6) `build_specs.py` / `build_ts_types.py` per link, each key old → new; (7) equals-main at the tip, each moved leg
named; (8) any stopped link and its green prefix. Then per link its commit, +added / −deleted under `promptpotter/`
and in test code (`git diff --shortstat`), `test_lines` and `test_facts` before → after, probes before → after;
`--digests` both sides.
**Appendices (no limit):**
- "Rows closed": the floor row (link 3) and the R16β clause.
- "Lander's lines, verbatim":
  - each ledger strike;
  - the four rows to file for r16f (§ Rows it closes), whole;
  - the `roadmap.md` DONE line;
  - the CHANGELOG lines below.
- "Standing": the `release` line, with the two readings.
- "Symptoms": S1 and S2 (§ Rows it closes) among them.
- Each step's counts.
- The base sha and `git log -1 --format=%cd origin/main`.

## CHANGELOG (the lander files these under `[Unreleased]`; plain words)
- **Fixed: an unknown cost counts against a comparison's budget at the most it could have been, never as zero.**
  A comparison run reusing an answer whose cost was never learned counted it as free. (link 1)
- **Fixed: a reused model reply whose original call may have been billed twice reads as cost unknown.** The cache
  of reused model replies is cleared once by this update. (link 2)
- **Fixed: a reused measurement whose original request was dropped and sent again reads as cost unknown.**
  A head-to-head under a dollar cap on search spend stops at the first cell measured before this release, since
  how many times it was resent is not on file; `compact-archive reclaim --dataset <d> --apply` clears that
  dataset's stored cells so the next run measures them fresh. Cells measured from this release on carry their
  count. L4 self-optimization measurements record none dropped: they make no request of their own that could be
  dropped. (link 3)
- **Changed: a comparison under a dollar budget refuses to reuse an answer whose cost nothing bounds**, as it
  refuses to send one. (link 1)
- **Removed: a campaign in which a run's record holds a reused answer of unknown cost is deleted whole by this
  update**, with every run and fork in it: that record named no bound for the answer, so the campaign's budget
  count could never be known. (link 1)

## Questions for the operator (the runner asks none; the lander carries these)
None the root rule leaves open. Three consequences are named for him before the links land (§ Lander's checks 4):
- campaigns holding a run with a reused answer of unknown cost are deleted whole (none on the desk; the box
  counted first);
- "A head-to-head under a dollar cap on search spend stops at the first cell measured before this release, since
  how many times it was resent is not on file; `compact-archive reclaim --dataset <d> --apply` clears that
  dataset's stored cells so the next run measures them fresh. Cells measured from this release on carry their
  count." (249,261 of the desk's 249,399 cells);
- a cell a charged error ended after a dropped request is refused the same way, now and later (the raise that
  files it carries no count).

Declined by the lead: a join from an archive row to the ledger that paid for it (no resend warned there), which
would clear 120,160 desk cells. The archive is filed by the dataset a row measured, never by the campaign that
paid (`infrastructure/store/CLAUDE.md`).

Settled by the lead (2026-12-17): a refused older cell stops the run (`run_stop.py::budget_cut`), and the line
names the reclaim. No walk measures a stored cell fresh (§ The keys, After link 3).

## Symptoms demand
A smell in a file the link owns is fixed there and named in that link's "smells fixed" bullet; every other is one
line of the report's "Symptoms" appendix (`file:line`, symptom, suspected root), never a ledger row. Placed already:
`spend_rollup.py::metered`'s 0.0 for an unread replay, `turns.py:161`'s dropped per-walk figure, the claim before
the filing, `cell_bound`'s dropped per-node figures, `_cost_of`'s raw compare: link 1. `Admission.close`'s unnamed
unread close and harbor's hand spelling: link 2. `unreported_attempts` unread by a replay, the `== PipelineData()`
reading, the outer row's floor: link 3. `Admission.close`'s `release`: stays (§ Rows that stay). For r16f under
R16, the four rows of § Rows it closes, verbatim in the report, and its Symptoms line S1; S2 is for r14c's
lander, under R14. Row 1 reads
`Budget.plus` at `spend.py:316`, and the bench reserve at `cycle_state.py:1069` is read by `origin.py:144` and
`bench/line.py:731`.
