# w-money: W chain (c), a bound is a Hold line; a nested hold names its kind; a group has a purpose (cloud · Opus)

`briefs/common.md`, `briefs/bb-shared.md` and `briefs/w-shared.md` bind you. BASE: `origin/release/next` at
`<BASE>`. You run beside the rounds → passes → status chain.

**Spec:**
- `briefs/backbone.md` § 4 row **W** part (c), and the riders below;
- § 2 rows 20 and 21, and the § 4 N10 row on `_ENCLOSED`;
- § 5 V4 and V11;
- § 6 F1, settled as option (a);
- § 10.5 and 10.6.

**The root: a bound is held three ways, and a nested hold's kind is guessed.**
- `records/money.py::CampaignCeilingRecord` (`:236`) and `CycleShareRecord` (`:250`) are kinds apart from
  `Hold`, though `Hold` already carries `parent` and `bound` (`:50-70`). Their writers live in `jobs/holds.py`
  (re-anchor after B8).
- A hold under a nested run with no `resource` is filed as `spend_book.py::_ENCLOSED = "backend"`
  (`SpendMeter._filed`, `_out`). An inner book files as `enclosed_as` (`spend_book.py`, `run_scope.py:62-75`,
  `inner/tasks.py:401`; all re-anchor after B8).
- A group exists only as a head-to-head: `domain/campaign.py::HeadToHeadRecord` and `SharedPart`, filed at
  `head_to_heads/{id}.json`.
  - It is minted in `initialization/{mint,group}.py` (re-anchor after B8).
  - It is read by `evidence/head_to_head.py` and `head_to_head_price.py`.

**The move:**
- the ceiling and the share become `Hold` lines on the ledger;
- the spawning pass names a nested hold's kind, so `_ENCLOSED` and `enclosed_as` go. The debt row "A nested
  spend book…" settles this: "an inner cell's is its connector's", and no fallback is needed;
- `Group` gets a purpose and lives at `groups/{id}.json`. A head-to-head is a group whose purpose is Compare;
- `docs/architecture.md` §0 names the group as a fifth entity, in this landing (§ 10.6).

**Link 1 is F1 (a)**, a wipe-free predecessor of the wipe (w-shared § F1).
- Add `Refund` to `ChargeLine`. `Release` already closes a hold; a refund is a credit, so it gets its own name.
- `apply_landing` files one `Refund` per run unit it drops (`Landing.runs`, `Landing.torn`). It carries the
  host-paid amount billed on holds whose `ledger` lies under that unit.
- `account_spend.py::account_bill` subtracts it.
- `Landing.said` and `tally` name each account's refund, and `tell_landed` posts it through `outbound.py`.
- Re-test: a landing that drops an account's campaign restores its coupon. Make it a fact through
  `offline_world`'s landing door, over a book written by `<BASE>` code.

**Then build the collapse first** (spans measured at `dc59cdead`):
1. Ceiling and share as `Hold` lines: the two records (12 + 8 lines) and their folds in `cycle_state.py`.
2. `_ENCLOSED` and `enclosed_as` go: about 25 lines in three files.

**The charge book must bill the same.** This decides where the kind goes.
- `Hold.resource` is also `money_fold.py`'s job marker (`resource is None` means a job's hold: `:278,319-320`).
  So naming the kind in `resource` on a nested run's hold also moves that marker to `node is None`. By
  `Hold`'s field docs, a job's hold is the only one with no node.
- Prove it as a fact. On a book written at `<BASE>` holding a nested run's holds, the two markers pick the same
  holds, and `account_bill` gives the same amount at `<BASE>` and at the tip. Then a base-written book needs no
  migration.
- `_ENCLOSED`'s default is never needed for a base-written line. `SpendMeter` reads only holds under a live
  job's own hold, and no base job is live past the landing, because a live run refuses it.
- If the markers disagree on a base-written book, or the kind needs a new `Hold` field, stop and report the
  holds that differ. The book would then need a migration.

