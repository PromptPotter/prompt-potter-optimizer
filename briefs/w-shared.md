# W: what the four wipe chains share (read beside `briefs/bb-shared.md` and `briefs/common.md`)

**W is the one wipe and the last re-key** (`briefs/backbone.md` § 4 row **W**): every on-disk reshape and
every change to the decision trace the end state needs, landed together, with nothing else landing beside
it. It is built as four chains:
- `w-rounds` (a): one `Round`, closed at its election; round 0 walks the round walk.
- `w-passes` (b): one pass record family; catch-up's record goes; an arm's state is filed where it moves.
- `w-status` (d): `cycle_final` and `CycleIndex` restate nothing; status is three axes; plus potter's and
  the config's riders.
- `w-money` (c): ceiling and share are `Hold` lines; a nested hold names its kind; a group with a purpose;
  the landing's refund (F1 (a)).

**BASE:** `origin/release/next` at `2031dc39d`: main plus everything through batch 7 — L4 is a door
(`runner/inner/` is `application/inner/`), one `CycleState` fold whose files are its views, `query_loop.py`
split into `scoring/walk.py` (one walk) and `scoring/turns.py` (N walks in turn), and one framed mint. The
briefs cite `file:line` at `dc59cdead`; an anchor marked `(re-anchor after B8)`, and any anchor into those
moved files, is found at your base by its symbol.

