# r16h: a cell's parts are read once: its replay's bound is its row's, an unread close has one reading, a raise carries its cell's count, a web search is a part, and a banked reply keeps each send's price

## House rules
**Model: Opus. BASE: `<BASE>`** = `origin/release/next` at your claim, after a fresh fetch, which must contain
`df33c3038` (B1: a campaign's evaluator is one map of named parts), with r19e and B2 landed over it (WAITS-ON). Record
the sha and use it everywhere. **No designed red:** every check is green at BASE. Every def, count and line below was
read at **`df33c3038`**, which holds neither B2 nor E1: the def is the cite, a line a hint; recount each at BASE. A B2
or E1 name is its brief's; take the landed one and say so.

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **No new test, no judge hunk.** The proof is the census, each link's probes (throwaways printed, never committed),
   `gate.py --changed`, the step on the committed step homes, and the tip's `--against`. A test pinning a mechanism a
   link replaces goes in that link.
2. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): their lines ride your report, verbatim.
3. `python scripts/gate.py --against <BASE>` takes the revision and builds the base's legs itself: no `/tmp/base`
   worktree and no `/tmp/hb` run, whatever `common.md` § Proof says. `--digests` is
   `python scripts/offline_run.py --digests`, at BASE and at the tip. No xdist, no WSL gate. The co-author line names
   the model you run as.
4. Save often: a `wip:` commit pushed to `wip/r16h` as soon as a link's first edit compiles, and after every edit that does.
5. `scripts/complexity_ledger.py::BASELINE` and every generated file you regenerate by its script on your branch; the
   lander regenerates each after the cherry-pick. A BASELINE raise names its reason in that link's body.
6. **Your fence lifts for link 4's step home alone** (`tests/edges/step_homes/<link 3's L>/`).
7. **`doc-claims` reads red from link 1 on, on one R16 row:** "A cell's replay bound is read beside its row def" cites
   `telemetry.py::replay_bound` (`docs/specs/code-debt-cleanup.md:382`), which link 1 moves and the lander strikes:
   expected, named in link 1's body. No other doc cites it at `df33c3038`. Any other `doc-claims` red is yours to fix
   in your files.
8. **The holdout's one change is written for you and is the lander's:** `briefs/r16h-holdout.patch`
   (`scripts/offline_world.py` +22 / −6, `scripts/offline_run.py` +1). Today the offline world bills a web search on
   a graph that declares none, which breaks the backend contract (`docs/operations/backend-integration.md`:
   `/pipeline` serves `spend_bound` on every node that can bill), and link 3 refuses exactly that.
   - **What the patch does:**
     - The world gains `WEB_SEARCH_NODE`, a promptless `tool` node with `spend_bound {kind: web, queries: 1,
       usd_per_query: 0.01}`. It is declared first on the chain, so `llm_only` stays the last running node, the one
       `scored_node` reads, and no draw's prompt string moves.
     - A new `FakeBackend.searches` flag gates it: the graph declares the node, and each cell states `web_cost`.
       `web_usd` (0.0 is a search that cost nothing) goes on every row, and `-0.5` / NaN on rows 3 and 4 of
       `unmeasured_cost`.
     - The leg harness (`offline_run.py`, beside `web_usd`) sets `searches` on `potter/capped-unmeasured` and
       `potter/web-priced`. `potter/arms-unread` (`asked_arms`) does not search: its rows 3 and 4 bill no web part,
       and `an_unread_replay_meters_at_its_bound` keeps its "one node's bound per kind" join.
   - **Apply it at link 3's start, never before:** `git show origin/brief/wave-5:briefs/r16h-holdout.patch | git apply`.
     First run `python scripts/gate.py --only offline-run` and the journeys on link 2's commit with the patch applied
     and nothing else. Print that run's own move against link 2 (house rule 8's moves, § The keys) before any link 3
     edit. A journey red on the patch alone stops link 3, NOT RUN, named; the journeys are the lead's.
   - Links 1 and 2 are judged on the unpatched world.
   - **Never stage or commit it:** never `git add -A` or `commit -a`. Before every commit, `git diff --cached --stat --
     scripts/offline_world.py scripts/offline_run.py` prints nothing. Your tip is red on the link 3 legs without the
     patch (they refuse the undeclared search); say so in the report. It is the one designed exception to "no
     designed red", and the lander closes it in the landing commit.
   - The patch applies at `df33c3038` (offsets alone), and there after `briefs/b2-holdout.patch` too, which B2's landing
     carries; it was never run.

**NOT LANDED (on `origin/release/next`; otherwise stop, saying which link's mark stands):** `git grep -c "def
replay_bound" origin/release/next -- promptpotter/infrastructure/llm/telemetry.py` prints 1 (link 1); `git grep -c
"unread_sends: int = Field" origin/release/next -- promptpotter/infrastructure/llm/base.py` prints 1 (link 4). Both
print 1 at `df33c3038`.

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16h <BASE>`. If `origin/wip/r16h` exists, continue from it.
Push only `wip/r16h`, `arc/r16h`, `out/r16h-report`.

**WAITS-ON (content checks at `<BASE>`; a false one stops you, NOT RUN):**

| Guard | Check | Must print | At `df33c3038` |
|---|---|---|---|
| B1 is under it | `git merge-base --is-ancestor df33c3038 <BASE> && echo ok` | ok | ok |
| B2 landed: no judge machinery | `git grep -c "judge_readings" <BASE> -- promptpotter/domain/scoring.py` | nothing | 2 |
| B2 landed: the one reply store | `git grep -c "EVALUATOR_REUSE_DIR" <BASE> -- promptpotter/config/paths.py` | a count | nothing |
| your subjects stand | `git grep -c "async def request_bound" <BASE> -- promptpotter/infrastructure/llm/openai_compat.py` | 1 | 1 |

r16j, eva, evd, r18f, r21d2 and r21e are in `df33c3038`; none is a guard.
- **Never beside r16f or r16m** (both edit `spend_book.py`): `git ls-remote origin refs/heads/wip/r16f
  refs/heads/wip/r16m` prints nothing, or each it names has landed.
