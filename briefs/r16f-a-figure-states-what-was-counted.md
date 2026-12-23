# r16f: a figure states what was counted: a count not taken reads unknown, a served USD sum is over its parts, a served field has a reader, and a meter amount can be unknown

## House rules
**Model: Opus. BASE: `<BASE>`** = `origin/release/next` at your claim, after a fresh fetch, which must contain
`df33c3038` (B1: a campaign's evaluator is one map of named parts), with r16h and E1 landed over it (WAITS-ON). Record
the sha and use it everywhere. **No designed red:** every check is green at BASE. Every def, count and line below was
read at **`df33c3038`**, which holds neither r16h nor E1: the def is the cite, a line a hint; recount each at BASE.

`briefs/common.md` binds you; where it differs, this brief wins. **It differs:**
1. **No new test, no judge hunk.** The proof is the census, each link's probes (throwaways printed, never committed),
   `gate.py --changed`, `gate.py --web` at link 3, the step on its committed step home, and the tip's `--against`.
   A test pinning a mechanism a link replaces goes in that link.
2. **You file no ledger row and edit no lander file** (`CHANGELOG.md`, `docs/specs/code-debt-cleanup.md`,
   `docs/specs/roadmap.md`): their lines ride your report, verbatim.
3. `python scripts/gate.py --against <BASE>` takes the revision. No xdist, no WSL gate. The
   co-author line names the model you run as.
4. Save often: a `wip:` commit pushed to `wip/r16f` as soon as a link's first edit compiles, and after every edit that does.
5. `scripts/complexity_ledger.py::BASELINE` and every generated file (`landing_key.json`, `served_contract.py`,
   `webapp/lib/api/types.generated.ts`, `webapp/lib/served-values.generated.ts`, `docs/specs/*.generated.json`) you
   regenerate by its script on your branch; the lander regenerates each after the cherry-pick.
6. **Your fence lifts for link 3's step home** (`tests/edges/step_homes/<link 2's L>/`).

**NOT LANDED (on `origin/release/next`; otherwise stop, saying which link's mark stands):** `git grep -c
"unpriced_parts or 0" origin/release/next -- promptpotter` prints 1 (link 1); `git grep -c "incurred_unpriced_tokens"
origin/release/next -- promptpotter/domain/spend_rollup.py` prints a count (link 3; `df33c3038`: 2).

**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16f <BASE>`. If `origin/wip/r16f` exists, continue from it.
Push only `wip/r16f`, `arc/r16f`, `out/r16f-report`.

**WAITS-ON (content checks at `<BASE>`; bracket: what each prints at `df33c3038`; a false one stops you, NOT RUN):**
- **B1 is under it:** `git merge-base --is-ancestor df33c3038 <BASE> && echo ok` prints ok. r13g, r10f, r16j, r21c and
  r30j are in `df33c3038`; none is a guard.
- **r16h landed whole** (`domain/spend.py`, `spend_book.py`): `git grep -c "def replay_bound" <BASE> --
  promptpotter/infrastructure/llm/telemetry.py` prints nothing [1].
- **E1 landed whole, and you never straddle it** (`cycle_state.py`, `head_to_head.py`, `origin.py`): `git grep -c
  "class PartText" <BASE> -- promptpotter/domain/evaluator.py` prints 1 [nothing].
- **Never beside r16m** (a hold is what the caps can spend: `spend_book.py`): `git ls-remote origin
  refs/heads/wip/r16m` prints nothing, or it has landed.
- **Decision 1 is answered yes:** link 4 builds it as § Decided states.
- **BASE is green:** `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest tests/journeys -q`.
- **Print, never assume, the keys you leave:** `landing_key.json`'s `key`, the to-key of `STEPS`' last `Step`
  (unequal: stop), `SERVED_CONTRACT`. At `df33c3038`: `d9489f0fdeae49eb` and `901942347350d8e2`; r16h's step and E1
  move them before you.

**Every link ends the same way:** its probes printed before → after, `python scripts/gate.py --changed` green, one
commit whose subject names `r16f link N` and whose body keeps common.md's form and names `<BASE>`, then
`git push origin HEAD:refs/heads/wip/r16f`. **No paid call.**

## ROOT, and what is decided
**R16 · One book; a hold is what the node's declared caps can spend; a door reads money once**
(`docs/specs/code-debt-cleanup.md` § R16). This chain's part: **a figure states what was counted.** A count or a part
nobody took reads unknown, never 0; a served USD sum is exact over its parts, whatever grouping summed them; a field
is served where something reads it; a meter's amount can be unknown, and a dollar cap reading one says so.

**Decided (build it, never reopen it). Keyless links first, key-moving last:**
- **Link 1, a count not taken is never stated** (keyless). `SpendBook._spent`'s metered path states its count of
  unpriced parts `None` (a meter takes none): `UserSpend(metered.usd_amount, metered.token_amount, 0,
  unpriced_parts=None)`, and `.plus` carries the unknown (`parts_sum`). `UserSpend.unpriced_parts` keeps no default:
  it moves before the defaulted fields and every constructor census 2 prints states its count (`ZERO_SPEND` 0,
  `bill_paid` 0 or 1, `_unpriced_of` 0). `SpendBook.spent` keeps its readers (`node_context.py:424` and the edge
  facts census 2 prints read `.sent_usd`, `.unreported_usd`, `.at_most_usd`, none the count). `l4/proxies.py::
  inner_step_tokens` reads `bucket.unpriced_parts` as it stands: a node's bucket is banked off its ledger's lines alone
  (`SpendRollup.bank`; census 2 proves no other feed), so a `None` there is a count not kept, carried, never 0.
- **Link 2, a served USD sum is over its parts** (keyless). `SpendBucket`'s three USD figures (`used_usd`,
  `rate_priced_usd`, `incurred_usd`) each keep their parts' exact sum in a private attribute (`fractions.Fraction`; a
  float part is exact as a `Fraction`), and each float field is that sum's one rounding, which equals `usd_sum` over
  the same parts. `bank` adds a part, `absorb` adds exact sums, `SpendRollup._retotal` reads the buckets' exact sums.
  One small type, `spend.py::UsdTally` (`plus`, `absorb`, `usd`), beside `usd_sum`, which stays the sum of one call's
  parts. Every sum of sums census 3 prints in `spend_rollup.py` (`SpendRollup.metered`,
  the search's shares, `BilledSpend.of`) reads a tally. (Struck: "in `served_dashboard.py`": it holds no `usd_sum(`.) **The exact sum rides a fold's
  checkpoint** (`read_model.py` pickles a kept fold, and a pydantic model's private attributes travel in its pickled
  state); a bucket parsed from a filed JSON document (`export.py`, `stop.py`) holds its float alone, so its exact sum
  is that float's. Where census 3 shows a served sum re-summed from such a parsed bucket on one read path and from
  parts on another, stop link 2, named: the exact sum would then have to be filed, a key this brief does not move.
- **Link 3, the head-to-head reads its tokens off the one served spend** (L, P; one step).
  `evidence/head_to_head.py::HeadToHeadRow.spend` leaves the wire; `KindSpend` (`spend_rollup.py`) serves
  `reasoning_tokens` and `cache_write_tokens`, each `int | None`; `HeadToHeadVerdict.tsx::Tokens` reads
  `row.spend_metered.kinds` and renders `?` on `null`. `SpendBucket.incurred_unpriced_tokens` (written, read nowhere)
  goes. `SpendBucket.reasoning_tokens`, `cache_read_tokens` and `cache_write_tokens` are `int | None = None`, summed by
  `spend.py::_reported_sum` (made public as `reported_sum`, its one spelling: a part not reported adds nothing, none
  reported reads `None`); `l4/proxies.py::inner_step_tokens`' `or None` reads of them go, and `SpendBucket`'s readers
  of them read the `None` as `TokenAccount` does.
  - **Link 3 also retypes a meter's amount, under the same one step** (the lead). `StopSpend.{cycle, campaign}`
    (`spend_rollup.py:453`) are `SpendCount`s and `records/run_phase.py:61` files them on a stop, so their parts' type
    is a filed shape. `SpendCount`'s parts, `Filed.metered`, `metered`'s answer and `NOTHING_METERED` leave `Budget` (a
    bound, whose `None` lifts) for one `FrozenModel` in `domain/spend.py`, `MeterAmount`:
    - fields `usd: float | None` and `tokens: int | None`, the filed form `{usd, tokens}` as it stands;
    - `.usd_amount` and `.token_amount` keep their names and read `None` where unknown, never raising, so no judge line
      moves (`offline_run.py:1261`, `served_leg.py:653-677`, `test_spend.py:162`);
    - `plus` sums per axis (`usd_sum`, tokens likewise), so an unknown carries; `Budget.plus` goes with its callers;
    - it is no reuse of `Amount`: that is a `NamedTuple`, which pydantic files as an array, and lending unpacks it.
      `as_amount` hands one to `Budget.less`, as `Budget`'s does.

    Every value stays what BASE counts: no part reads `None` until link 4. The step translates nothing here.
- **Link 4, a meter amount can be unknown (Decision 1: yes)** (P; no step, no L). A `MeterAmount`'s USD is `None` where a part counted no dollar figure (an unread line with no USD bound; an
  unpriced bill whose hold holds no USD). A replay's bound is counted in `unreported`, never `billed`. `domain/verification.py::BenchPasses`'
  `reserve_usd` and `reserve_tokens` read `None` where the filed `PassGradedRecord` says so, and `cycle_state.py::
  _bench_then` keeps them as filed (no `or 0.0`, no `or 0`); their readers (`bench/line.py`, `origin.py`) read the
  unknown. **A dollar cap whose meter reads unknown refuses its next send** with the refusal an unbounded unread
  replay meets under a dollar ceiling (`refuse_unbounded_replay`'s `no_rate`), naming the ledger; the stop files what
  it read. **The account's lending is untouched** (the operator's word: admission and lending keep reading
  what they read). `BenchPasses` is neither served nor filed; `Filed` is a fold's tuple. **The words
  say it** (the lead): `money_text.py::{metered_line, count_text}` name an unknown figure as unknown, never `$0` and
  never left out, and `StopSpend.meter_lines` and `SpendBook._refusal` read them; a cap's `used`
  (`dashboard_rows.py:271`) serves `null`. P moves only if a served word or type does; print it.