**Build topology (the repo rule: overlapping arcs run as a chain).**
- At `dc59cdead` (`git grep -l` of each chain's symbols, code only): rounds/passes share 17 files,
  rounds/status 31, passes/status 17; money shares at most 6 with any chain.
- `w-rounds` bases on `2031dc39d`. `w-passes` bases on w-rounds' landed tip and `w-status` on w-passes', each
  the sha its brief names. A chained arc never renames a name its predecessor left.
- `w-money` bases on `2031dc39d` and runs beside the chain. Where its lines name a round class, the orchestrator
  re-points them at combine using `w-rounds`' name map (old → new, in its report).
- Combine:
  - `w-money` rebases onto `arc/w-status`'s tip, giving one commit per chain in the order rounds, passes,
    status, money;
  - only the tip is gated, and the tip is the landing;
  - if the tip cannot be gated whole, stop and report. Two wipes (§ 10.3's fallback) are not approved.

**Files money shares: merged at combine.** The owner is listed first; the other chains edit only the lines named.

| File | Lines |
|---|---|
| `runner/entry.py` | rounds owns (the branch restatement). Status: the `CycleFinalRecord` writer and `StopOutcome`. Money: `CycleShareRecord` and the hold calls. Passes: the arm filing |
| `domain/cycle_state.py` | rounds owns. Money edits the ceiling and share arms; passes the catch-up and arm arms; status `CycleFinalRecord` and `CycleIndex` |
| `served_dashboard.py` | rounds owns (`ServedRound`). Money: the share read. Status: the run status |
| `inner/spawn.py` | money owns (`inner_campaign_id`). Rounds: the round-class import. Status: `CycleResult`, `ERROR_CATEGORY_INFO` and the `stops` reads |
| `optimizer_manifest.py` | rounds owns (round 0's plan). Money: the `inner_campaign_id` call |
| `store/read_model.py` | money owns (`charge_book_fold`). Rounds: the `RoundAudit` import |
| `store/campaign_store.py` | status owns (`CycleIndexProjection`). Money: the ceiling and head-to-head lines |
| `infrastructure/data_root.py`, `maintenance/{landing,migrate}.py` | money owns. Each chain adds its own `KINDS` or `RETIRED_KINDS` rows; a migration is its own module plus one `MIGRATIONS` line |
| `jobs/holds.py`, `domain/campaign.py`, `evidence/head_to_head.py` | money owns. The other chains match these files only through the prose words "restated" and "steered" |
| `domain/records/money.py` | money owns. Passes adds only `TokenUsageRecord.sent_at` |
| `docs/architecture.md` §0 | rounds: the round boundary. Money: the group, a fifth entity (§ 10.6) |
| `scripts/complexity_ledger.py`, `docs/specs/code-debt-cleanup.md` | each chain its own `BASELINE` lines and its own rows |

**Files shared inside the chain** need no merge, because a later arc edits on its predecessor's tip. The owner
is the chain whose root the file holds, and a later arc edits only its own symbols' lines.
- **rounds:**
  - `domain/records/rounds.py`, `runner/{round,loop}.py`, `origin.py`, `bench/{node_context,cycle}.py`,
    `read_params.py`, `optimizer_contract.py`;
  - `views/readout.py`, `views/render/{ansi,phase}.py`, `projections/live_dashboard.py`;
  - `domain/{hierarchy,narration,dashboard_rows,export,results_health,l4/proxies}.py`, `hierarchy_subtree.py`;
  - `intelligence/earned_blocks.py`, `mask/load.py`, `inner/transcript.py`;
  - `infrastructure/store/CLAUDE.md`, `webapp/lib/test-fixtures.ts`.
- **passes:** `runner/measure.py`, `bench/line.py`, `evidence/read.py` (the `sp_hash` join),
  `run_phase_control.py`, `scoring/{walk,turns}.py`, `session.py`, `domain/{arms,bench}.py`. The `stops`
  read in `walk.py` (`ERROR_CATEGORY_INFO[category].stops`) is status's.
- **status:** `domain/{cycle_index,failures}.py`, and potter's `l1.py`, `members.py`, `validators.py`,
  `dispatch/injections/{panels,layer_state}.py`. Rounds changes only their round-class names, and does so first.

Generated files (`assets/behaviour_keys.json`, `webapp/lib/api/types.generated.ts`, `docs/specs/*.generated.json`)
are regenerated on each arc for its own gate, and once on the tip at combine. They are never merged.

**Which side of the line each reshape falls on.** Each chain names every record it reshapes and its side.
- **RUN (wiped).**
  - A ledger record kind that is deleted or reshaped needs no code: the ledger stops loading, and the landing
    drops its run unit whole (`data_root.py::run_unit`, a campaign or a draft).
  - A workspace `events.jsonl` that stops loading drops as a single file.
- **The command log is RUN, but a survivor points into it.** `QueuedLaunch.command_id` resolves against it
  (`queued_launch.py:36`, which raises "the command … this launch queued for is gone"). Every log line written
  at `2031dc39d` must still load at the tip. A chain that cannot keep that stops and reports.
- **CACHE (kept while it loads).**
  - This is the measurement archive. `config_key`'s bytes are frozen, and so are
    `ArchiveConfig.prompt_fields_id` and the index rows.
  - A row that stops loading drops by row. That is allowed only for a fold that refolds from the archive's
    cells (`SampleFoldRow`).
- **SURVIVOR (migrated, never wiped).**
  - The survivors are user, consent, API keys, install config, bulletins, block packs, job, the live-jobs index
    and the queued launch.
  - W plans to move none. `Job.stage` is at risk (`w-status`).
  - A moved survivor ships a one-shot migration under `maintenance/migrations/`, as "job endings" did, and
    names it.
- **The charge book and the grant are RUN rows** (`charges.jsonl`, `grant.json`). Even so, `account_bill`
  draws the coupon from every line since `granted_at`, and F1 reads them at the landing. A book written at
  `2031dc39d` must therefore bill the same amount at the tip (`w-money`).
- **`RETIRED_KINDS` holds file globs, not record kinds.**
  - A data-root row W deletes becomes a `RETIRED_KINDS` row (`head_to_heads/*.json`, `w-money`). Otherwise
    the landing refuses the files the row left; the precedent is B4 and `3a359d930`'s model snapshots.
  - A deleted record kind needs no row.
- **Proof at the tip** (§ 10.5), `land-data --dry-run` over two roots:
  - **Root A** holds a queued launch, ended runs and a charge book with a nested run's holds. It refuses
    nothing. It names every unit it drops and every `Refund` it would file, keeps the job and queued-launch
    files, and the queued launch's command still resolves.
  - **Root B** is root A plus one live job. It refuses with "a live run's file does not load: pause or stop it
    first", naming that run.
- **Landing on the box** is an operator step, never a chain's: drain live jobs first, run the desk's dry-run,
  then use the unasked landing, never `--reset`. A reset drops `charges.jsonl` and `grant.json` whole.

**F1 (a), settled: before W wipes, the landing that drops accounts' run data refunds their charges and posts
the notice.**
- `w-money` builds it as its first link, against a charge book written by `2031dc39d` code. The link is wipe-free
  and may land ahead of W.
- The new line is `Refund`, distinct from `Release`, which closes a hold. `apply_landing` files one per
  dropped run unit (`Landing.runs`, `Landing.torn`), carrying the host-paid amount billed on holds whose
  `ledger` lies under that unit.
- `account_bill` subtracts it. "No delete reaches a charge" still holds, because a refund is a line of its own.
- `Landing.said` and `tally` name each account's refund. `notices.py::tell_landed` posts it through
  `outbound.py::notify_operator`.

**Re-key 2, reported once.**
- `python scripts/offline_run.py` regenerates `behaviour_keys.json`. Each chain reports every built-in key that
  moved against its own base, with its mechanism.
- The orchestrator reports the tip against `2031dc39d` in one line per built-in, as `9173b793f` did:
  `capo X→Y (mechanism)`, then capo-pobb, gepa, levi and potter, with the estimator held or moved.
- The mechanisms:
  - a name a member binds is renamed or removed: the round classes, `restate`, the wound injection;
  - what a member sends changes: its requests move;
  - which arm wins changes: its decisions move.
- `measurement_archive.py`'s `config_key` pin assert stays unedited.
- Equals-main overrides `common.md`'s "unmoved":
  - a decision, a request or a digest may move only on a leg where the chain names the mechanism; an unnamed
    move is a failed proof;
  - `--derived` moves on every leg, which is the wipe; name each derived file.
- At the tip, two offline runs in a row read `potter/l4` UNMOVED.
- The paid potter round (§ 10.3) is the one proof that closing at the election changes no selection. No chain
  spends: the orchestrator runs it once on the tip, under the day's cap, before W reaches main.

**Rows batch 7 handed W** (debt doc at `2031dc39d`; each is built by the chain named):
- `w-passes`: "A call's span starts at its landing less the duration its backend reported" (`TokenUsageRecord.sent_at`,
  stamped at `spend_book.py::Admission.__init__`; `_MISSED_CALLS` goes) and "A block race files an `ArmRecord`
  every turn". Flights stay records (bb-walk decided it: a flight holds the press's state); no kind deletion.
- `w-rounds`, which owns `cycle_state.py` and `live_dashboard.py`: "The readout narrates rounds beside the
  cycle's fold" (the readout's rows a view of `CycleState`), "Run limits are a fold dressed as a projection"
  (`RunLimitsProjection` → a `CycleState` field), "A phase record moves the live round without an entry" and
  "A facts-only read folds the rounds too".
- Any other row whose **Rides with:** names W goes to the last chain, in the order rounds, passes, status, money,
  that owns one of its files; a row no chain owns is reported, not built.

**Report, beyond `bb-shared.md`'s:**
- every record reshaped, with its side (RUN, CACHE, SURVIVOR);
- the `RETIRED_KINDS` rows and migrations added;
- the key moves against your base, each with its mechanism;
- for a chained arc, the base sha you built on;
- the measured size against your collapse's measured spans.