- **After B2, before the kept seats are bought:** a landing after them that changes what a kept row files states a
  re-seat, and links 2 and 3 change it. Your dispatch says they are not bought. B2 rewrote text you edit; build over it,
  every line below a hint:
  - `measure_sample`'s judge call (`:519`, `:525` at `df33c3038`) is gone, and `walk.py::_acquire` returns facts;
  - `LLMReuseCache` holds one more read, unmetered, for a grade: link 4 leaves it as it is;
  - `JUDGE_REUSE_DIR` is `EVALUATOR_REUSE_DIR` and `Stores.judge_reuse` is `evaluator_reuse`;
  - `judges/call.py` is `scoring/replies.py`.
- **E1 may land before or after you** (§ Overlap: two defs shared).
- **r21d2 is in BASE; build over its text.** What it left in your files:
  - `request_bound(home, …)`, and `LLMReuseCache(…, home=)` kept for that one call: link 4 deletes both;
  - `telemetry.py::_at_our_rate` prices off the bound account's home (`bound_account`), so **run every throwaway under a
    bound account**, as `tests/conftest.py`'s fixture binds one;
  - `hold_ceiling(home, …)`, `_attempt_bound(home, …)`, `BackendClient(…, home=)` and `spend_book.py`'s `bound_ledger`
    calls stand as they are.
- **The operator has not vetoed Decision 4** (a Harbor episode bills every attempt; a veto named in your dispatch):
  vetoed, link 2's Harbor half is NOT RUN and its row stays.
- **BASE is green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:** `landing_key.json`'s `key`, the to-key of `STEPS`' last `Step` (unequal:
  stop), `SERVED_CONTRACT`. Your step's from-key is the tail's to-key you print, whoever wrote it. At `df33c3038` the
  tail is B1's, `b8f6f8fa3949f47b` → `d9489f0fdeae49eb`, and `SERVED_CONTRACT` is `901942347350d8e2`; r19e and B2 move
  them again.

**Every link ends the same way:** its probes printed before → after, `python scripts/gate.py --changed` green (house
rule 7 excepted), `python -X utf8 -m pytest tests/journeys -q` green, one commit whose subject names `r16h link N` and
whose body keeps common.md's form and names `<BASE>`, then `git push origin HEAD:refs/heads/wip/r16h`. **No paid
call.**

## ROOT, and what is decided
**R16 · One book; a hold is what the node's declared caps can spend; a door reads money once**
(`docs/specs/code-debt-cleanup.md` § R16). This chain's part: **a cell's parts are read once.** Every part a cell's
sends billed or closed unread is read at one door and carried whole to its row, its raise and its replay; a replay
meters each part at its own price or its own bound.