**Carry these.** Counts are at `dc59cdead`; re-run each re-test at your base.
- (05) "A landing that drops other accounts' run data refunds nobody": closed by link 1.
- (05) "A nested spend book is wired beside the cell that nests it". Re-test: `tests/factories.py::spend_book`
  takes no `enclosing`, and the nested-replay fact calls the production nesting.
- (10) "An inner campaign's id is keyed by the instrument".
  - `inner/spawn.py::inner_campaign_id` (`:112`, called at `:139`, re-anchor after B8) keys by the cell's
    content.
  - L4's outer requests quote the id, so `potter/l4`'s requests move once.
  - Re-test: two offline runs in a row read `potter/l4` UNMOVED.
- (06) "Launch payloads dump 'only what was sent' three ways".
  - Make one `Annotated` serializer in `domain/command_kinds.py`.
  - Old command-log lines must still load, because a queued launch resolves its `command_id` there (w-shared).
  - Name whether new lines' bytes move.
  - Re-test: `git grep -c _record_what_was_sent -- promptpotter` is 0 (2 now).
- § 5:
  - V4: `SpendMeter` shrinks to a function of the money fold once `_ENCLOSED` goes. Mark it held or refuted.
  - V11: give the count of spend carriers after the move (12 at `ff429d376`).

**What you reshape:**
- RUN, wiped:
  - `campaign_ceiling` and `cycle_share` are deleted and become `Hold` lines;
  - `head_to_heads/*.json` becomes `groups/*.json`. Rename the data-root row, and add `head_to_heads/*.json`
    to `RETIRED_KINDS` (`layout.py::HEAD_TO_HEADS_DIR`).
- RUN but still read: the charge book. `Refund` is additive, and base lines bill the same.
- SURVIVOR: none. `job` and `queued launch` keep their bytes (V20).
- Proof: run `land-data --dry-run` over w-shared's roots A and B, before and after, with the expected output
  stated there.

**`AdoptionRecord` is not built here** (decided, overriding § 4's "[W shape, N13 use]"): N13 builds it with its writer. Nothing on disk becomes it,
and a new kind wipes nothing, so N13 stays wipe-free.

**Identity.** Keys move only where a member binds a name you change, and members name no spend type. Requests
move only for `potter/l4` (`inner_campaign_id`). Decisions stay unmoved.

**Owns:**
- records and domain: `domain/records/money.py` (except `TokenUsageRecord`'s span field, which is
  `w-passes`'), `domain/campaign.py`, `domain/command_kinds.py`;
- holds and groups: `jobs/holds.py`, the group lines of `initialization/{mint,group}.py`,
  `evidence/head_to_head.py`, `head_to_head_price.py`;
- spend and inner runs: `llm/spend_book.py`, `domain/money_fold.py`, `run_scope.py`, `inner/{spawn,tasks}.py`;
- store: `store/{layout,wallet_store,account_spend,read_model}.py`, `infrastructure/data_root.py`;
- landing: `maintenance/{landing,migrate}.py`, `notices.py`;
- `tests/factories.py::spend_book`, and §0's group.

w-shared's first table gives your lines in `entry.py`, `cycle_state.py`, `served_dashboard.py`,
`optimizer_manifest.py` and `campaign_store.py`. Keep any round class those lines name spelled as `<BASE>`
spells it.

**Done when:**
- `git grep -cE "CampaignCeilingRecord|CycleShareRecord|_ENCLOSED|enclosed_as|HeadToHeadRecord|SharedPart" -- promptpotter`
  is 0 (69 lines at `dc59cdead`);
- link 1's re-test, the same-bill fact and every carried re-test pass;
- both dry-run roots read as w-shared states;
- package lines are reported against an estimate of about −50. The measured parts are the records (20), the
  guess (about 25) and the head-to-head (22), plus the serializer, less `Refund` and `Group`. Report
  `type_cycles` and `ladder_edges` with it;
- the full gate is green.