- **Data (operator: "its fine if any data is gone"):** link 3's step drops `incurred_unpriced_tokens`
  wherever a `SpendBucket` is filed, and writes `null` for a `reasoning_tokens`, `cache_read_tokens` or
  `cache_write_tokens` of `0` (a filed `0` cannot say whether a part reported it; a positive one is kept), counted in
  its `did`. Frozen literals, no import line (`steps.py`'s docstring).

**ROWS IT CLOSES** (§ R16 at `df33c3038`, all six open, `:331-361`; the strike is the lander's, from your report; r16h
leaves 10 rows, you leave 4):
- **"`SpendBook._spent` states 0 parts for a count it never took"** (link 1). Re-test, the row's own: the count reads
  `None` there (link 1's probe 3).
- **"`l4/proxies.py:237` reads `bucket.unpriced_parts or 0`"** (link 1). Re-test: `git grep -c "unpriced_parts or 0" --
  promptpotter` prints nothing.
- **"A served USD sum depends on how its parts were grouped"** (link 2). Re-test: link 2's probe 2.
- **"Four rollup fields are served and read nowhere"** (link 3). Re-test: `scripts/complexity_ledger.py`'s `p_served`
  7 → 3 (`BASELINE` holds 7 at `df33c3038`; print yours at BASE).
- **"A bucket's token parts read 0 where none was reported"** (link 3). Re-test: link 3's probe 3.
- **"An unknown amount has no home in `Budget`"** (link 4, on Decision 1). Re-test: link 4's probe 2.

## File set (every file the chain may edit; any other is a cut)
- **Link 1:** `infrastructure/llm/spend_book.py` (`SpendBook._spent` alone), `domain/spend.py` (`UserSpend`,
  `ZERO_SPEND`), `domain/money_fold.py` (`bill_paid`, `_unpriced_of`), `domain/l4/proxies.py` (`inner_step_tokens`),
  each `UserSpend` constructor census 2 prints, for its count alone.
- **Link 2:** `spend.py` (`UsdTally`), `spend_rollup.py` (`SpendBucket`, `SpendRollup._retotal`, `absorb`, and each sum
  of sums census 3 prints).
- **Link 3:** `spend_rollup.py` (`SpendBucket`, `KindSpend`), `spend.py` (`_reported_sum` → `reported_sum`),
  `l4/proxies.py`, `application/evidence/head_to_head.py` (`HeadToHeadRow` `:247`, its builder),
  `webapp/components/searchpoint/HeadToHeadVerdict.tsx` (`Tokens`), `domain/export.py` (its comment), `steps.py` (one
  tail step), its step home. For the retype, types and constructors alone: `spend.py` (`MeterAmount`, `SpendCount`,
  `NOTHING_METERED`, `Budget.plus`, `Budget.less`, `Amount.bound_over`), `spend_rollup.py` (`metered`,
  `SpendRollup.metered`), `money_fold.py` (`Filed.metered` and its sums), `money_admit.py`, `spend_book.py` (`count`,
  `spend_counts`, the reads of `left`), `served_dashboard.py`, `campaign_store.py`, `money_text.py` (`budget_text`'s and
  `count_text`'s parameter), each where census 4 prints one.
- **Link 4:** `money_text.py` (`metered_line`, `count_text`), `spend_rollup.py` (`StopSpend.meter_lines`),
  `domain/dashboard_rows.py` (`CapReading.of`, if a `None` needs it), `money_fold.py` (`Filed.metered`,
  `_unpriced_of`), `money_admit.py` (each `NOTHING_METERED` and metered read census 4 prints), `spend_book.py`
  (`count`, `file_replay`, the cap's read, `_refusal`), `spend_rollup.py` (`metered`, `SpendRollup.metered`), `served_dashboard.py`,
  `domain/verification.py` (`BenchPasses`' two fields), `domain/cycle_state.py` (`_bench_then` alone),
  `application/bench/line.py` (the reserve's reads), `application/origin.py` (`set_aside`'s call),
  `infrastructure/store/campaign_store.py` (its metered read).
- **Outside `promptpotter/`, read at `df33c3038`:** no `scripts/` file holds a name a link deletes, renames or
  re-signs, and the judge's reads of a count's parts by `.usd_amount` keep their name; the edge facts reading `SpendBook.spent` (`dspy_child.py`, `test_account_spend.py`,
  `test_priceless_bound.py`, `test_run_bill.py`, `test_send_bound.py`) read fields link 1 keeps. Re-grep at BASE
  (census 2, 4); a hit in the judge stops that link.
- **Read, never edited:** `account_activity.py` and `money_text.py`'s other defs (the account's words), `money_admit.py`'s lending
  (`Coupon`, `wallet_on`, `admit`), the judge (`tests/journeys/`, `scripts/offline_run.py`, `scripts/offline_world.py`,
  `scripts/leg_store.py`, `scripts/gatehouse/`, `scripts/gate.py`).
- **ORDER:** after r16h and E1, beside C2 (§ Overlap), before r16m, never beside it.

**THE BAR:** readability first; every decision is made above. Where the tree contradicts one, stop that link on the
green prefix and say which, never redesign.

## Symptoms at BASE (each fixed in the link named)
1. `SpendBook._spent` builds `UserSpend(metered.usd_amount, metered.token_amount, 0)`, its count of unpriced parts
   defaulted to 0 for a meter that took none (link 1).
2. `UserSpend.unpriced_parts` defaults to 0, so a constructor that never counted states none unpriced (link 1).
3. `inner_step_tokens` reads `bucket.unpriced_parts or 0` (link 1).
4. `SpendBucket.bank`/`absorb` and `SpendRollup._retotal` sum rounded sums, so a fork's served sum depends on where
   its spans were cut (link 2).
5. `HeadToHeadRow.spend` serves the raw `SpendRollup` beside `spend_metered`, for one reader (`Tokens`) (link 3).
6. `SpendBucket.incurred_unpriced_tokens` is written by `bank` and read nowhere (link 3).
7. `SpendBucket`'s reasoning and cache parts are `int`, 0 by default, and `inner_step_tokens` turns a 0 back into
   `None` (`or None`, three times) (link 3).
8. `Budget.plus` raises on an unnamed USD; `_unpriced_of` counts an unpriced bill under a token-only hold as no USD;
   `_bench_then` reads an unknown reserve as `0.0` and `0`; a replay's bound is counted in `billed` (link 4).

## The keys
- **L moves at link 3 alone** (`SpendBucket`'s fields: every kind census 1 prints holding one, expected the cycle and
  draft exports and the stop's filed spend; and the stop's `SpendCount` parts, retyped), one step. Check each link with `python scripts/build_specs.py`; a row
  past those named, or any row at links 1, 2 or 4, stops the link.
- **P moves at link 3** (`HeadToHeadRow`, `KindSpend`, `SpendCount`'s parts), and at **link 4** only if a served word or
  type does; links 1 and 2 move none.
  `served-values.generated.ts` is rewritten by the gate's `served-values` check: commit what it wrote, name each value.
- **T unmoved.** **B:** link 4 moves a capped leg's decisions only where its meter reads unknown (census 4 names each);
  any other decision moving stops that link.
- **The legs under `--against <BASE>`:** decisions and requests UNMOVED but link 4's named legs. Derived files move:
  link 2 in a USD sum's last digits where census 3 measured grouping move it; link 3 on every leg serving a
  head-to-head or a bucket's parts; link 4 where a meter reads unknown. Raw: link 3's step on every filed bucket. Any
  other move stops the link that moved it, named.

## Proof, tests and the holdout
No new test. A fact pinning `incurred_unpriced_tokens` or a bucket's `0` parts goes with link 3 (census 1 names it).
The holdout is not yours: past nothing, never edit the judge.

## What the planner trialled, and what it did not
Nothing was run. The figures quoted are the ledger's: `p_served` 7 → 3, the `0.0035999999999999995` against `0.0036`
case. Read at `df33c3038` and counted by `git grep`: every probe's before. Not verified: that
a kept fold's pickled checkpoint keeps a `SpendBucket`'s private attribute on every path a served sum is read
(census 3 settles it); which legs' meters read unknown (census 4).

## Census (no commit; its output opens the report)
1. **Every filed home of a `SpendBucket` or a `SpendRollup`:** `python scripts/build_specs.py`'s kinds holding either,
   and `git grep -n "SpendRollup\b\|SpendBucket\b" -- promptpotter/domain/records promptpotter/domain/export.py promptpotter/domain/stop.py`.
2. **Every `UserSpend` constructor, every feed of `SpendRollup._by_node`, every reader of `SpendBook.spent`:**
   `git grep -n "UserSpend(\|UserSpend._make\|ZERO_SPEND\|\.spent\b" -- promptpotter tests scripts`, each placed.
3. **Every sum of USD sums, and how each read path reaches it:** `git grep -n "usd_sum(" --
   promptpotter`, each placed (a call's parts, or
   a sum of sums); for each served sum, whether it is folded from parts, resumed from a pickled checkpoint, or parsed
   from a filed JSON document; over BASE's offline run, the legs whose served `spend_metered` reads differently cold
   and over a checkpoint (link 2's derived movers).
4. **Every meter amount and every reader of one:** `git grep -n "NOTHING_METERED\|Budget.amount(\|\.usd_amount\|\.token_amount\|SpendCount(\|\.metered\[\|Budget.plus\|\.plus(\|reserve_usd\|reserve_tokens" -- promptpotter tests scripts`,
   each placed; over BASE's offline run, per leg, the unread lines with no USD bound, the unpriced bills under a
   token-only hold, and the capped legs whose meter would read unknown (link 4's B movers).
5. **Keys and counts at BASE:** L, the `STEPS` tail, P, `--digests`, `p_served`; `package_lines`, `test_lines`, `test_facts`.

## Order
Link 1 and link 2 are keyless and land first; link 3 moves L and P; link 4 moves B, and P if a
served word does.

## Link 1: a count not taken is never stated
**Edits:** as § Decided.
**Probes:** 1. `git grep -c "unpriced_parts or 0" -- promptpotter` 1 → nothing. 2. `git grep -c "unpriced_parts: int |
None = 0" -- promptpotter/domain/spend.py` 1 → nothing. 3. A throwaway: a metered book's `SpendBook.spent.unpriced_parts`
reads `None` (BASE: 0).
**Stop-if:** any key or leg moves; a reader of `SpendBook.spent` past census 2 reads the count.

## Link 2: a served USD sum is over its parts
**Edits:** as § Decided.
**Probes:**
1. `git grep -c "usd_sum(self\.\(used_usd\|rate_priced_usd\|incurred_usd\)" -- promptpotter/domain/spend_rollup.py`:
   4 (`df33c3038`: `:73`, `:120`, `:134`, `:136`) → nothing.
2. A throwaway: one ledger read cold and read over checkpoints another read wrote (`read_model.py`'s fold, a fork's
   spans) serves equal `spend_metered` digits; at BASE census 3's case differs.
**Stop-if:** a key moves; a decision moves; census 3's JSON-parsed path (§ Decided).

## Link 3: a served field has a reader
**Edits:** as § Decided; the step at the tail (why `r16f link 3: a bucket's unreported token parts read null; an
unread field drops`, translate one new def over every home census 1 names).
**The step home:** in a worktree at link 2's commit, the smallest committed or leg home holding a filed bucket with a
`0` reasoning part and an `incurred_unpriced_tokens`, kept as `tests/edges/step_homes/<link 2's L>/`, stamped by
`test_step_homes.py`'s defs. At `df33c3038` four committed homes hold both, the smallest first to try
`4bfc9499eab3e86b` (one file), then `b0e83590be3fab42` and `b8f6f8fa3949f47b`. Yours must also hold a stop filing a
`SpendCount` (`"cycle": {"billed": …}` on a `run_phase` line), so the retyped parts load off disk: `4bfc…` holds none,
`b0e8…`, `b8f6…` and `88d7a519e9b05eae` do.
**Probes:**
1. `p_served` before → after (the ledger: 7 → 3); `git grep -c "row.spend\b" --
   webapp/components/searchpoint/HeadToHeadVerdict.tsx` 2 → nothing.
2. The step's zero probe over your `steps.py` lines (`git diff <BASE> HEAD -- promptpotter/application/maintenance/steps.py
   | grep -E "^\+(from |import )|^\+.*(model_validate|model_dump|SpendBucket|SpendRollup)"`): nothing.
3. A throwaway: a rollup banked off one part reporting no reasoning tokens serves `reasoning_tokens: null` on its
   `KindSpend` (BASE: 0).
4. `git grep -c "Budget.plus" -- promptpotter` → nothing; a `StopSpend` dumped and loaded back is equal, its parts
   `{usd, tokens}` objects.
**Stop-if:** a served model outside `HeadToHeadRow`, `KindSpend` and `SpendCount`'s parts moves; a count's value moves on
any leg; a filed stop's parts need translating; the retype needs a judge line; a webapp file past `Tokens` must change.

## Link 4: a meter amount can be unknown
**Edits:** as § Decided. **Probes:**
1. `git grep -c "reserve_usd or 0.0"
   -- promptpotter/domain/cycle_state.py` 1 → nothing.
2. A throwaway through the production doors: a dollar-capped campaign whose ledger holds an unread line with no USD
   bound reads its meter's USD unknown, and its next send is refused, named (BASE: the line counts nothing and the
   send goes). Its metered line and its refusal say the figure is unknown.
**Stop-if:** the account's lending moves (`test_host_coupon.py` red, or a coupon's headroom moves in probe 2); L
moves; a leg's decision moves past census 4's named legs; a leg's count turns unknown and the judge's sum of its parts
fails on it (`served_leg.py:653-677`): name the leg.

## Lander's checks (on the desk; never the runner's)
- `git diff <BASE> arc/r16f -- tests/journeys scripts/offline_run.py scripts/offline_world.py scripts/gatehouse scripts/gate.py` prints nothing.
- Re-key link 3's step home to the key its step leaves after re-chaining, stamped there.
- `land-data --dry-run` on the desk's home before the landing: link 3's `did` (buckets nulled, fields dropped).

## Report (`report.md` on `out/r16f-report`, in common.md's form)
- Checklist, census output, per link: commit, +/− under `promptpotter/`, `webapp/` and tests, `test_lines`/`test_facts`,
  keys old → new, probes before → after, the step's `did` and home size.
- **CHANGELOG** (plain):
  - `### Fixed`: "A spend total no longer changes in its last digits depending on whether the run was read fresh or
    from a saved checkpoint."
  - `### Changed`: "The head-to-head's token column shows `?` where a model never reported reasoning or cache tokens,
    instead of 0."
  - `### Changed` (on Decision 1): "A dollar spend cap now stops a run with a clear reason when some of what it has
    counted has no known dollar figure, instead of counting that part as free."
- **Ledger lines for the lander, verbatim:** the six rows struck; R24's table row's `p_unread_fields`/`p_served` and
  any row citing `SpendRollup`'s four fields re-pointed; R16's header and the sequence table's R16 row recounted, with
  `r16f, <date>: a figure states what was counted` among its landings.
- Appendices: "Rows closed", "Rows to file", "Symptoms".

## Overlap: who shares what
- **C2** (the check-in proposes the evaluator) **runs beside you.** Its files are `datasets/origin_{readiness,
  resolve}.py`, `bench/task_context.py`, `assets/checkin/`, `host_surface.py` and maybe `datasets/draft_patch.py`: none
  is yours. Its brief is unwritten at this refresh, so read its file table at your claim. You share generated files and
  `BASELINE`, which each regenerates, and the `STEPS` tail if it ships a step: the second to land re-chains.
- **r16h** is in <BASE>. It moved `replay_bound` into `domain/spend.py`, a search's cost onto a step and `spend_book.py`'s
  per-send count: build over it.
- **E1** is in <BASE>. In your files it edited `evidence/head_to_head.py` (what an arm elects on), `cycle_state.py` and
  `application/origin.py`. r19e edited `cycle_state.py` too. None is a def of yours.
- **r16m** comes after you and owns `SendWaiting`: `p_unread_fields` 1 (`SendWaiting.waits_on`) stays its.

## Symptoms demand
List every smell you read in the files you own (def, what is wrong, fixed in which link) and every one elsewhere
(`file:line`, its root `Rnn`, an owner chain id). Two to start: `SpendBook._spent` also states `unpriced_tokens` 0 for
a meter that counted none (`UserSpend.unpriced_tokens: int` has no unknown; R16); `FlightRecord.waiting`
(`domain/records/provider.py:69`, `served_dashboard.py::held_call`'s `WaitingOn`) and `CycleState.waiting` (`:538`, the
`SendWaiting`s) are two concepts under one word (R16, r16m).