**Decided (build it, never reopen it; where the code contradicted an earlier line, the refresh is named):**
- **The replay's bound is the row's** (link 1). `telemetry.py::replay_bound` moves to `domain/spend.py` unchanged
  (both doors read it: a row's and a banked reply's); the method `PipelineData.replay_bound(send: Budget | None) ->
  Budget | None` is the row's reading of it (a method: no field, no wire key); `sample_measurement.py::
  emit_replayed_step_tokens` reads `pipeline.replay_bound(figure.budget)` and names no `unread_sends`.
- **An unread close has one reading** (link 2): `PipelineData.step_closed_unread` over `StepUsage.left_unreported`.
  - A step whose said cost reads as none (below zero, not finite: `telemetry.py::_measured`) is one unreported
    attempt at the reply's read door (`sample_measurement.py::_reported_usage`): `unreported_attempts` counts it,
    and `cost_usd` keeps the said figure so `call_price` still stamps it `said`. `call_price` is unchanged.
  - **Harbor:** `_AgentModel` counts each agent send that closed unread: its `call`'s `FailedSendError` with
    `outcome.closed_unread` (where it sets `_cost = None`), and each send a reply it read banked as closed unread
    (`reply.unread_sends`, which makes `reply.cost_usd` `None`; link 4 reads that count off the reply's sends).
    - **The third place counts too** (the lead): `call`'s `except Exception` (`:1111-1115`), where it sets `_cost =
      None` for a fault that is no `UngeneratedRequestError`, counts one more send closed unread. Each of the three
      places counts its own raise or reply, so no send is counted twice.

    `_step_tokens` files the count as the step's `unreported_attempts`, its rate price over the sends that were read
    alone. (Refreshed: the method is `call`, not `chat`; the reply's count is the second place `_cost` turns `None`.)
- **An episode's every attempt is its bill** (link 2, architecture §0: every number is what was billed). The halt
  `_AgentModel.call` stops on is returned by `_AgentModel.failure` as the attempt's failure (`ErrorCategory.HALTED`,
  its message as `call` words it), never raised there; `_run_episode` raises every episode's end through
  `shared/errors.py::cell_failure` with `_sum_spend(attempts)`, its attempt's included, and `cell_failure` maps
  `HALTED` to `CellHaltedError`. A halt's raise keeps `call`'s words, never the "measured the infrastructure" text
  `_run_episode` gives an infrastructure fault. A `SendRefusedError` `failure` re-raises stands (a run's end, no
  cell's).
  - `harbor.py::_sum_spend` folds each attempt's `unreported_attempts` too (a sum, as its tokens), so the count
    `_step_tokens` files per attempt reaches the episode's bill.
  - The halt `call` builds (`:1094-1099`) drops its `spent=_sum_spend(…)`: once `failure` returns it, no one reads
    it, and `_run_episode` files the episode's. Pass the empty `spent` its class asks.
- **A raise carries its cell's count** (link 3): the count of a cell's sends that closed unread lives at its door
  (`infrastructure/backend.py::UnreadSends`, counted in the remote and the in-process cell paths); a raise leaving
  `BackendClient.run_query` carries it as a field the door sets once. Two classes leave that door, so both carry it:
  `infrastructure/llm/send_failure.py::FailedSendError` (the remote path's raises in `run_query`, `_post_once`,
  `_wait_out_outage`) and `shared/errors.py::CellUnscoreableError` (`_resend_wait`'s `cell_failure`, and
  `_in_process_cell`'s re-raise). `sample_measurement.py::_failed_row` files it as the row's `unread_sends`, and
  `_send_cell` reads the same field where it reads a refusal as the answer (`_answered_nothing`), where BASE files
  `None` ("its count left with the raise"). The binding follows (the lead): `cell_bindings.py`'s `unread_sends` row
  takes `on_error=True` (`:132`), so an errored cell reads the count its row files. Never a ContextVar or a module global. A raise no door counted (any
  exception but those two classes) files `None`: `_failed_row` cannot tell where it rose. (Refreshed:
  `FailedSendError` is not in `shared/errors.py`, and `_send_cell` is the raise's second reader.)
- **A web search is a part its replay meters** (link 3; **Decision 2: yes, as recommended**, decided by the lead
  under the repo's honest-traces rule: a part a cell billed is a part its replay meters). Where the pipeline
  declares a web-search node, `cell_billing` reads `web_cost.usd` once and files the search as a step of the row,
  `step_tokens[<the WebSpendBound node>]`, by one reading of three cases:
  - **A finite cost ≥ 0:** `StepUsage(cost_usd=usd)`. `_step_parts` bills it and `emit_replayed_step_tokens`
    meters it as any step.
    - **The cell's `cost` channel now holds the search:** `fitness_fold.py::_step_cost` sums the row's steps, so a part
      that reads `cost` (`defaults.yaml`'s `mean_cost` is one) and `measured_cell_price` read what the cell billed. At
      BASE both leave the search out.
    - **A zero is filed on the row and moves no book or replay line:** `_billed_steps` (`sample_measurement.py:170`)
      drops a step with no tokens and a falsy cost, and its replay reads it as read.
  - **(b) A cost that reads as none** (below zero, not finite: `_measured`), **decided by the lead**, link 2's
    rule: `StepUsage(cost_usd=<as said>, unreported_attempts=1)`, through the one reading link 2 lands, never a
    second spelling. The close reads it unread and holds the node's web bound; its replay meters that bound.
    - A step with an unreported attempt and no tokens is `StepUsage.reported_no_count`, so on such a cell the bindings
      `cost`, `tokens`, `input_tokens` and `output_tokens` are absent (`fitness_fold.py::_step_cost`,
      `TokenAccount.from_step_tokens`), though a search has no tokens: accepted by the lead. It happens only where a
      backend states an impossible cost, and the way out needs a `StepUsage` field, which moves the archive's rows.
  - **An absent cost means no search ran,** and it costs nothing (**decided by the lead**). That covers no
    `web_cost`, `{}`, and a `web_cost` with no `usd`. Such a cell files no search step, books nothing, and its replay
    meters nothing.
    - This is the contract's own reading ("an attempt no report names costs nothing"). TermNorm sends `web_cost: {}`
      exactly where its search step never ran (a cache hit, a fuzzy short-circuit), so its stop timing and bill stay
      as today.
    - A row filed before r16h replays as BASE does.
  - **Link 3 states this in the contract,** in `docs/operations/backend-integration.md` § What a backend owes a
    campaign under a spend ceiling, beside "Search spend is reported in dollars". `{}` or no `web_cost` means no
    search ran and costs nothing; a search that ran states `usd`, even `0`.
  - **(a) A web cost on a pipeline that declares no web-search node stops the run** as a backend-contract breach
    (`docs/operations/backend-integration.md`: `/pipeline` serves `spend_bound` on every node that can bill),
    **decided by the lead**. It would repeat on every cell, and each spends a search no hold bounded, so it is
    a stop, never a row.
    - **The trigger:** any stated `usd` other than exactly `0.0`. `web_cost` absent, `{}` or `{"usd": 0.0}` books
      nothing and refuses nothing.
    - The fallback name `"web_search"` goes, so `cell_billing` keeps one branch.
    - **The money is booked first** (architecture §0): `backend.py` calls `billed` before `admission.close` on both
      admitted paths, so `cell_billing` never raises. It books the search as said, `Billed(TokenAccount(), <as
      said>, node=None)`, and `ReportedSpend.unread` where the figure is not `_measured`, as (b) keeps a said figure.
    - **The breach is read once,** in `cell_billing`, and rides its second value. `CellBilling[S]`'s `S` becomes a
      `sample_measurement.py`-local pair, the row's `PipelineData` and the undeclared web cost as said (`None` where
      none). `_send_cell` reads the pair and raises `shared/errors.py::BackendAnswerError` (code
      `"pipeline_config_invalid"`, details naming the said `web_cost` and that the graph declares no web node).
      `measure_sample` re-raises that class beside `SendRefusedError`, so the run ends on the existing stop
      `BACKEND_ANSWER_REFUSED` (`domain/phases.py::REFUSAL_STOPS`). No new enum, no served key.
    - Never a second parse of the reply, never a raise inside `billed`, never a `PipelineData` field, no hunk in
      `backend.py` or `spend_book.py` for it.
    - **Census 2 confirms no cell path raises `BackendAnswerError` into `measure_sample` at BASE.** One that does
      would turn a row into a stop: stop link 3, named.
    - `tests/edges/dspy_child.py:224-225` unpacks `run_query`'s `spent` and re-points to the pair's row, a named
      setup rewire.
- **A banked reply keeps each send's read price** (link 4).
  - **The entry:** one `FrozenModel` in `spend_book.py`, `BankedSend`, with `usd: float | None`, `closed_unread:
    bool` and `bound: Budget | None`. It is a model, never a NamedTuple: pydantic files a NamedTuple as a positional
    array, which `data-root.generated.json` would then hash. `base.py` already imports from `spend_book.py`.
    - `usd` is the send's reported cost, as `Booked.usd` reads it today (`CallPrice.cost_usd`: what its reply said
      it billed, `None` where it said nothing).
    - `closed_unread` is `SendOutcome.closed_unread`, where BASE books `Booked(None, 1)`.
    - `bound` is the send's own worst case, the one `admitted` is handed: `.budget` of the `SendBound`
      `_one_attempt` builds with `_sent_bound`, which is what `request_bound` computes at BASE. Never
      `SpendBook.expected`'s, a mean under overshoot.
  - **`Booked` keeps a tuple of entries.** `Booked.usd` and `Booked.unread_sends` become readings over them, so
    `backend.py::UnreadSends.closed` reads unchanged. `Admission.__init__` keeps that bound and `close` files the
    entry.
  - **`LLMResponse.sends: tuple[BankedSend, ...]`** replaces the `cost_usd` and `unread_sends` fields. Both stay as
    properties over the entries (`cost_usd` their `usd_sum`, `unread_sends` the count closed unread), so
    `harbor.py`'s reads (`reply.cost_usd`, and link 2's `reply.unread_sends`) hold.
  - **A sum of bounds is per axis,** with `domain/spend.py::usd_sum` and `parts_sum`, never `Budget.plus`, which
    raises on `usd=None` (r16f's row). One unknown bound makes the sum unknown, refused under a dollar cap.
  - **How `reuse_cache.py::LLMReuseCache.answer` replays a reply:**
    - None of its sends closed unread: one line, as BASE (`call_price` over its usage and its sends' reported
      sum).
    - Some sends read, some closed unread, and the read sends' line priced: that priced line over its usage at the
      read sends' reported sum, plus one `ReplayMetered` read `unread`, with no tokens, bounded at the unread sends'
      bounds summed. This mirrors `Admission.close`, which files a send's priced parts beside one unread part
      (`_unread`).
    - Every send closed unread, or the read sends' line reads unread under `call_price` (no rate prices it): one
      unread line over its usage at all its sends' bounds summed. One reply never files two unread lines, since
      `_dropped_replays_read_unread` counts lines against drops.
    - `telemetry.py::replay_price` is unchanged: the cache calls it twice, `unread=False` for the read line and
      `unread=True` for the unread one.
  - **No second count beside the entries.** `openai_compat.py::request_bound` loses its one caller and is deleted,
    with `reuse_cache.py`'s imports of it and of `openai_compat_spec`, and any import only it read. `LLMReuseCache` holds
    `_home` only so `request_bound(home, …)` can read it. Link 4 deletes that field and the argument at its four
    construction sites (`infrastructure/store/stores.py:145-146`, the optimizer's cache and the grader's;
    `tests/edges/test_campaign_config.py:26`; `tests/edges/test_search_point.py:56`), so no field is left without a
    reader. If B2's unmetered read took a reader of `_home`, stop link 4 and name it.
  (Refreshed, new design against two contradictions in the code. One: the planner's "one `ReplayMetered` per
  reply, its price the read sum, its bound the unread bounds" cannot be one line: `CallPrice._read_as_said` refuses an
  unread price naming USD, and filed priced, the dropped-send reply leaves no unread line, so
  `tests/journeys/served_leg.py::a_replay_of_a_dropped_send_reads_unread` reads 0 unread against 1 dropped. Two:
  `Booked.usd` sums reported costs alone (`CallPrice.cost_usd`), so a send our rate priced books `None`, which
  "`None` unread" would replay as unread.)
- **Data (operator: "its fine if any data is gone"; the split below decided by the lead):** link 4's step drops only
  from `optimizer_reuse`, and keeps every `evaluator_reuse` entry. Once B2 has landed a grade sends nothing and reads
  `evaluator_reuse` alone, so a reply dropped there would leave a closed round's part absent and its resume would raise
  `ResumeDivergenceError`.
  - **Translated in both:** a banked reply whose `unread_sends` is 0 and whose `cost_usd` is a number becomes `sends:
    [{usd: <cost_usd>, closed_unread: false, bound: null}]`.
  - **Every other `evaluator_reuse` entry is kept, its unknowns said:** one `{usd: null, closed_unread: true, bound:
    null}` per unread send, then `{usd: <cost_usd, null where it is null>, closed_unread: false, bound: null}` for the
    send that answered. Counted in its `did` as kept with an unknown.
    - Its price: under a dollar cap, a metered replay of an entry with an unread send, or with no cost on a model no
      rate prices, is refused `no_rate` (`spend_book.py::refuse_unbounded_replay`). A grade's own unmetered read is
      never refused.
  - **Dropped from `optimizer_reuse` alone, each count in its `did`:**
    - every banked reply with `unread_sends > 0`: it never kept which send priced what;
    - every banked reply whose `cost_usd` is null. Without an import the step cannot ask whether a rate prices its
      model, and with no bound one no rate prices would stop every resume on `NO_RATE`
      (`refuse_unbounded_replay`, since `LLMReuseCache._replay` reads the entry before any send).
  - A resume re-asks each dropped proposer's reply live, at that send's price.
  - Frozen literals, no import line (`steps.py`'s docstring). It walks the two reuse caches as
    `steps.py::_reuse_caches_cleared` does: `_archived(tree, f"{cache}/*.json")`. `_REUSE_CACHES` stays the older
    step's literal (`"judge_reuse"`): spell your own pair, `"optimizer_reuse"` and `"evaluator_reuse"`, as B2 left them.
    (Struck: "names `steps.py` already imports". r18f left it no place constant of today's.)

**ROWS IT CLOSES** (§ R16 at `df33c3038`, all six open; 18 rows stand there (19 bullets, `:278` a pointer to `:297`), 16
once B2 has struck its two, 10 after you; the strike is the lander's, from your report):
- **"A cell's replay bound is read beside its row def"** (`:381`; link 1). Re-test: link 1's probes, and `git grep -c
  "def replay_bound" -- promptpotter/domain/spend.py promptpotter/domain/scoring.py` prints 1 in each.
- **"A send that closed unread has two more spellings"** (`:375`; link 2). Re-test: link 2's probes 1 and 2. The
  strike quotes probe 2, not the row's words. The row says a Harbor unread send "counts in `unread_sends`"; link 2
  files it in the step's `unreported_attempts`, which is right, because an agent send is inside the node.
- **"A failed Harbor episode bills its last attempt alone"** (`:265`; link 2). Re-test: link 2's probe 3.
- **"A cell row a raise filed carries no count of its unread sends"** (`:362`; link 3). Re-test: link 3's probe 1.
- **"A web search bills and replays no part"** (`:371`; link 3). Re-test: link 3's probes 2-5, and `git grep -c
  '"web_search"' -- promptpotter/application/scoring/sample_measurement.py` 1 → nothing.
- **"An unread reply's replay drops a priced rung's price and bounds an unread rung below its own"** (`:366`;
  link 4). Re-test: link 4's probe 2.

Not yours, though their rows sit in § R16: the judge-send row and the `_ScoringPhase.wait` stall row (B2's), and every
other row (r16f, r16m, or standing by design).

## File set (every file the chain may edit; any other is a cut)
- **Link 1:** `infrastructure/llm/telemetry.py` (`replay_bound` out), `domain/spend.py` (`replay_bound` in),
  `domain/scoring.py` (the method `PipelineData.replay_bound`; its `domain.spend` import line),
  `application/scoring/sample_measurement.py` (`emit_replayed_step_tokens`; its `telemetry` import),
  `infrastructure/llm/reuse_cache.py` (its import line alone).
- **Link 2:** `connectors/harbor.py` (`_AgentModel.call`, `.failure`, `_step_tokens`, `_sum_spend`, `_run_episode`,
  `_attempt`, `_Ran`), `shared/errors.py` (`cell_failure`), `sample_measurement.py` (`_reported_usage`).
- **Link 3:**
  - `infrastructure/backend.py`: `UnreadSends`, and the two cell paths' raise in `run_query`, `_post_once`,
    `_resend_wait`, `_wait_out_outage` and `_in_process_cell`.
  - `infrastructure/llm/send_failure.py`: `FailedSendError`'s field.
  - `shared/errors.py`: `CellUnscoreableError`'s field.
  - `sample_measurement.py`: `_failed_row`; `_send_cell` and its docstring; `cell_billing` and its local pair;
    `emit_replayed_step_tokens`; `measure_sample`'s re-raise tuple.
  - `domain/scoring.py`: the `PipelineData.unread_sends` comment at `:143-145`, which says a raise files `None`.
  - `domain/cell_bindings.py`: the `unread_sends` row's `on_error=True` (`:132`), nothing else.
  - `docs/operations/backend-integration.md`: the `web_cost` contract line (an absent cost is no search).
  - `tests/edges/dspy_child.py:224-225`: the pair's row, a named rewire.
- **Link 4:**
  - `spend_book.py`: `BankedSend` (new); `Booked`; `Admission.__init__` and `Admission.close`.
  - `infrastructure/llm/openai_compat.py`: `_llm_response`; `_ParsedReply` where it holds `Booked`; `request_bound`
    and its import deleted.
  - `infrastructure/llm/base.py`: `LLMResponse`.
  - `reuse_cache.py`: `LLMReuseCache.answer`, its imports, and `LLMReuseCache._home`, deleted.
  - `infrastructure/store/stores.py:145-146`: the two `LLMReuseCache(…)` construction sites lose that home;
    `tests/edges/test_campaign_config.py:26` and `tests/edges/test_search_point.py:56` lose it too, a named rewire.
  - `infrastructure/llm/CLAUDE.md` line 9, "A banked answer, reply or row, records its sends that closed unread",
    which names `LLMResponse.unread_sends` and `(count + 1) ×`.
  - `application/maintenance/steps.py`: one step at the tail and its translator.
  - Its step home.
  - No `telemetry.py` edit: `replay_price` is called twice, unchanged.
- **Read, unchanged at link 4 by design:** `backend.py::UnreadSends.closed` (`admission.booked.unread_sends`),
  `harbor.py`'s `reply.cost_usd` (`:1118`, `:1132`) and link 2's `reply.unread_sends` (both `LLMResponse` properties
  at link 4).
- **Docs:** `git grep -n "request_bound\|LLMResponse.unread_sends\|Booked" <BASE> -- docs '*.md'` holds, outside
  `CHANGELOG.md`, `infrastructure/llm/CLAUDE.md:9` alone at `df33c3038` (link 4's); any other hit at BASE is link 4's
  to re-word.
- **Outside `promptpotter/`:** link 4, `tests/edges/test_search_point.py:53` (`LLMResponse(content="{}", model="m",
  unread_sends=0)`: a banked reply built with its sends), a setup rewire named in the body. `PipelineData(unread_sends=…)`
  in `tests/edges/test_call_cost.py:114` stays (the row's field is kept); `dspy_child.py:225` is link 3's rewire;
  `tests/rules/test_telemetry.py:20` calls `call_price` (unchanged). No `scripts/` file holds a name a link moves;
  re-grep at BASE (census 1).
- **Read, never edited:** `scripts/offline_world.py` (`FakeBackend`'s cell reply: a step's negative cost at `:1006`,
  a web search's `-0.5` and NaN at `:1013`) and the rest of the judge; `tests/journeys/served_leg.py`;
  `llm_call.py`, `scoring/replies.py` (B2's), `node_context.py`, `domain/records/money.py` (`CallPrice`, `ReplayMetered`).
- **ORDER:** after B1, r19e and B2; beside E2 (§ Overlap); before r16f and r16m; before the kept seats are bought.

**THE BAR:** readability first; every decision is made above. Where the tree contradicts one, stop that link on the
green prefix and say which, never redesign.

## Symptoms at BASE (each fixed in the link named)
1. `emit_replayed_step_tokens` reads `pipeline.unread_sends` beside the row def (`sample_measurement.py:216`), since
   `replay_bound` sits in `telemetry.py` (link 1).
2. `call_price` prices a said cost that reads as none with `left_unreported` False, so a replay of its row reads it
   priced (`offline_world.py:1006`'s host) (link 2).
3. `harbor.py::_step_tokens` rate-prices an agent episode with a send that closed unread and counts none in
   `unreported_attempts` (`_AgentModel.call`: `_cost = None` at `:1108-1109` and `:1113-1114`; a reply's `None` cost at `:1118`)
   (link 2).
4. `_AgentModel.failure` raises the halt `call` built (`:1152-1153`), carrying that attempt's spend alone, past
   `_run_episode`'s fold of earlier attempts (its `except Exception` hands a `CellHaltedError` to `_harness_fault`,
   which passes it through); `cell_failure` has no `HALTED` case (link 2).
5. `_failed_row` files a raised cell's row with `unread_sends` absent, and `_send_cell` files `None` where it reads
   a refusal as the answer (`:600-603`) (link 3).
6. `cell_billing` bills a web search as a part (`Billed(TokenAccount(), usd, node=searched)`, `:246-253`) the row
   never files, so its replay meters none. It names an undeclared search `"web_search"`, bills a `-0.5` or NaN cost
   as said (it tests the figure only for truth) (link 3).
7. `Booked` sums a call's sends into one reported figure and one count, so `LLMReuseCache.answer` replays a reply
   with one unread rung wholly unread and bounds it at `(count + 1) ×` the request's own bound
   (`reuse_cache.py:175-179`, `request_bound`) (link 4).

## The keys
- **L:** unmoved at links 1-3 (`StepUsage`, `PipelineData` and the row keep their fields: a method is no field);
  **moves at link 4** (the reuse caches' banked `LLMResponse`, a kind `data-root.generated.json` holds), one step.
  Check each link with `python scripts/build_specs.py`; another row moving stops that link. **Any link that needs a
  `PipelineData` or `StepUsage` field stops** (it would move the archive's stored rows. Struck: "`archive cold` hashes
  `PIPELINE_ROW` whole"; it hashes the moved keys alone since r18f, `measurement_archive.py::_MOVED_HINTS`).
- **P, T, served contract unmoved** (`LLMResponse` and `PipelineData` are served nowhere; `hash_call` reads no
  price): print `python scripts/build_ts_types.py` rewriting nothing and `--digests` line-equal (from link 3 on,
  against the patch-only run of house rule 8). **B:** a replay
  under a dollar cap meters what it did not; name each leg whose decisions move, expected only where census 3 says so.
- **The legs under `--against <BASE>`:** decisions and requests UNMOVED but these, each named with its leg:
  - link 2, the two legs whose world sets `unmeasured_cost` (`offline_run.py`: rows 0 and 2 of
    `offline_world.py:1006` say `cost_usd: -0.5`), each with raw `unreported_attempts: 1` on those steps:
    - `potter/capped-unmeasured` (`--unmeasured-cost`, host listed): BASE prices those steps at our rate; link 2
      reads them unreported, so their live close books an unread part beside the step's and keeps the cell's hold at
      its bound (`Admission.close`), and their replays read unread at their bound: its decisions may move (census 3
      says how);
    - `potter/arms-unread` (`--arms-unread`, `asked_arms(unread=True)`, its host unlisted): those steps' price
      already reads unread at BASE (no rate prices them), so their replays read as before; but `cell_billing`'s
      close flag reads `left_unreported` (False at BASE), so its live close moves as `capped-unmeasured`'s does and
      its decisions may move (census 3 says how). `an_unread_replay_meters_at_its_bound` must stay green (it reads
      the first arm's holds, which link 2 keeps at their bound); red stops link 2;
    - untouched by link 2: row 1 (`rate_priced_usd: -0.5`, no `cost_usd`), since `sample_measurement.py::
      _at_our_rate` overwrites a backend's rate with ours before any price is read;
  - **the holdout patch alone** (house rule 8; printed against link 2 before any link 3 edit), on the two legs that
    now search:
    - `potter/capped-unmeasured` and `potter/web-priced` serve a second chain node. Their chain identity (`sp_hash`,
      `is_single_node`), each cell's `node_config` (requests), and each cell's hold (plus the web bound, `$0.01`, via
      `node_figures`) move.
    - `capped-unmeasured`'s decisions may move: its lowered cap is `counted + (out + 2) × cell_usd`
      (`offline_run.py::capping`, `:1261`), and each hold is now $0.01 larger, so its stop may come earlier. Print the move.
    - `capped-unmeasured`'s rows 0, 1, 2 and 5 now state `web_cost` `0.0`.
    - `potter/arms-unread` stops billing rows 3 and 4's web part.

    Any other leg moving on the patch alone stops link 3.
  - **link 3 over the patched world:**
    - **(b) on `potter/capped-unmeasured`:** rows 3 and 4 (`draw % 6`, about a third of its cells) file their search
      step with `unreported_attempts: 1`. Its close reads unread and keeps the hold at its bound, and its replay
      meters the web bound: its decisions may move (census 3).
      - Rows 3 and 4 bind no `cost` and no token count (accepted, § Decided): `mean_cost` and `mean_tokens` read fewer
        rows. A served level alone may move by it; a part a role reads that goes absent stops link 3.
      - `a_cost_no_bill_can_be_is_kept_unread` keeps its "web said -0.5" / "web said nan" rows: the search is the
        send's second part, said as said, and read unread.
    - **The declared half on both searching legs:**
      - Every `potter/web-priced` cell files a search step at `WEB_USD`, which its replay meters, and its `cost`
        reads that much more: `mean_cost` and every figure folded from it move, derived.
      - `capped-unmeasured`'s rows 0, 1, 2 and 5 file a `0.0` step, which moves no book or replay line.
      - `a_sends_parts_are_each_its_bill` and `a_send_never_bills_past_its_hold` stay green.
    - **(a) reaches no leg:** the patched world never bills an undeclared search. Its proof is probe 4 alone. Probe
      5 shows an absent cost unmoved.
    - **A raised cell row:** raw `unread_sends` (census 3).
  - link 4: the `dropped-replayed` leg (`offline_run.py::run_dropped_replayed`: its first optimizer send dropped, so
    the reply it fed banks one unread send beside a priced one) files a priced replay line beside the unread one (raw,
    derived spend); any other leg replaying a reply with an unread send (census 3).
  - Journeys that read these and stay green: `served_leg.py::a_replay_of_a_dropped_send_reads_unread` counts unread
    replay lines (one per reply holding a dropped send) and asks one priced line; `an_unread_replay_meters_at_its_bound`
    (`arms-unread`) reads cell replays: link 1 moves no bound, link 2 no replay's read (above). Either red: stop that
    link.
  Any other move stops the link that moved it, named.

## What the planner trialled, and what it did not
Nothing was run but `git apply --check` of the holdout. Read at `df33c3038` and counted by `git grep`: every probe's before, the holders in §
File set, `_run_episode`'s catch (`CellInfrastructureError`, then `except Exception` through `_harness_fault`, which
passes a halt through), `cell_failure`'s missing `HALTED` case, `CallPrice._read_as_said`, `ReplayMetered.bound`'s
contract, `Admission.close`'s `Booked`, the two unread journeys. Not verified: whether any leg raises a charged error
after a dropped POST (census 3; none → link 3's raise half is proven by probe 1 alone); which legs bank and replay a
reply whose ladder closed a send unread beyond `dropped-replayed` (census 3).

## Census (no commit; its output opens the report)
1. **Every reading of an unread close and of a cell's count:** `git grep -n "unread_sends\|left_unreported\|unreported_attempts\|closed_unread\|replay_bound(\|LLMResponse(\|request_bound" -- promptpotter tests scripts`,
   each placed under the link that reads it, or "untouched" with why. Untouched at `df33c3038`:
   `tests/edges/test_priceless_bound.py:136` (a wire step's `unreported_attempts`), `domain/l4/proxies.py:250` (an L4
   bucket's floor), `harbor.py:1123` (Harbor's own `LLMResponse`), `steps.py`'s frozen literals, `cell_bindings.py:132`
   until link 3, the step homes' JSONL rows (data).
2. **Every raise leaving a cell's door, and where its row is filed:** the raisers through
   `backend.py::BackendClient.run_query`'s two paths, by class, and `_failed_row`'s and `_answered_nothing`'s callers;
   and any `BackendAnswerError` a cell path raises into `measure_sample` (expected none: Harbor's are its
   declaration's or are folded by `_run_episode`; one there stops link 3).
3. **Over BASE's offline run, per leg:** steps with a said cost that reads as none; raised cell rows; rows of a
   web-search node and their search cost; web costs on an undeclared node; banked replies by `unread_sends`, and which
   a leg replays; whether a replay under a dollar cap meters any of them; and which parts of each searching leg's map
   read `cost`, `tokens`, `input_tokens` or `output_tokens`, by role.
4. **The reuse caches on the committed step homes:** at `df33c3038` only `step_homes/ceb9298d6c14fd05` holds entries
   (one optimizer, one judge), and r16c's step clears both before yours. B2's landing adds a judged home with a reply
   store: say what it holds. Expect link 4's home to come from a leg.
5. **Keys and counts at BASE:** L, the `STEPS` tail, P, `--digests`; `package_lines`, `test_lines`, `test_facts`.

## Link 1: a replay's bound is its row's
**Edits:** as § Decided. **Probes:** `git grep -c "def replay_bound" -- promptpotter/infrastructure/llm/telemetry.py`
1 → nothing; `git grep -c "pipeline.unread_sends" -- promptpotter/application/scoring/sample_measurement.py` 1 →
nothing; `git grep -c "def replay_bound" -- promptpotter/domain/spend.py promptpotter/domain/scoring.py` nothing → 1
each. **Stop-if:** any key or leg moves.

## Link 2: an unread close has one reading; an episode's every attempt is its bill
**Edits:** as § Decided.
**Probes (throwaways, printed):**
1. A backend reply whose step says `cost_usd: -1`, read through `cell_billing`: BASE files `unreported_attempts: 0`
   and `step_closed_unread` False; link 2 files 1 and True.
2. An in-process agent model whose second send raises a `FailedSendError` closed unread: `_step_tokens` files
   `unreported_attempts: 1` (BASE: 0); one whose reply banks an unread send files 1 too (BASE: 0, its cost `None`);
   one whose second send raises a plain fault past the reply files 1, and an `UngeneratedRequestError` files 0.
3. A Harbor episode (`_run_episode` with `_attempt` stubbed to a first attempt failing on the infrastructure and a
   second halted at its context limit): the raised `CellHaltedError`'s `spent` holds both attempts' tokens and its
   message is `call`'s (BASE: the second's alone).
**Stop-if:** a leg past § The keys' list moves; `call_price`'s output moves for any reply.

## Link 3: a raise carries its cell's count; a web search is a part
**Edits:** as § Decided.
**Probes (throwaways through the production doors, printed):**
1. A world campaign whose backend drops one cell POST (`net.backend.faults`) and then raises a charged error on the
   resend: its row files `unread_sends: 1` (BASE: absent), and its cell's `unread_sends` binding reads 1.
2. A pipeline with a `WebSpendBound` node, one cell billing `web_cost: {"usd": 0.01}`, then its replay under a
   dollar cap: the replay meters `0.01` for the search node (BASE: nothing).
3. (b): the same pipeline, `web_cost: {"usd": -0.5}`: the search step files `unreported_attempts: 1`, the close reads
   unread, its replay meters the web bound (BASE: a `Billed` part of `-0.5`, since `cell_billing` reads it truthy).
4. (a): an LLM-only pipeline, `web_cost: {"usd": 0.01}`: the run stops on `BACKEND_ANSWER_REFUSED` naming the said
   `web_cost`. The book holds the bill part priced `reported 0.01` and its token line under `backend_cell` (`Bill`
   names no node). BASE: a scored row, the part under `"web_search"`. The same pipeline with `web_cost: {}` and
   with `{"usd": 0.0}`: no stop, no part.
5. An absent cost: the declared pipeline, once with no `web_cost` and once with `web_cost: {}`. It files no search
   step, books no part and releases the web bound; its replay meters nothing for the node. That is the same as BASE:
   print it unmoved.
**Stop-if:** a raise needs a ContextVar or a global; a journey goes red on the patch alone (house rule 8); a cell path
raises `BackendAnswerError` into `measure_sample` at BASE (census 2). **The `on_error` hunk alone** is dropped, and
filed, if a closure id or `function-verdicts.generated.json` moves by it; the rest of the link stands.

## Link 4: a banked reply keeps each send's read price
**Edits:** as § Decided; the step at the `STEPS` tail (`translate` = one new def, why `r16h link 4: a banked reply
keeps each send's read price; a proposer's with an unread send or no stated cost drops`).
**The step home:** in a worktree at link 3's commit, run the leg census 3 names as banking a reply whose ladder
closed a send unread (`dropped-replayed` at `df33c3038`). Keep reuse-cache entries so all three cases bite: one
with `unread_sends` 0 and a cost, one with `unread_sends` above 0, and one with a null cost, in `optimizer_reuse` and in
`evaluator_reuse` alike; where no leg banks a grader's, take them from B2's judged home, and name a case neither holds
(a throwaway through the step's own def then proves it). Keep what the walk and
`land-data`'s plan need. Commit it as
`tests/edges/step_homes/<link 3's L>/`, stamped as `test_step_homes.py` reads (`jobs/.landed-schema`, written by its
defs, never by hand). No leg banks one: stop link 4, NOT RUN, named.
**Probes:**
1. The zero probe over your `steps.py` lines: `git diff <BASE> HEAD -- promptpotter/application/maintenance/steps.py |
   grep -E "^\+(from |import )|^\+.*(model_validate|model_dump|LLMResponse\(|Booked\()"` prints nothing.
2. A throwaway, its banked reply built by hand as JSON. Production rungs share `max_tokens`, because `repair_params`
   and `reask_params` copy `request_params`, so no production pair differs. The reply has two sends: the first
   priced at `0.002` with bound `{usd: 0.004}`, the second closed unread with bound `{usd: 0.016}`.
   - Its replay under a dollar cap files a line priced `0.002` and an unread line at `0.016`. BASE: one unread line,
     bounded at twice the request's own.
   - The same reply with its first send's `usd` null on a model no rate prices files one unread line at `0.020`.
   - One with a bound `null` beside a priced send is refused under the dollar cap.
3. `git grep -c "def request_bound" -- promptpotter/infrastructure/llm/openai_compat.py`: 1 → nothing.
**Proof:** the step's `did` on its home (`evaluator_reuse` holds as many entries after as before), a second walk counts
nothing; `tests/edges/test_step_homes.py` green.
**Stop-if:** a served model moves; the step needs an import; an `evaluator_reuse` entry would drop; a journey § The keys names goes red.

## Lander's checks (on the desk; never the runner's)
- `git diff <BASE> arc/r16h -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/gatehouse scripts/gate.py` prints nothing.
- **`briefs/r16h-holdout.patch` is applied in the landing commit** (`git apply --check` first; it applied at
  `df33c3038`, and there after `briefs/b2-holdout.patch`), so the landed tree is green on the link 3 legs.
- r16h's window holds: it claimed after B2 landed and lands before the kept seats are bought.
- Re-key link 4's step home to the key its step leaves after re-chaining (renamed, or rebuilt by § Link 4's recipe
  where a step between moves a shape it holds), stamped there.
- **`WORLD`:** the holdout patch bumps no label. Where E2 or its legs landed first, `offline_run.py`'s one line sits
  beside theirs: apply, never merge by hand.
- `land-data --dry-run` on the desk's home gives `optimizer_reuse`'s drop counts (banked replies with an unread send,
  and with no stated cost) and `evaluator_reuse`'s kept-with-an-unknown count. Tell the operator before the landing. A resume re-asks each dropped reply
  live, at its send's price.
- **The null-cost guard, over `optimizer_reuse` (the lander's script, never the step).** Print the step's null-cost drop count per model. For
  each model, read whether the home's rate list prices it.
  - A reply on a priced model replays bounded today, so dropping it would buy that answer again.
  - If any would drop, stop before landing and report the counts. The lead decides then.

## Report (`report.md` on `out/r16h-report`, in common.md's form)
- Checklist (`TAKEN` / `NOT RUN: why`), census output, per link: commit, +/− under `promptpotter/` and in tests,
  `test_lines`/`test_facts`, keys old → new, probes before → after, the step's `did` and home size.
- **CHANGELOG** (`### Fixed`, plain):
  - "A Harbor task that fails on a retry now reports what every attempt cost, not only the last."
  - "A provider reply that states a negative or impossible cost now counts as unreported, like any send whose bill
    never came back."
  - "A cell that fails after a dropped request now records how many of its sends went unbilled."
  - "Replaying a cell that searched the web now counts the search's cost against a dollar cap. A search that
    reports an impossible cost counts as unreported. A backend that bills a web search on a pipeline that declares
    none now stops the run, naming the breach; the cost is still booked."
  - "Replaying a cached answer now counts each attempt at its own price or its own limit, instead of treating the
    whole answer as unpriced when one attempt was. Cached optimizer answers that had an unpriced attempt, or
    that stated no cost, are cleared once and asked again when next needed; cached judge answers are all kept."
- **Ledger lines for the lander, verbatim:** the six rows struck; R16's header and the sequence table's R16 row
  recounted (16 → 10 rows, from BASE's count) with `r16h, <date>: a cell's parts are
  read once` named among its landings and "next: r16h" moved on; any R16 cite of `telemetry.py::replay_bound` left at
  BASE re-pointed to `domain/spend.py::replay_bound`.
- Appendices: "Rows closed", "Rows to file", "Symptoms".

## Overlap (re-read at claim)
- **E2** (potter's crown, the race's stops and the ruler read texts) **runs beside you.** Its file set shares with yours,
  read off its brief:
  - `application/maintenance/steps.py`: each chain's own `Step` at the tail of `STEPS`; the second to land re-chains;
  - `tests/edges/step_homes/`: each its own new directory. E2 cuts none;
  - generated files (`landing_key.json`, `data-root.generated.json`, `behaviour_keys.json`) and `BASELINE`: each
    regenerates, never merges.

  **No package def is shared.** E2 edits `domain/evaluator.py`, `scoring/formula/*`, `scoring/paired.py`,
  `shared/statistics.py`, `intelligence/rasch.py`, `optimizers/**`, `optimizer_contract.py`, `bench/{node_context,
  cycle}.py`, `runner/round.py`, `domain/{ruler, round, round_ending, crowning_bar}.py` and maybe `pipeline_resolve.py`:
  open none of them. Its stop-if reads every request and choice against its own base; your moves are on the legs § The
  keys names, so whoever lands second reads its legs over the other's.
- **E1** (an optimizer elects on a named part) lands before E2, and so before or while you run. Shared defs in
  `sample_measurement.py`: `_error_result` and `_failed_row` (E1 hands them the prompt's length, which an errored row then
  files; your link 3 files that row's `unread_sends`) and `measure_sample` (E1: the length rendered before its `try`;
  yours: the re-raise tuple). An errored row then files one `PipelineData` holding both. E1 also teaches
  `PipelineData.carried_nothing` to ignore the length as it ignores `unread_sends`: the reading stays, so an errored row
  still carries nothing. Landed first, build over it; else the second to land rebases, and keeps both.
- **B2** is in BASE (WAITS-ON): `measure_sample`'s tail, `PipelineData.judge_readings`, the reply store's name and its
  unmetered read are its.
- **r16f, r16m:** after you (r16f waits on `def replay_bound` in `domain/spend.py`).

## Symptoms demand
List every smell you read in the files you own (def, what is wrong, fixed in which link) and every one elsewhere
(`file:line`, its root `Rnn`, an owner chain id).
