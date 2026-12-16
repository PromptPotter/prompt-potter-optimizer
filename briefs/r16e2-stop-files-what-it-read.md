# r16e2: a stop files what it read, never its ledger's fold; a part at no price is counted as a part, on a rollup's wire; an L4 outer row carries its inner run's bill as `step_tokens`

## House rules
**Model: Opus** (three landing-key moves, each a translating step). **BASE: `<BASE>`** =
the sha `git rev-parse origin/scn/r16e2` prints after a fresh fetch: release/next with r16e link A on it (`feat(landing):
the key hashes the report a connector's rows are held to`) and ONE judge commit on top, frozen by the lander (two
reds by design: § WAITS-ON). `<REL>` = `git merge-base <BASE>
origin/release/next`. Record both and use them everywhere. Every `file:line` below was read at r16e link A's commit
(`1b773950f`) or, in the sections taken over from r16e's brief, at `bed146c05`: recount each, the def is the cite.
`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **The base is not an ancestor of release/next** (one judge commit on top). Check instead that `git log --oneline
   <REL>..<BASE>` prints one line and that `git diff --stat <REL> <BASE> -- promptpotter webapp examples` is empty.
   Either false: stop, NOT RUN (never build the base yourself).
2. **No new test, no new leg, no new step home, no judge hunk** (the one judge line that reads the banked rollup
   is re-pointed by the lander in the freeze: WAITS-ON checks it). Each proof is a probe, a throwaway script printed in the report (never
   committed), `gate.py --changed`, the frozen red, and the tip's `--against`. One fact is DELETED (link 3).
3. **L moves three times, once a link, each with one translating step at the tail of `STEPS`**, chained from
   `c9db3e7966ec41bb` (link A's key; print the tail at `<BASE>`: it must equal it, or the lander re-chained and
   you chain from what you print). Each link's proof names the digests its move may hold: link 1 the three
   ledger kinds; link 2 `charges`, `cycle export`, `draft export`; link 3 `reports`. T and the estimator do not
   move. P moves once, in link 2 (the counts, the worded figures), named old → new. Any other move is a failed
   proof.
4. `--against <REV>` takes a revision and builds the base's legs itself. No `/tmp/hb` home, whatever `common.md`
   § Proof says.
5. The co-author line names the model you run as.

**NOT LANDED:** `git grep -c "spent: SpendRollup" origin/release/next -- promptpotter/domain/spend_rollup.py` prints
1, `git grep -c "sent_usd" origin/release/next -- promptpotter/domain/l4/inner_facts.py` prints 2, and `git grep -c
"No .step_tokens." origin/release/next -- promptpotter/application/inner/spawn.py` prints 1. Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16e2 <BASE>`; if `origin/wip/r16e2` exists, continue
from it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r16e2`, `arc/r16e2`,
`out/r16e2-report`. Commit as soon as a link's first edit compiles, push `wip/r16e2` after every commit, and a
`wip:` commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its
probes read, `python scripts/gate.py --changed` green but the designed reds (link 2 turns one, link 3 the other), one commit
`type(scope): title` whose body names `r16e2 link N`, `git push origin HEAD:refs/heads/wip/r16e2`.

**WAITS-ON (content checks on `<BASE>`; a false one stops you, said in the report):**
- r16e link A is under you: `git grep -c "cell_report_model" <BASE> -- promptpotter/connectors/protocol.py` prints
  1, and `git grep -c "r16e link A" <BASE> -- promptpotter/application/maintenance/steps.py` prints 1;
- the judge is frozen under you: `git grep -c "def a_replayed_outer_cell_is_metered" <BASE> --
  tests/journeys/served_leg.py` prints 1;
- the designed reds stand, alone: `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest
  tests/journeys -q` fails exactly two tests. **`test_a_rounds_bill_is_what_its_own_sends_filed_as_billed`**
  (`round_bills_as_filed`, over every leg) names `capo/interrupted-twice` and its `/new` ("filed an unpriced
  send, served $0.000900") and `potter/capped-unmeasured` ("served $0.0947"): the three homes that file a send
  nothing priced, each served plain. Link 2 turns it green. **`test_a_replayed_outer_cell_is_metered_at_its_inner_bill`**
  (`potter/l4-replayed`): link 3 turns it. Any other red, or another leg named by the first, stops you, named.
  **`test_a_cycle_rows_spend_is_what_its_own_ledgers_sends_filed` (`row_spend_is_its_own_filed_bill`, the
  account's side) is GREEN at the base and stays green at every link**: it reads a tree row's Spend, which you
  never edit; red at any link means an account's reading moved: stop;
- the keys you leave, printed, never assumed: the tail of `STEPS` at `<BASE>` (its last `Step`'s to-key) equals
  `promptpotter/infrastructure/landing_key.json`'s `key`; `SERVED_CONTRACT`; `--digests`, six lines. A tail unequal
  to the key: stop, NOT RUN;
- **the judge's one reader of the banked rollup is re-pointed in the freeze:** `git grep -c "stop.metered" <BASE> --
  tests/journeys/test_spend.py` prints nothing (the metered-account rule leaves the bill to
  `served_leg.py::round_bills_as_filed`, which reads it on the same leg). It prints 1: stop, NOT RUN: that hunk
  changes what a judge's fact reads, so it is the lander's, never yours;
- **the judge's rollup floor rule reads a part, not its tokens, and its account rule is untouched:** `git grep -c
  'unpriced |= price\["read"\] == "unread"$' <BASE> -- tests/journeys/served_leg.py` prints 1
  (`round_bills_as_filed`), and `git grep -c 'floor |= read == "unread" and' <BASE> -- tests/journeys/served_leg.py`
  prints 1
  (`row_spend_is_its_own_filed_bill` keeps its token clause: the account's side is chain r16g's, and no judged
  leg reads a state this chain leaves half-built). Otherwise stop, NOT RUN;
- **h16e is under you if it reported** (its stub: it lands before this root's chain): `git grep -c "capped-graded"
  <BASE> -- scripts/offline_run.py`. A count: its leg is in your base and your `--against` names it. Nothing: say
  so in the report's first line, and go on.
**It waits on NOTHING else.**

**RUNS BESIDE** (two chains share at most one named file):
- **r13f is under you, not beside you** (your base is release/next after it landed): you read
  `domain/dashboard_fold.py`, never edit it; in `application/served_dashboard.py` yours is `SpendByRound.of`'s
  `readings` alone (link 2).
- **h16e** (judge files only): no shared file. If your base holds its leg `potter/capped-graded`, it is under you
  and your `--against` names it.
- **r10c, r10e**: ONE shared file each, `application/maintenance/steps.py`: each appends at the tail of `STEPS`
  and its own translator def, and the lander re-chains. r10c's records move the same three ledger digests link
  1 moves; your key diff is against `<BASE>` and is unaffected.
- **r19c**: ONE shared file, `application/session.py`: yours there is `run_stop_record` alone (link 1). You call
  `CampaignStore.spend` as it stands and never edit `campaign_store.py`, `optimizer_manifest.py` or
  `scripts/build_specs.py`; in `connectors/protocol.py` yours is the `reported_keys` docstring alone (link 3).
- **r21b, r16g and r16f are NOT beside you: each dispatches after this chain lands.** r21b holds
  `application/inner/spawn.py` (`_laid_seat`, `_open_seat`; yours there is `run_inner_cycle`'s `data` alone,
  link 3). r16f holds `domain/records/money.py::SendWaiting`, `domain/cycle_state.py`,
  `infrastructure/llm/spend_book.py::room` and the last-digit symptom in `domain/spend_rollup.py`: you never
  edit `records/money.py`, `cycle_state.py` or `spend_book.py`. **The served-USD last-digit symptom is r16f's, NOT
  yours** (a served `spend_metered` sum reads `0.0035999999999999995` on a home read warm and `0.0036` on a cold
  copy of the same ledger: the order a fold's banked rounds are summed in). Never yours: the order or the form of
  a USD sum (`spend.py::usd_sum`, the float lines of `SpendBucket.absorb`, `_retotal`'s sums). If it shows as a
  mover of yours, compare again over COLD copies of both homes. **TO FILE, by the lander, from your report**
  (root R16, chain r16f): "A served USD sum's last digit depends on which rounds its ledger's fold had banked":
  `spend_rollup.py::SpendBucket.absorb` adds each banked round's float sum in the order `money_fold.py`'s bank
  (`read_model.py::LedgerIndex.bank`) checkpointed them, where a cold read sums the parts in line order. Root: a
  USD sum is one sum over its parts, whatever was banked. Re-test: one ledger read warm and cold serves equal
  `spend_metered` sums. Print the def you saw it in, if you saw it.
In `application/scoring/sample_measurement.py` your one hunk is `emit_replayed_step_tokens`: you never edit
`_billed_steps`, `_step_parts`, `_reported_usage`, `_at_our_rate`, `cell_billing` or `scoring/walk.py`. Nothing
under `tests/journeys/` or `scripts/gatehouse/`, and not `scripts/gate.py`,
`scripts/offline_run.py` or `scripts/offline_world.py`. Under `webapp/` only what link 2 names.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and every generated file
(`*.generated.*`, served values, `landing_key.json`) you regenerate on your branch for your gates; the lander
regenerates them and merges none of their hunks; a raise names its reason in the report.

## ROOT IT CLOSES

**R16β, decision D3, the half r16e's link B stopped on** (`docs/specs/code-debt-cleanup.md` § R16; build it, never
reopen it). r16e's link B was right in its design and stopped on one precondition: the mark a floor's `≥` reads
(`SpendBucket.unpriced_tokens`) sits on a shape three stored kinds hold. **The root under that stop is `domain/CLAUDE.md`'s
target for a record: no record holds a value another derives.** `RunPhaseRecord.spend` (`StopSpend`) files
`spent`, the whole `SpendRollup` its ledger's own `token_usage` lines fold to (`cycle_state.py::LEDGER_SPEND`,
priced off the account's book): a served fold's value, filed. Every other surface reads that fold live, the
readout's own stop digest among them (`readout.py`, three lines below the read of the banked copy). So:
- a reshape of a served read is a ledger landing (r16e's stop: six `kinds` digests);
- a translator for the banked copy would have to invent a count of parts from a count of tokens, and where the
  tokens are 0 that count is unknown, never 0 (`docs/architecture.md` §0). The ledger's lines can say it; the
  copy cannot. The honest translation of a derived value is to drop it and read its source.

**What a stop keeps, as the evidence of its decision:** what it read at that moment and no later read gives back:
`meter`, `cycle` and `campaign` (the book's counts the caps were set against, holds out and set aside among them),
`cap`, `share`. `StopSpend.counted_words` and `meter_lines` read those alone. `spent` feeds one def, `metered`.

One root, three links, in the order the stop dictates (the mark precedes D3):
1. the stop files what it read; `SpendRollup` is in no record;
2. a part at no price is counted as a part, on each side and on the wire, every `≥` over a rollup reads that
   count, and an export carries it (derived from its ledger where the home holds it, else not counted);
3. D3: an outer row carries its inner run's bill as `step_tokens`; an older row's steps are rebuilt from its inner
   run's own ledger, else read unknown, and its replay makes the incurred figure read `≥`.

Rows, each in or out:
- **"The unpriced mark a floor's `≥` reads lives on a stored ledger shape"** (R16): **IN, closed by links 1 and 2.**
  Its re-test, as the lead ruled it: no ledger kind holds the mark (link 1's key diff), and every stored copy of
  a rollup lands with it (link 2's step).
- **"An inner send that closed unread and counted no token leaves no mark"** (R16): **IN, closed by link 2**
  (the bucket) **and link 3** (the outer step built off it). Its re-test: link 2's proof 2.
- **"A replayed L4 outer cell files no replay part, so it meters no incurred ceiling"** (R16β): **IN, closed whole
  by link 3.** Its re-test is the frozen red.
- **"A core channel a connector's report may answer"**, **"A step whose every attempt left unreported reads as a
  count of zero"**, **a rate-priced inner node** (each found by r16e's planning, never filed): **IN, link 3**, as
  r16e's brief ruled them; never file them.
- **`PromptExport.spend` files the same rollup** (`domain/export.py`; `export.json`, kinds `cycle export` and
  `draft export`): **IN, link 2** (the lead, 2026-12-16: an export that shows a floor as exact is the costliest
  kind of bug here). Dropping the stop's copy does NOT by itself take the mark off stored bytes: an export's wire
  is `SpendRollup`'s. So the count is ON the wire, every copy of a rollup carries it (the export, the CLI's
  `data` dump, a head-to-head row's raw `spend`), and one step lands the stored exports: derived from the ledger
  where the home holds it, else not counted, which reads as a floor, never exact. Never file it.
- **The account's side** (`spend.py::UserSpend.unpriced_tokens`, `records/money.py::BankedSpend`, the four
  `bill_is_floor` callers in `account_activity.py`, `money_text.py` and `money_admit.py`): **OUT, chain r16g**
  (the lead, 2026-12-16: a count that may be unknown inside `UserSpend`'s arithmetic is an admission rule, how
  much a coupon lends, and needs its own plan). You edit none of the four callers, `UserSpend`, `bill_paid` or
  `records/money.py`. **TO FILE:** its row, § Rows to file, verbatim.
- **TO FILE, by the lander, from your report** (root R16, chain r16f): the last-digit row, § RUNS BESIDE.
- **"A step never reads the cold archive"** (R18): **OUT, and it does not bind here** (r16e's brief: a compaction
  moves `reasoning_trace`, `total_time`, `turns`, `step_phases` alone; link 3's first step prints that set).
- **D5 and D6** (an unread replay meters at its node's bound; a banked answer records its unread sends): **OUT,
  chain r16c**, which WAITS-ON this chain and reads link 3's one def for "this step's count is unknown".

**The file set (every file this chain may edit; any other is a cut):**
- link 1: `promptpotter/domain/spend_rollup.py` (`StopSpend`: the field `spent`, the def `metered`, its comment),
  `promptpotter/application/session.py` (`run_stop_record`), `promptpotter/application/views/readout.py`
  (`_handle_run_phase`), `promptpotter/application/views/render/ansi.py` (`render_run_spend`),
  `promptpotter/application/maintenance/steps.py` (one `Step` and its translator), a doc or layer `CLAUDE.md`
  line the link makes stale;
- link 2: `promptpotter/domain/spend_rollup.py` (`SpendBucket`: two fields, `bank`, `absorb`; `SpendRollup`: the
  total, `_retotal`, `search_incurred_usd`, `billed_beside_incurred`; `KindSpend`, `MeteredSpend.of`,
  `BilledSpend.of`), `promptpotter/application/head_to_head_price.py` (`optimizer_round_price`,
  `OptimizerRoundPrice`'s floor mark and the worded prices built on it), `promptpotter/application/evidence/read.py` (`_spend_to_round` and the reading that carries it),
  `promptpotter/application/evidence/subjects.py` (`spend_to_round_text`, its one worded consumer),
  `promptpotter/application/served_dashboard.py` (`SpendByRound.of`'s `readings`), the file that serves a head-to-head row's worded figures (only if
  `HeadToHeadVerdict.tsx`'s clause becomes a served text: print it),
  `promptpotter/domain/spend.py` (`bill_is_floor`), `promptpotter/domain/money_text.py` (only if the incurred
  wording needs a def beside `bill_text`), `promptpotter/domain/export.py` (`EXPORT_ARTIFACT_VERSION`),
  `promptpotter/application/views/render/export.py` and a doc only where a line describes the export's `spend`,
  `promptpotter/application/views/render/ansi.py` (`render_run_spend`, `render_spend_breakdown`'s `row`),
  `promptpotter/application/maintenance/steps.py` (one `Step` and its translator),
  `webapp/components/searchpoint/HeadToHeadVerdict.tsx`, `webapp/lib/derivations/spend.ts` and
  `webapp/components/shell/SpendBuckets.tsx` only where a served name they read moves, `tests/factories.py` (the
  one builder that sets `incurred_unpriced_tokens` to make a floor);
- link 3: `promptpotter/application/inner/spawn.py` (`run_inner_cycle`'s `data`), `promptpotter/domain/l4/proxies.py`,
  `promptpotter/domain/l4/inner_facts.py`, `promptpotter/application/scoring/sample_measurement.py`
  (`emit_replayed_step_tokens`), `promptpotter/domain/fitness_fold.py`, `promptpotter/application/scoring/evaluators.py`,
  `promptpotter/application/scoring/formula/compiler.py` (the report filter alone), `promptpotter/domain/spend.py`
  (`StepUsage`: two defs; `TokenAccount.from_step_tokens`), `promptpotter/application/views/render/sample.py` (the
  `io=` segment), `promptpotter/application/views/measurement_log.py` (the three token fields and
  `rate_priced_usd`), `promptpotter/connectors/protocol.py` (the `reported_keys` docstring),
  `promptpotter/application/maintenance/steps.py` (one `Step` and its translator), `tests/rules/test_l4_proxies.py`
  (one clause deleted), `tests/edges/test_landing.py` only where a builder call must re-point,
  `docs/concepts/l4.md` and a layer `CLAUDE.md` only where a line names the `cost` report key.
Beside them `BASELINE` and regenerated files.

## Symptoms

New, read at `1b773950f` (cite by def):
- a. `domain/records/run_phase.py::RunPhaseRecord.spend` → `spend_rollup.py::StopSpend.spent`: a stop banks a whole
  `SpendRollup`. Its comment says "The run's facts, banked: a read meters them (`metered`), so no word is banked":
  the words were taken off the record once; the fold was left on it.
- b. `application/views/readout.py::_handle_run_phase` renders `record.spend` (the banked copy), then
  `_stop_digest` renders `self._campaigns.spend(hop, LEDGER_SPEND).spend`, the live fold: two reads of one value
  in one handler.
- c. `application/session.py::run_stop_record` reads `LEDGER_SPEND` only to file it.
- d. `tests/journeys/test_spend.py` (the metered-account rule) parses the banked stop and reads `stop.metered.bill`:
  the judge's one reader of the copy. `scripts/offline_run.py` reads only that a stop's `spend` is there.
- e. `application/maintenance/steps.py`, the wiped-cycle step's `spent()`: reads `spend.spent.total_used_usd`,
  `.total_rate_priced_usd`, `.unpriced_tokens` off old lines. It stands earlier in `STEPS` than your step, so it
  reads the shape its own key left: not yours, never edited.
- f. `spend_rollup.py::SpendBucket.bank`: a part whose price is unknown marks its sum (`incurred_unpriced_tokens`,
  `unpriced_tokens`) only `if in_tok or out_tok`. One that counts no token adds nothing and marks nothing: the sum
  reads exact. Readers of the token count as the mark: `SpendRollup.search_incurred_usd`, `MeteredSpend.of`,
  `BilledSpend.of` (`bill_is_floor(...)`), `HeadToHeadVerdict.tsx` (`b.incurred_unpriced_tokens > 0`, the one
  place a browser decides a floor).
- g. The incurred figure is served plain everywhere (`KindSpend.incurred_usd_text`,
  `MeteredSpend.incurred_usd_text`, `ansi.py::render_run_spend`, `render_spend_breakdown`), marked or not; only
  the bill is worded `≥`. `HeadToHeadVerdict.tsx` derives "at no price: cost unknown" itself, off a raw bucket.
  Read at `6638a4e28`, these print or sum a rollup's money with no mark read at all:
  `SpendRollup.billed_beside_incurred` (the completion box, `views/render/phase.py`), `render_spend_breakdown`'s
  `row` (a kind's bill too), `KindSpend.billed_usd_text`, `served_dashboard.py::SpendByRound.of` (a round's bill
  by kind), `application/evidence/read.py::_spend_to_round` (`total_used_usd`, "the bill through round"),
  `application/head_to_head_price.py` (an optimizer round's price off `by_kind["optimizer"].incurred_usd`, summed
  and divided).
- h. `infrastructure/data_root.py::CHARGES` is `FoldedLines(charge_book_fold, Money)` and `Money.banked` is a
  `dict[int, SpendRollup]` ("On a ledger: …"): the `charges` digest hashes a ledger fold's in-memory value, so a
  fold's reshape moves the landing key with no stored byte moved (the planner's trial). Suspected root: a folded
  kind hashes its lines' shapes, not its fold's. NOT yours: one line under Symptoms in the report if you confirm it.
- i. `presentation/cli/commands/launch.py`: the CLI's `data` dumps `ended.spend.model_dump()`, the raw rollup,
  where every other door serves `MeteredSpend`. After link 2 its dump carries the count. Not yours: Symptoms.
- j. `tests/journeys/served_leg.py`'s row-spend rule (landed with h16d link 1) reads a floor only where an unread
  bill's line "sent tokens" (`input_tokens + output_tokens > 0`): the old mark's rule. Link 2's first step counts
  what it would contradict. It reads the ACCOUNT's side (a tree row's Spend), which is chain r16g's: unedited
  by the freeze and by you.
- k. Link 3's unknown older row keeps its old `cost` in `rate_priced_usd`: the field's name says "priced at our
  rate" and the value is a floor no rate priced. One line under Symptoms in the report, with the def a reader
  would need to tell them apart.

Taken over from r16e's brief, for link 3 (cites at `bed146c05`; numbered as there, since link 3's text names them):
1. `application/inner/spawn.py:374`: "No `step_tokens`: every call was billed as it settled, and returning it
   bills the cell twice." The second half is false: `infrastructure/backend.py:478-481` admits nothing for a
   connector whose `cell_bound` is `None` (`sample_measurement.py:268-272`; the recursion's `holds_own_sends` and
   `sent_spend_bound=None`, `spawn.py:444,448`), so nothing closes on the reply's usage.
2. `domain/l4/proxies.py:66-76`, `:87-94`: `cost` and `tokens` ride the report (`_FACT_OF_KEY`,
   `INNER_REPORTED_KEYS`) from `InnerCellFacts.sent_usd` / `.tokens` (`inner_facts.py:58-61`, set at
   `proxies.py:207-208`): one sum over reported and our-rate bills, with no price read.
3. `domain/fitness_fold.py:86-89`: a report's numeric key answers a core channel the core reader could not
   (`setdefault`), and `application/scoring/evaluators.py:93-94`, `:135-137` let a reported key shadow a core term
   (`REPORTABLE_CORE_TERMS`, `feeds=_CORE_TERM`). `connectors/protocol.py:280-282` words it: "a core channel no
   node usage answers (an L4 cell's inner spend)". One user.
4. `application/scoring/walk.py:418` replays what the row's `step_tokens` hold; an outer row holds none, so its
   replay files no part and no meter.
5. `infrastructure/data_root.py:336` hashes `FILED_ROW`; `infrastructure/store/measurement_archive.py:149-156`
   reads stricter than that (`read_inner_report`, `proxies.py:114-121`); `scripts/build_specs.py:119-131` hashes
   `kinds`, `members` and `commands`, and no part names a connector's report.
6. `tests/rules/test_l4_proxies.py:132-143` pins the replaced mechanism (`cell_channels_of(row, None)["cost"]` off
   the report).
7. A ledger's `sample_scored` line holds the same report (`domain/scoring.py::LEDGER_PIPELINE_KEYS`), so the old
   shape lies in two homes: warm archive cells and ledgers.
8. `domain/spend.py:68-72`: `TokenAccount.from_step_tokens` sums every entry as a reported count, and
   `StepUsage.tokens` defaults to zeros (`:93`; `unreported_attempts` `:107`). So a step whose every attempt left unreported (a backend's 5xx,
   `unreported_attempts` above 0 and no count) reads `0` tokens, not none, in seven readers: through
   `from_step_tokens`, `fitness_fold.py:39-41` (the `tokens` channel), `potter/dispatch/injections/panels.py:489-490`
   (`0k tokens` in an optimizer prompt), `formula/compiler.py:238-240` (`input_tokens` / `output_tokens` in a
   formula), `dashboard_fold.py:76`, `TokenAccount.from_rows` (`spend.py:75-78`); read off the step,
   `views/render/sample.py:63` (`io=0/0`) and `views/measurement_log.py:117-119`. `unreported_attempts` has one
   reader (`sample_measurement.py:213`) and no writer in the repo, so no leg holds such a step today.
9. `formula/compiler.py:244-245` filters a report's keys by `CELL_TERMS` ("a key naming a core term answers that
   channel alone") and `fitness_fold.py:89` binds a report's key by `setdefault`: both exist for Symptom 3's
   carve-out alone.
10. `domain/fitness_fold.py::_step_cost` (`:34-36`) sums `bill_or_rate_usd(cost_usd, rate_priced_usd)` and
    `views/measurement_log.py:121` hands `rate_priced_usd` on (`domain/cell_rows.py:155-158` serves it as a plain
    dollar text): a floor filed in that field is served as an exact figure. The one `≥` wording keys on a
    rollup's `unpriced_tokens`; no reader keys on a step.

## What the planner trialled (desk, a scratch worktree of `1b773950f`, nothing committed, no leg run)

`python scripts/build_specs.py`, three states, the landing key file diffed each time:
- **link A's tree:** `unchanged promptpotter\infrastructure\landing_key.json`, key `c9db3e7966ec41bb`.
- **`StopSpend.spent` deleted, nothing else:** the key moves (`cf6a7fa8e3b9c031` there) and the file's only other
  diff is three digests: `cycle ledger`, `draft ledger`, `workspace ledger`. All three are one holder: each ledger
  kind hashes the record union (`file_kinds.py::LEDGER`), and `RunPhaseRecord.spend` is in it. `charges`,
  `cycle export` and `draft export` did NOT move.
- **then r16e's runner's throwaway on top** (`SpendBucket.unpriced_tokens` renamed, a wire field moved): the key
  moves again and the diff is three digests: `charges`, `cycle export`, `draft export`. So with the stop out of the
  way a WIRE mark still moves three kinds: `charges` by Symptom h (no byte), the two exports by real bytes
  (`PromptExport.spend`). Those three are link 2's key move.
- **the throwaway reverted, two private counts on `SpendBucket` instead** (`PrivateAttr`): the key is unmoved,
  and a count of 3 reads 3 after a pickle and a deep copy but 0 after `model_validate(model_dump())`: an off-wire
  count is lost by every wire copy, which is why the lead ruled it onto the wire.
- **Which legs hold a part at no price** (a read-only walk of the desk's stored legs, 284 homes; each `sent`
  `token_usage` line joined to its bill on the account's book): no `unread` bill's line counts a token in any
  home; `potter/capped-unmeasured` holds 35 `unread` bills on lines that count none, `capo/interrupted-twice`
  holds 1. So the old mark (tokens above 0) fires on no leg today, and link 2 shows on those two. Which KIND those parts
  are filed at was not read: link 2's first step prints it.
- **The freeze's judge hunks** (on release/next + link A + the judge commit, in a scratch worktree):
  `served_leg.py::round_bills_as_filed` drops its token clause and `test_spend.py`'s metered-account rule drops
  its read of `stop.metered.bill`; ruff clean, the journeys collect. **The lander built it** (on the base's tree): the rule reads every leg, and with its token clause gone
  `test_a_rounds_bill_is_what_its_own_sends_filed_as_billed` fails alone among the bill rules, on the three
  homes the walk above names (`capo/interrupted-twice`, its `/new`, `potter/capped-unmeasured`). That is link
  2's judge: red at base, green after it.
- **Stored exports by version** (the same 284 homes, all written by a current build, so this says nothing of
  an older home): 412 `export.json`, every one `artifact_version` 9. No real home was read.
  `EXPORT_ARTIFACT_VERSION` has read 9 since 2026-11-14 and the first row of `STEPS` landed 2026-12-04, so every
  step so far walked version-9 exports and none read or moved a version (`git grep artifact_version --
  promptpotter/application/maintenance/steps.py` prints nothing). No file under `tests/` is named `export.json`:
  whether a committed step home holds one is yours to print. **The lander's evidence:** the desk's real home
  landed at `c9db3e7966ec41bb` with all 10,826 stored files proved, `export.json` among them (a `keepsake`
  under `Leaf.REPORTS`, `infrastructure/store/layout.py`), so no export below version 9 stands in it.
**A home does hold a fold's value beside its lines:** a fold checkpoint (`read_model.py::_CheckpointedTail`,
kind `fold checkpoint`, a cache: "folds this process pickled, by their ledger's file_sig and code") pickles a
ledger fold's state, `Money.banked`'s rollups among it. Its code key hashes every `.py` of the package
(`read_model.py::_code_key`, read, not run), so a checkpoint an older build wrote is refolded by yours: link 2's
decision 7 prints it.
Read, not run: `StopSpend.counted_words` and `meter_lines` read `cycle`, `campaign`, `cap`, `share`, `meter` alone;
`StopSpend(` is built at one site (`session.py::run_stop_record`); `.metered` on a stop is read at two
(`ansi.py::render_run_spend`, `tests/journeys/test_spend.py`); `StopSpend` is in no generated TS type;
`CampaignStore.spend` takes `moment=` (`served_dashboard.py` passes one); `PromptExport.spend` has no reader of
its fields in `promptpotter/`, `webapp/`, `scripts/` or `tests/`.
**NOT trialled:** the readout's read where a cut filed its parent's stop; any of the three steps over a home (the
export's derivation from its ledger least of all: its check is what keeps it honest); any leg built; link 2's
readers; P and the surface ledger's rows. r16e's planner's trial of what is now link 3 follows, on an older base: its figures are the
expectation, your run is the measurement. Treat a prediction the build contradicts as a stop, never as a number
to match.

### r16e's planner's trial of link 3 (verbatim; "link B" there is link 3 here, "link A" is landed)

- **The freeze applies.** `git cherry-pick -n ea9473a9c` on `e8083b394`: `scripts/offline_run.py`,
  `tests/journeys/served_leg.py` and `tests/journeys/test_served_leg.py` apply clean; the one conflict is
  `scripts/complexity_ledger.py::BASELINE` (`test_lines`, `test_facts`), the lander's to regenerate.
- **Keys.** The trial's own are two landings old and are quoted nowhere. At `bed146c05`: L and the `STEPS` tail `034ec823d1dd4519`, P `SERVED_CONTRACT c9fc8a09971cea9f`.
  Print yours (WAITS-ON) and use those.
- **Link B's edits alone** (`spawn.py` returns `step_tokens` off `result.spend.by_node`; `cost`, `tokens`,
  `sent_usd` and `InnerCellFacts.tokens` gone; `emit_replayed_step_tokens` files a step with `unreported_attempts`
  unread): `build_specs.py` prints the landing key **unchanged** (the stop, reproduced); `--digests` all six equal;
  `python scripts/build_ts_types.py` prints `types.generated.ts` and `served_contract.py` unchanged.
- **`potter/l4-replayed`, one child leg run by hand both sides, read by the judge's arithmetic** (§ Proof scripts 1):

  | | cells replayed | `replayed` parts | metered, by read | metered USD | inner bills (the book) |
  |---|---|---|---|---|---|
  | base | 5 | 0 | none | 0 | $0.0036 |
  | link B | 5 | 15 | `reported` 15 | $0.0036 | $0.0036 |

  Each outer row holds three steps (`llm_only`, `l1_critique`, `l1_generate`: 2,000 in / 400 out and $0.00036 on
  each optimizer node, $0.0 on `llm_only`). The first campaign files **no** `token_usage` line on either side: no
  cell is billed twice. A row's `config_key` (`a8493d2c17a0d08dee0a59bf9e3de179`) and the outer's root cycle
  (`cycle_003b8171a234`) are equal both sides: a row banked before is still the row a later campaign replays.
- **The holdout itself, over the hand-run homes** (`python -X utf8 -m pytest tests/journeys/test_served_leg.py -q
  --entry potter=<a home laid out <home>/potter/l4-pin, <home>/potter/l4-replayed>`): under link B's tree all 28
  facts pass on the link-B homes, `test_a_replayed_outer_cell_is_metered_at_its_inner_bill`,
  `test_a_cycle_rows_spend_is_what_its_own_ledgers_sends_filed` and `test_a_sends_parts_are_each_its_own_bill`
  among them. The BASE-built homes read by link B's tree with no step: every fact errors at setup,
  `FileUnreadableError … cells\a8493d2c17a0d08dee0a59bf9e3de179.jsonl is unreadable by this build (the line at
  byte 0: KeyError: "the recursion's cell report declares no cost, tokens")`. That is r16b's stop, measured, and
  what link B's step exists for.
- **The key, in three states, with a throwaway `reports` part in `landing_key_table`** (the roster and the two
  models' schemas under one name; not the declaration link A builds): the key moved with the part alone (the
  `key` line and the new part were the file's only diff) and moved again with link B's reshape (the part's one
  digest alone). Your keys differ; the two moves are the point.
- **An older row's bill, rebuilt from its inner run's own ledger (the translation link B's step makes).** r02b
  laid an inner campaign in its asker's tree: `<home>/.inner/<outer campaign>~<outer cycle>/<workspace>/campaigns/
  <the row's inner_campaign>/cycles/*/.runtime/cycle_events.jsonl`. § Proof scripts 2 over the base-built
  `l4-replayed` home: for each of the 5 outer rows, that ledger's `sent` `token_usage` lines, summed by node and
  joined to the account book's bills by `hold_id`, give `llm_only` 39,474 in / 29,488 out at $0.0, `l1_critique`
  and `l1_generate` 2,000 / 400 at $0.00036 each (the first row): **exactly the three steps a fresh link-B row
  files**. Per row the rebuilt bill equals the row's old `cost` ($0.00072) and the rebuilt tokens equal its old
  `tokens` to the token (73,762; 84,878; 74,549; 77,354; 79,724). Every bill read `reported`. So the money is not
  lost: the inner ledger and the book hold every bill, and the row's `cost` was a copy of their sum.
- **The mark for a row whose inner ledger is gone, landed by hand and replayed** (one step under `terminal_node`,
  `unreported_attempts: 1`, the old `cost` as `rate_priced_usd`, no count): the link-B tree's `l4-replayed` leg
  over that home replays 5 cells and files 5 `replayed` parts in each new campaign, every one metered `unread`.
  No row reads degraded. The readout prints such a row `[l1_c] io=0/0`: Symptom 8, seen, and link B's decision 6
  mends it.
- **The committed step home holds both kinds.** `tests/edges/step_homes/88d7a519e9b05eae/` holds two outer ledgers
  whose rows name inner campaigns (`tokens` 4,800, 16,340, 17,158), the account book (218 bills), and the inner
  trees of two of them (`justlogic.d234__09dee648ff67`, `…__212392cf2ab3`): the same reader rebuilt those two rows
  to their figures (17,158 tokens, 4,800; each $0.00072) and found no tree for the rest. Read as committed, not
  walked. The base-built home's 5 warm archive rows each name a campaign with exactly one inner tree. The reader
  summed one tree, one book and `reported` bills alone: several trees, a tenant's own book, a hold with no bill
  and a rate-priced bill were NOT trialled (decision 5 rules each).
- **`potter/l4-pin`, both sides, through the gate's own comparison** (`offline_legs.py::trace_moved`,
  `derived_moved`, `moved_entries`): decisions UNMOVED; `requests (4 of 5)` MOVED; derived MOVED `dashboard.json`,
  `readout.log`, `rounds/round_0000.json`, `round_0001.json`, `round_0002.json`, `served.json`. The request move is
  one thing: `potter/dispatch/injections/panels.py:489` prints a cell's `Nk tokens` from its `step_tokens`, so the
  outer's optimizer prompt gains that figure per cell (10 hits of `[0-9]+k tokens` under the leg's `requests/`
  after, 0 before). **Every moved derived entry, classed** (path less its indices): in `rounds/round_*.json`,
  `sheets.cells.*[].pipeline_data.cell_report.cost` and `.tokens` gone, `…pipeline_data.step_tokens.<node>.{input,
  output, estimated, cost_usd}` come, `folds.*.tokens` null → an account; in `dashboard.json`,
  `…candidates[].reading.tokens` and `.reading.prefix` null → read, `current_round.candidates[].samples[].input_tokens`
  and `.output_tokens`, and the two nodes' `input.template_fields.problem_description` (the prompt, by the token
  figure); in `served.json`, `ray[].rows[].row.said.detail` and the same two prompt fields; `readout.log`'s cell
  lines gain their `io=` segments. No entry named `spend` moved in any file.
- **`tests/rules/test_l4_proxies.py`** under link B's edits: the one clause of Symptom 6 fails (`KeyError: 'cost'`).
- **NOT trialled:** link A's declaration and the model `read_inner_report` proves by (the key was moved by a
  throwaway part alone); either step and the translator as a `STEPS` row; `tests/edges/test_step_homes.py` over
  the new steps; `gate.py --changed`, the full gate, `--against`; decision 6's def and its seven readers; the rebuild as a step (the planner ran it as § Proof scripts
  2, a reader that writes nothing), over the committed step home, or for a campaign id under two askers;
  `l4-authored`,
  `l4-forked-resumed` and the nested entry's L4 leg; any non-L4 leg; a rate-priced or unpriced inner node (no leg
  holds one); the carve-out's deletion; ledger lines translated. Treat a prediction the build contradicts as a
  stop, never as a number to match.

## Link 1 [L: one move, a translating step]. A stop files what it read; its ledger's fold is read, never filed

**The decision.**
1. `StopSpend` loses `spent` and `metered`, and its comment. It keeps `meter`, `cycle`, `campaign`, `cap`, `share`,
   `counted_words`, `meter_lines`. Its name still says its contents (a stop's spend: the counts and caps it stopped
   on); if you find it does not, rename it with a grep for a collision.
2. `session.py::run_stop_record` no longer reads `LEDGER_SPEND`.
3. **The readout's stop line reads the fold, once.** `readout.py::_handle_run_phase` hands `render_run_spend` the
   stop and `MeteredSpend.of(<the cycle's LEDGER_SPEND rollup>, stop.meter)`. The rollup is the one `_stop_digest`
   reads in the same handler: ONE read serves both (Symptom b), never two. **The fold is read at the hop whose
   ledger the record was filed on.** Where the projection is fed live (`ReadoutProjection.feed`), `moment=None`
   IS the ledger as it stood at that record: build no moment plumbing. The one case to read before you edit: a
   cut files its PARENT's stop once the job has moved onto the fork (`session.py::run_stop_record`'s caller), and
   the handler reads `self._bound.hop`. Print which hop the banked copy summed and which hop your read sums on
   that record; they must be one.
4. **The step** (`steps.py::STEPS`, from the tail at `<BASE>` to the key `build_specs.py` writes): in every ledger of
   the three kinds (`cycle ledger`, `draft ledger`, `workspace ledger`; inner trees' ledgers are cycle ledgers under
   `.inner/`), each `run_phase` line that holds a `spend` drops `spend.spent`. Nothing else on the line moves. It
   counts lines and ledgers on `tree.did`; a second walk counts nothing. A `spend` that holds no `spent` and is no
   `null` is the new shape (already walked); a `spend.spent` that is no mapping refuses the landing, named. Walk a
   ledger's lines as the newest step that mends one does (`tree.lines`; `_mend_ledgers` is an older layout's, by
   its file name: read before you reuse it, and name the walker you took); it imports no live model.
   **No money is lost and the step says why in one comment:** the rollup was a copy of the ledger's own
   `token_usage` lines priced off the book, both still in the home.
5. **No judge hunk.** `tests/journeys/test_spend.py`'s metered-account rule still parses the banked stop
   (`StopSpend.model_validate`) for `stop.cycle.unreported`: that stays true of the new shape. Its bill it reads
   off the served dashboard since the freeze (WAITS-ON).
**Owns:** `StopSpend.spent`, `.metered` (holders by `git grep -n "StopSpend\|\.metered\b" -- promptpotter scripts
tests webapp/app webapp/lib webapp/components`: `session.py`, `ansi.py`, `records/run_phase.py` (the field's type,
unedited), `test_spend.py`); `render_run_spend` (one caller, `readout.py`).
**Probes:** `git grep -c "spent: SpendRollup" -- promptpotter/domain/spend_rollup.py` 1 → nothing; `git grep -c
"LEDGER_SPEND" -- promptpotter/application/session.py` 2 → nothing; `git grep -c "LEDGER_SPEND" --
promptpotter/application/views/readout.py` 2 → 2 (one import, ONE read); `git grep -n "SpendRollup\|SpendBucket" --
promptpotter/domain/records` nothing → nothing, and after: `python scripts/build_specs.py`, then `git diff --
promptpotter/infrastructure/landing_key.json | grep '^[+-] '` prints the `key` line and exactly `cycle ledger`,
`draft ledger`, `workspace ledger`.
**Proof:**
1. The key diff above, printed. A fourth digest is a stop.
2. **Every readout reads as it did.** `python scripts/gate.py --changed`; then, on one leg that stops twice in one
   ledger (`potter/l4-forked-resumed`, or name the one you used) AND one whose stop a cut filed (`rebased`), each
   built at `<BASE>` in a kept home and at this link: each `readout.log`'s `spend:` lines, both sides, equal to
   the byte. A line that differs only in a USD's
   last digits is the last-digit symptom (§ RUNS BESIDE, r16f): compare cold copies, then say which it was.
3. **The step, by the real door**, over a copy of that kept base home: `PROMPTPOTTER_HOME=<copy>/data python -m
   promptpotter land-data --dry-run`, then `land-data`; print the landing line; then `grep -rc '"spent": {' <copy>`
   over its ledgers prints 0, and this link's build reads the home (its readout re-renders, or `python -m
   promptpotter evidence` on one campaign: print the command and that it exits 0). A second walk counts nothing.
4. `tests/edges/test_step_homes.py`, `tests/edges/test_landing_steps.py`, `tests/edges/test_landing.py` green (the
   committed homes `437e5045d3700d5a` and `88d7a519e9b05eae` hold `run_phase` lines with `spent`: print what the
   step counts there); `python scripts/offline_run.py --digests` equal; `python scripts/build_ts_types.py`
   rewrites nothing (print it; a rewrite names P old → new and why).
**Stop-if:** a reader of the banked rollup the census did not name (a webapp file, a served model, a script); a
stop's line reads another hop's fold than the banked copy summed, or either leg's lines differ by more than the
last digit; a fourth digest moves; a decision or a request moves on any leg.
**Keys:** L one move (the three ledger digests, one holder). P unmoved expected. T, B, estimator unmoved. Legs:
all `UNMOVED; derived UNMOVED`, but a leg's filed `run_phase` line, if a trace reads it, less its `spent`: print it.

## Link 2 [L: one move, a translating step; P: one move]. A part at no price is counted as a part, on the wire, and every `≥` over a rollup reads that count

**The lead's ruling (2026-12-16), which this link builds:** the mark is ON `SpendBucket`'s wire, so every copy of a
rollup carries it: the export, the CLI's `data` dump (`launch.py`) and the raw `spend` in a head-to-head row
read it as the served reading does. An export that shows a floor as exact is the costliest kind of bug here. The
export's reshape ships one step; where the home holds the ledger the step derives the count from it, else the
export's spend reads unknown, never exact.

**First step, before any edit: what the old mark missed, counted.** Over every leg home the base's `offline-run`
built, per leg: the `token_usage` `sent` lines whose bill on the account's book reads `unread`, split by whether
the line counted a token, and the same for replays. **The planner's count over the desk's stored legs (284
homes): no unread line counts a token anywhere; `potter/capped-unmeasured` holds 35 that count none and
`capo/interrupted-twice` holds 1.** So those two legs are where this link shows: their bill and incurred figures
gain `≥`, and `served_leg.py::round_bills_as_filed` (every leg) is red on exactly them at the base and green
after this link. **What stays half-built is the ACCOUNT's side (r16g):** on those same legs the tree row's Spend
and the account's lines keep reading plain, and `row_spend_is_its_own_filed_bill` (which kept its token clause)
expects exactly that, so it is green before and after.
**Print, per leg: the parts at no price BY KIND (the kind the fold files each at), and the `sent` lines that
hold no bill at all** (`money_fold.py::_filings` reads those `unread`; the judge skips them). Print your counts
beside the planner's. **The stop is on the account, and only this:** a leg whose ACCOUNT holds a bill at no
price on a line that COUNTS a token (the planner: none in any home). There the account's side already reads
`≥` and the row rule reads a floor: named in the report, and a STOP only if the row rule is red on it at the
base. A leg outside the three homes that holds a part at no price is named too: the bill rule's red would name
it at the base, and it did not.

**The decision.**
1. **`SpendBucket` counts each part it banks at no price, on each side it marks today** (billed; incurred),
   whether or not the part counts a token: two wire fields, beside the two token counts, which stay as figures.
   `SpendRollup` totals the billed one as it totals `unpriced_tokens`. `absorb` and `_retotal` carry them. **The
   count admits "not counted"** (`None`): only this link's step ever writes it, a live fold always counts, and a
   sum with a `None` is `None`. Name the fields by what they count, after a grep for a collision.
2. **One reader a side, on the bucket** ("this bill is a floor", "this incurred sum is a floor"), one over a set of
   buckets where `MeteredSpend.of` and `BilledSpend.of` need it, each ending in `spend.py::bill_is_floor`: a count
   above 0, or not counted, is a floor. **Every reader of a rollup's
   floor goes through them, and none reads a token count as the mark:** `SpendRollup.search_incurred_usd`,
   `MeteredSpend.of`, `BilledSpend.of`. **The browser decides no floor:** `HeadToHeadVerdict.tsx`'s
   `b.incurred_unpriced_tokens > 0` goes, and no TS compares a count (a `null > 0` is false: a not-counted floor
   would read exact).
3. **Every figure a person reads off a rollup is worded once, by the server, through ONE def.** Where a side is a
   floor the figure is `bill_text(<usd>, floor=True)`, on the bill and on the incurred sum alike, per kind and in
   total: `KindSpend`'s and `MeteredSpend`'s served texts (`billed_usd_text` and the incurred one),
   `ansi.py::render_run_spend`'s `incurred …`, `render_spend_breakdown`'s `row` (both figures),
   `SpendRollup.billed_beside_incurred` (the completion box), `SpendByRound.of`'s `readings`. How the served
   models hold it is yours under three rules: no served field without a reader; the webapp derives no wording
   the server can serve; the floats stay as they are. `HeadToHeadVerdict.tsx` prints the served worded figure
   for its kind (and its "at no price: cost unknown" clause, if kept, is a served text: served where that row's
   other worded figures are), and reads no raw bucket for a floor.
   **The two readers that do arithmetic on a floor** read the same def and never sum a floor as a figure:
   `head_to_head_price.py::optimizer_round_price` **never drops a floor round** (the lead, 2026-12-16: dropping
   one biases the price low and hides the round). A price computed over any round whose optimizer incurred side
   is a floor is itself a floor: `OptimizerRoundPrice` says so, and it reads `≥` wherever the price, or an
   arm's or a head-to-head's price built on it (`_arm_price`, `HeadToHeadPrice.usd_text`), is worded. The
   floats stay: `check_cap_funds_round` reads `held.usd` to refuse a mint (an admission), and it must read the
   same number before and after. Print every reader of the price onward and what each does with the mark; one
   that admits or refuses on the mark is a stop.
   `evidence/read.py::_spend_to_round` hands its reading a floor as a floor, and `evidence/subjects.py`'s
   `spend_to_round_text` (its one worded consumer) words it by the def; the float stays.
   **Then grep once more:** `git grep -n "total_used_usd\|total_incurred_usd\|total_rate_priced_usd\|\.incurred_usd\b\|\.used_usd\b"
   -- promptpotter`, every hit classed in the report: a def of the rollup; an older step (unedited); a
   `UserSpend` read (the account's side: r16g's, unedited; `answers.py`, `money_text.py`); a bench bucket's
   budget sum (`bench/line.py`: print what a floor does there, edit nothing unless it prints a figure); or a
   reader worded by this decision. A hit that prints or sums a rollup's floor and is in no class is yours.
   **The new wire counts have no webapp reader**, by design (the export and the CLI's dump read them): print
   `scripts/complexity_ledger.py`'s `p_served` and `p_unread_fields` before and after; a raise edits the
   baseline with that reason in the commit body. Never build a reader to keep the row flat.
4. **Every wire copy carries the count; census them.** `git grep -n "SpendRollup\b" -- promptpotter scripts` and
   print each site that files, serves or dumps a rollup (`PromptExport.spend`; `head_to_head.py`'s `spend`;
   `launch.py`'s `ended.spend.model_dump()`; `stop.py`'s `spend`) with what a reader of it sees for a floor. One
   that drops the count is a stop.
5. **The export's reshape.** `domain/export.py::EXPORT_ARTIFACT_VERSION` 9 → 10 (`parse_prompt_export` reads the
   version before the shape, so a reader outside meets a version mismatch, never a missing key). The doc that
   describes `export.json`'s `spend` to its reader (`views/render/export.py`'s text, `docs/`) says what the two
   counts mean and that "not counted" reads as a floor: only where a line already describes `spend`.
6. **The step** (`steps.py::STEPS`, from link 1's key to the key `build_specs.py` writes; `_mend_export_benches`
   walks the same files): every `export.json` of a cycle and of a draft gets `artifact_version` 10 and, on each
   bucket of `spend.by_kind` and on the rollup's total, the counts:
   - **Derived where the home holds the ledger.** The export names its own `campaign_id` and `cycle_id` (a
     draft's too): that cycle's ledger is the one read, never a path guess. Its spend is that cycle's line with
     its L4 inner cycles (`cycle_state.py::LEDGER_SPEND`: the cycle, its parents up to each cut, each one's inner
     trees). The step joins those ledgers' `token_usage` lines to the account's book (a `sent` line to its bill
     by `money.hold_id` and part; a `replayed` line to its `replay_metered` by `money.replay_id`), as link 3's
     rebuild joins an inner ledger. **A part's kind is the fold's, spelled again in the step:** the kind of its
     booked price; and an inner (L4) ledger's part is filed at the kind of the first spawned hold above its
     call, as `money_fold.py::_filings` walks it (`_root_kind`). Read those two defs before you write the join; a
     step that files an inner part at the inner line's own kind fails its check on every L4 export.
   - **The export's own figures are the check, then the counts are filed.** Per kind, the joined lines' billed
     `input_tokens` and `output_tokens` equal the bucket's exactly, and its `used_usd`, `rate_priced_usd` and
     `incurred_usd` each within `spend.py::USD_RESOLUTION`'s value (spelled in the step). Every kind passes: each bucket's two counts are the
     joined parts at no price (billed: a `sent` line whose bill reads `unread` or whose hold holds no bill;
     incurred: those and a replay metered at no price), and the total is their sum. This is a measured value.
   - **Else not counted:** no ledger in the home, a parent or inner tree gone, or any kind failing its check: every
     count on that export is `null`. Its figures stay; every reader words them `≥` (decision 2). Never `0`.
   - **The landing line counts each kind per home** (`tree.did`): exports derived; exports not counted, split by
     why (no ledger; a check failed, each named with both figures). The door runs no step on a home already at
     the new key, which is the whole reason a second walk counts nothing: say so, and build no second guard.
     **A new shape is a new version, and the step translates exactly what the leaving key's reader accepts:**
     `domain/export.py::parse_prompt_export` reads `artifact_version` first and refuses any but
     `EXPORT_ARTIFACT_VERSION` (`ExportVersionError`), 9 at the key the step leaves. So the step translates
     version 9 to 10; your reader reads 10 alone; an export at any other version refuses the landing, named, as
     today's reader refuses it (run `parse_prompt_export` on a version-8 text at `<BASE>` and print the refusal).
     The translator is spelled in the step and imports no live fold. **No new step home:** print each committed
     home's exports by `artifact_version` and what the walk counts there (the planner found no `export.json`
     under `tests/`; if none holds one, the step's only proof over stored bytes is proof 3: say so).
   - `charges` moves in the same key by Symptom h (its fold's `Money.banked` holds rollups) with no byte moved:
     the one step covers it; say so in the step's comment.
7. **A fold checkpoint never hands back a rollup of the old shape.** A ledger fold's state is pickled to a home
   (`read_model.py::_CheckpointedTail`; kind `fold checkpoint`). Print what keys a checkpoint to the code that
   wrote it (`_code_key`: every `.py` of the package, by the planner's reading) and that this link's edit moves
   it, so a checkpoint `<BASE>` wrote is refolded by your build. A print, not a stop.
**Owns:** `SpendBucket` (two fields, `bank`, `absorb`), `SpendRollup` (the total, `_retotal`,
`search_incurred_usd`, `billed_beside_incurred` and its caller `views/render/phase.py`), `MeteredSpend.of`,
`KindSpend.of` (`billed_usd_text`, the incurred text), `BilledSpend.of`; `render_spend_breakdown`'s `row`;
`SpendByRound.of`'s `readings`; `head_to_head_price.py`'s read of a kind's `incurred_usd`;
`evidence/read.py::_spend_to_round`; `bill_is_floor` (its four account-side callers read `UserSpend`: r16g's,
unedited, so its parameter keeps a name true of both: a count); `EXPORT_ARTIFACT_VERSION`; `tests/factories.py`'s builder that sets
`incurred_unpriced_tokens` to make a floor.
**`search_incurred_usd`'s holder, read and not edited:** `application/bench/line.py::bank_campaign_result`
(`search_usd=`), which banks a campaign's result; a `None` there is worded by `domain/bench.py`'s cost absence
`unpriced_tokens` ("search tokens unpriced"). After this link a search part at no price that counts no token
makes it `None` too: a cost-per-lift reading goes from a figure to unknown on such a campaign, and no optimizer's
decision reads it (print the readers: `git grep -n "search_usd\|UNPRICED_TOKENS" -- promptpotter`; one that
steers a round is a stop; `run_standing.py` and `domain/bench.py` word it). The absence's word says "tokens"
where the part counted none: its value is a banked result's, so it is not renamed here; one line under Symptoms.
**Probes:** `git grep -n "unpriced_tokens" -- promptpotter/domain/spend_rollup.py` after: the two fields, `bank`'s
two adds and `_retotal`'s sum, no `bill_is_floor(` and no `any(` over them; `git grep -c
"incurred_unpriced_tokens > 0" -- webapp/components` 1 → nothing; `git grep -c "EXPORT_ARTIFACT_VERSION = 10" --
promptpotter/domain/export.py` nothing → 1; `python scripts/build_specs.py`, then `git diff --
promptpotter/infrastructure/landing_key.json | grep '^[+-] '` prints the `key` line and exactly `charges`,
`cycle export`, `draft export`.
**Proof:**
1. The key diff, printed (the planner's trial: these three and no other). A fourth digest is a stop.
2. **A throwaway script, printed in the report, never committed:** through `SpendRollup.bank`, one billed part at
   `CallPrice(read="unread", usd=None)` counting no token beside one priced part. Print: the kind's bucket's two
   readers `True`; `MeteredSpend.of(...).bill` starts `≥`; its served incurred text starts `≥`;
   `search_incurred_usd` is `None` where the kind is a search kind; `BilledSpend.of(...).reading` starts `≥`; the
   same after `absorb` into an empty rollup and after `SpendRollup.model_validate(rollup.model_dump())` (the wire
   keeps it). Then the same part alone as a replay (`billed=False`): the incurred side `≥`, the bill plain. Then
   no such part: every figure plain. Then a rollup parsed from a wire whose counts are `null`: both sides `≥`. A
   plain figure on a marked side, or a `≥` on an unmarked one, is a stop.
3. **The step, by the real door, both ways.** Build `potter/capped-unmeasured`, `potter/l4-pin` (its export's
   spend holds inner parts: `null` counts on an L4 export whose ledgers are all in the home is a STOP, the kind
   rule is wrong) and one plain leg at link 1's commit in kept homes; copy each twice. Copy 1: `PROMPTPOTTER_HOME=<copy>/data python -m promptpotter land-data
   --dry-run`, then `land-data`: print the landing line; each export's counts beside the export this link's own
   build of that leg files fresh: **equal, key by key** (`capped-unmeasured`: a billed count above 0, the
   planner expects its 35 sends; the plain leg and `l4-pin`: every count 0, none `null`). A difference is a stop: the translator and the
   live fold disagree. Copy 2: delete the cycle's ledger first (or the account's book), then walk: every export
   not counted, `null`. No product door words a stored export's spend, so the throwaway of proof 2 reads it:
   `parse_prompt_export(<the file>)`, then `MeteredSpend.of(export.spend, <a meter>).bill` and its incurred text
   both start `≥`. Then `land-data` again on copy 1: no step runs (the home is at the key); print its line.
4. `python scripts/gate.py --changed` green but link 3's designed red (the bill rule's is green from here); `tests/edges/test_step_homes.py`,
   `tests/edges/test_landing_steps.py`, `tests/edges/test_landing.py` green; `python scripts/build_ts_types.py`'s
   diff, its `^[+-]` lines printed, P named old → new; `--digests` equal.
5. **Legs:** class every moved derived entry in the report. The classes: a bucket's or rollup's two counts come
   (every leg that serves or exports a rollup: `export.json`, a head-to-head row); a bill's or an incurred
   figure's text gains `≥` on a leg and kind that holds a part at no price (the planner expects
   `potter/capped-unmeasured` and `capo/interrupted-twice`; print the leg, the kind, the count); `export.json`'s
   `artifact_version`; **`search_usd` goes to `null`, its text with it, and a lift's cost reads absent as
   `unpriced_tokens`, on a leg whose SEARCH kind holds a part at no price** (the first step's print by kind
   says which: `bench/line.py::bank_campaign_result`, `run_standing.py`, `domain/bench.py`). An entry of any
   other class, or any decision or request, is a stop. (`a_cost_no_bill_can_be_is_kept_unread` reads
   `capped-unmeasured`'s bills, not a `≥`: no journey is expected red by this link. One that is: print its
   line and both readings and stop the link.)
**Stop-if:** a fourth digest moves; a rollup's wire copy drops the count; the mark needs a flag passed in from a
caller, or a second mechanism beside the two counts; a TS line that compares a count or words a floor; an edit
to `UserSpend`, `bill_paid`, `records/money.py` or a `bill_is_floor` caller that reads an account; the step must
read a file outside the home, or import a live fold; a derived export of copy 1 differs from the fresh one; a
the bill rule is still red after this link, or the row rule turns red; a head-to-head's price FLOAT moves on any leg, or
`check_cap_funds_round` reads the floor mark; a
decision or request moves on any leg.
**Keys:** L one move (`charges`, `cycle export`, `draft export`). P one move (the two counts on `SpendBucket` and
`SpendRollup`, the served worded figures). T, B, estimator unmoved. Surface ledger: `p_served`,
`p_unread_fields` printed before → after.

## Link 3 [L: one move, a translating step]. An outer row carries its inner run's bill as `step_tokens` (D3; turns the frozen red)

This is r16e's link B, as its two critiques left it, re-read whole against links 1 and 2. What changed: its
decision 8 is link 2, already built; decision 1 is rewritten on link 2's count (a node with a call at no price);
decision 5's rebuild files the same `unreported_attempts` a fresh step does; proof 2's base side is link 2's
commit. Everything else is r16e's text and stands: link 1 touches no line a row or a rebuild reads (a ledger's
`run_phase` lines), and link 2 touches no step (a rollup's buckets, an export).

**The decision.**
1. **`run_inner_cycle` returns `step_tokens`: one step per inner node that sent** (`result.spend.by_node`, a
   `SpendBucket` each; `bucket.sent`, or its billed count of link 2 above 0: a node whose only send closed unread
   at no token is a step too). Per node, its token counts as the bucket holds them, and:
   - every call reported its bill (`rate_priced_usd == 0` and link 2's billed reader says no floor): `cost_usd =
     used_usd`;
   - any call was priced at our rate, none at no price: the tokens and NO `cost_usd` (never the reported part
     alone, a smaller figure), and no `unreported_attempts`. What the row then holds is `_reported_usage`'s
     (`sample_measurement.py`, never edited): `rate_priced_usd` where the outer's pair for that node has a rate,
     and nothing where none has, which replays `unread` by `call_price`'s own fall-through;
   - **any call closed at no price** (link 2's billed count above 0): the tokens the bucket holds and NO
     `cost_usd`. **Where those calls counted no token** (the bucket's `unpriced_tokens` is 0: each left and
     reported no usage, which is what `StepUsage.unreported_attempts` counts) the step files `unreported_attempts`
     = that count: it says its bill is short (decision 6's first def), it replays `unread` (decision 4), and a
     step with no token at all is "no count" (decision 6's second def). **Where they counted tokens**
     (`unpriced_tokens` above 0) every attempt reported its usage: no `unreported_attempts`, as for a rate-priced
     node, and the row holds what `_reported_usage` makes of a cost-less step. A node holding both kinds cannot be
     told from the second by its bucket: say so under **For r16c** (its D6 records a banked answer's unread
     sends); build nothing for it. `sample_measurement.py::cell_billing` reads the field (`unread = any(…)`):
     print, as a fourth print below, that nothing closes on it for a connector that holds its own sends
     (`backend.py` admits nothing where `cell_bound` is `None`); if something does, stop, named.
   The comment "No `step_tokens`: … bills the cell twice" goes; nothing else in `spawn.py` moves. **First step,
   before any other edit, these prints:**
   - `domain/scoring.py::UNREAD_PIPELINE_KEYS` at your base: a `cell_report` or `step_tokens` in it is a stop;
   - on `potter/l4-replayed`'s first campaign, per outer row, the buckets' `sent_usd` summed beside
     `result.spend.sent_usd` and beside the book's bills for the inner campaign the row names. Unequal on any row
     (a resumed inner campaign whose earlier cycles the rollup leaves out, or a nested node under
     `spend.by_nested_node`): stop, named, with the figures;
   - on the same outer, `pairs` (`measure_sample`), then `_reported_usage` of one cost-less step per inner node
     under them, beside the inner book's `rate_priced` bills for the same tokens. Stop, named with the figures,
     where the stamp and the book disagree past `spend.py::USD_RESOLUTION` on a node whose calls were all
     rate-priced: the root is a row stamp re-pricing a connector that holds its own sends. No leg holds a
     rate-priced inner node: where the offline world cannot make one, print the stamp for a hand-built cost-less
     step and say the book side was NOT RUN;
   - what closes on a recursion row's `unreported_attempts` (`cell_billing`'s `unread`, above): nothing, or stop.
2. **`cost` and `tokens` leave the report**: `_FACT_OF_KEY`'s two rows, `INNER_REPORTED_KEYS`' two names,
   `InnerCellFacts.sent_usd` / `.tokens` and their two lines in `inner_cell_facts`. The `cost` and `tokens`
   channels answer off `step_tokens` (`fitness_fold.py::_step_cost`, `_step_tokens`), as for every connector.
   The landed report model (`proxies.py::InnerCellReport`) loses the two keys with them: that is this link's key move.
3. **The carve-out goes with its one user** (Symptom 3): the `feeds=_CORE_TERM` allowance in
   `connector_name_refusals` (`evaluators.py:137`) and its docstring clause, so a connector's reported key that
   names a core term is refused like any shadow; `REPORTABLE_CORE_TERMS` no longer describes its contents (the core
   terms still own their names at `evaluators.py:94`) and is renamed, its two holders with it, after a grep for a
   collision; the comments that word the carve-out go (`fitness_fold.py:46`, `:74-75`, `evaluators.py:93`,
   `protocol.py:281-282`). `formula/compiler.py:244-245`: the comment clause and the `CELL_TERMS` filter go (a
   refused key leaves it nothing to read). `fitness_fold.py:89`: `setdefault` becomes an assignment.
   `cell_channels_of`'s report loop stays (it serves a connector's own terms), and so does `bound_by`'s `feeds` for
   `_PIPELINE_KEY` (`:168`). Census first: `git grep -n "REPORTABLE_CORE_TERMS\|feeds=\|core term answers\|core
   channel" -- promptpotter tests scripts`; a holder the census did not expect keeps the carve-out, named, and the
   link goes on.
4. **The replay** (`emit_replayed_step_tokens`): a step an attempt of which left unreported (decision 6's first
   def, never the field spelled here) files its part
   `unread` (`CallPrice(read="unread", usd=None)`), whatever else it holds, and is filed even where it counts no
   token and no cost. That serves three rows: a fresh step with a call that left unreported (decision 1), an older row whose inner ledger is gone
   (decision 5) and a backend's own unreported step. `_billed_steps` is not edited: the live `_step_parts` reads
   it. The signature stays, so `walk.py` is untouched.
5. **The step rebuilds an older row's bill from its inner run's own ledger** (the lead, 2026-12-16; `steps.py::
   STEPS`, from link 2's key to the key `build_specs.py` writes; one row function over both homes of Symptom 7).
   For each warm archive cell line (every `Scope.ARCHIVE_HOME` prefix, as `_adopted_reads_named` walks them) and
   each ledger `sample_scored` line whose `cell_report` holds the recursion's report (`INNER_FACTS_KEY`) and
   `cost` or `tokens`:
   - **Find the inner run: ONE rule for several trees.** `cell_report.inner_campaign` names the campaign, and it
     is content-addressed (`inner/spawn.py::inner_campaign_id`; `inner/tasks.py:167`, "a twin resumes the first's
     campaign"; `steps.py::_borrowed` counts "inner campaign(s) two cycles ran"), so one id can lie under several
     trees and hold several `cycles/*`; a row names no inner cycle. The layout is
     `.inner/<outer campaign>~<outer cycle>/<tenant>/campaigns/<id>` (`_WORKSPACES`; spell it by the names
     `_campaigns_lie_with_their_asker` uses). **Candidates:** for a ledger's `sample_scored` line, the tree of the
     campaign and cycle whose ledger holds the line (its asker's), if it holds the id; for an archive row (it
     names no filer and no tenant: `Scope.ARCHIVE_HOME` includes a shared prefix), and for a ledger line whose own
     tree holds none (a replayed cell), each tree the glob prints. A candidate is every `cycles/*` ledger of the
     campaign under that tree, summed; its book is `_account_of(tree, <that ledger>)` (the inner tree's tenant's),
     never "the home's".
   - **Rebuild, by node:** the candidate's `token_usage` lines whose `money.record_type` is `sent`, their token
     counts summed per `node` as `StepUsage`'s wire holds them, each joined by `money.hold_id` to its bills in
     that book. A node whose every `sent` line holds a bill read `reported` files `cost_usd` = their sum. A node
     with a `rate_priced` bill and no unread one files `rate_priced_usd` = the sum of its bills as the book holds
     them (the figure the old `cost` counted), and no `cost_usd`. A `sent` line whose hold holds no bill, or one
     read `unread`, makes its node file no `cost_usd` and no `rate_priced_usd`, and, where those lines counted no
     token, `unreported_attempts` = their count: decision 1's rule for a fresh step, in the same words, so a
     rebuilt row equals a fresh one (proof 3). The fields a fresh row adds from
     the outer's pairs (`model`, `provider`) the step files only where the inner `token_usage` lines hold one
     value for the node; say in the report which fields a fresh row holds that the step cannot. The inner run's
     own `replayed` lines bill nothing and are skipped, as `bucket.sent` skips them.
   - **The row's old figures are the check, then they go.** A candidate's bill for the check is its `reported` +
     `rate_priced` bills (what `SpendRollup.sent_usd` summed). It passes where that equals the row's old `cost`
     within `spend.py::USD_RESOLUTION`'s value (spelled in the step; the old figure is a float sum,
     `0.0007199999999999999` on every row the planner read) and its tokens equal the row's old `tokens` exactly.
     An old figure the row does not hold checks nothing on that axis (`InnerCellFacts.sent_usd` and `.tokens` are
     `| None` and `_cell_report` drops a `None`); a row holding neither is unknown. **Exactly one distinct
     rebuild among the passing candidates is filed**; none, or two that differ, is unknown, counted and named.
     Then `cost` and `tokens` are dropped and `step_tokens` is the rebuilt steps: measured values (proof 3
     compares them with a fresh row).
   - **A row with no candidate, none passing, or two that differ reads unknown**: ONE step under the row's
     `terminal_node`, `unreported_attempts: 1` and `rate_priced_usd` = the row's old `cost` where it held one (the
     operator, 2026-12-16: kept on the row as a FLOOR, since `SpendRollup.sent_usd` left out what an unreported
     bill cost). **The floor is on the row's bytes and is served nowhere as an exact price** (the lead,
     2026-12-16; decision 6 makes it so, and link 2 makes the sum it is missing from read `≥`). Its old `tokens` total has no
     input/output split: it is dropped and counted. It replays UNREAD (decision 4), as D3 decided, never softened:
     under a ceiling that prices replays r16c's D5 meters it at its node's bound or refuses it `no_rate`.
   - **The landing line counts every kind, per home** (`tree.did`, so `land-data --dry-run` shows them): rows
     rebuilt; rows with no inner ledger and the tokens they drop; rows whose rebuild contradicted the row (each
     named: the campaign, both figures) and the tokens they drop.
   - **No money is lost on either kind, and the step says why in one comment:** the inner ledger and the book hold
     every bill; the row's `cost` was a copy of their sum (`SpendRollup.sent_usd`), and where the ledger is gone the
     copy stays as the floor.
   - A row with no `terminal_node` and no rebuild, or one that holds a non-empty `step_tokens`, refuses the
     landing, named (`docs/decisions.md` § 0011). A second walk counts nothing. The translator is spelled in the
     step, as its neighbours are: it imports no live fold, and it reads the home alone, in the shape link 2's key
     leaves.
   - **No new step home.** `tests/edges/step_homes/88d7a519e9b05eae/` holds two outer ledgers in the old shape, the
     book, and the inner trees of two of the campaigns their rows name; the planner's reader over it as committed
     (before the steps that precede yours walk it) rebuilt both to the row's figures (17,158 over 16 sent lines;
     4,800 over 4) and found no tree for the rest. So the walk there should count both kinds: print the landing
     line, predict nothing. No committed home holds a warm outer row: the archive half is proven by proof 3.
6. **A step whose every attempt left unreported counts no token, and is no count of zero, in all seven readers**
   (Symptom 8; the lead, 2026-12-16). Two defs on `StepUsage` (`domain/spend.py`), the field read in the first
   alone: **an attempt of this step left unreported** (`unreported_attempts` above 0; decision 4's replay reads
   it, and r16c's link 3 builds its row-wide "closed unread" on it and re-points `cell_billing`'s hand spelling at
   `sample_measurement.py:213`, which is not yours); and **this step reported no count**
   (the first def, and `tokens.total` is 0). Grep both names for a collision.
   - `TokenAccount.from_step_tokens` sums the steps the def says reported a count, and is `None` where none did,
     as it is for a row with no entries; its docstring says both. Five readers follow with no edit
     (`fitness_fold.py:39-41`, `panels.py:489-490`, `formula/compiler.py:238-240`, `dashboard_fold.py:76`,
     `from_rows`): read each and print that it holds a `None` (a `0` bound, a `0k`, a crash is a stop).
   - **A mixed row** (one step with a count, one the second def calls "no count"): `from_step_tokens` is `None`,
     as `usd_sum` makes a sum with an unknown part unknown, never the partial sum; the docstring says so.
   - `views/render/sample.py:63`: a step with no count prints no `io=` figure (its node tag stays, so the step is
     seen); `views/measurement_log.py:117-119`: its three token fields are `None`. Each reads the def.
   - **Its price is unknown too, in both readers of a step's price** (Symptom 10; the lead, 2026-12-16):
     `fitness_fold.py::_step_cost`: a step the second def calls "reported no count" makes the row's cost unknown
     (the `usd_sum` rule), so `cell_channels_of` holds no `cost` key. `measurement_log.py:121`: its
     `rate_priced_usd` is `None` for such a step, beside the three token fields. The old figure stays on the
     row's bytes; this moves no served field.
   - A step that holds counts AND unreported attempts keeps its counts as they are (a floor r16c's `unread_sends`
     words): not this decision.
7. `tests/rules/test_l4_proxies.py:132-143` (the `silent` clause) is deleted: it pins the report key. The loss it
   named ("an inner campaign whose provider reported no bill read as a free cell") is held by decision 1: such a
   row holds no `cost_usd`, never a free cell; print it in proof 4.
8. **The floor is link 2's, read here and built no further.** A campaign that replays an older row with no
   ledger files that part `unread`, at no price and no token; link 2's incurred count marks it, so the campaign's
   incurred spend reads `≥ $x`, `$x` the parts it could price. The row's old cost is NOT added to `$x`: the
   replay's price is unknown (D3), and what an unread replay meters at is r16c's D5. If the mark does not reach a
   surface proof 4 names, the defect is in link 2: fix it there (fold it into link 2's commit before you push),
   never beside it.
**Owns:** `run_inner_cycle`'s `data` (`spawn.py:366-376`); `_FACT_OF_KEY`, `INNER_REPORTED_KEYS`,
`inner_cell_facts` (`proxies.py`); `InnerCellFacts.sent_usd`, `.tokens` (no reader outside `proxies.py`:
`git grep -n "sent_usd\|\.tokens\b" -- promptpotter/domain/l4 promptpotter/application/inner
promptpotter/application/views webapp/app webapp/lib webapp/components` printed none); `emit_replayed_step_tokens`
(one caller, `walk.py:418`); `_step_cost` (`fitness_fold.py`); `REPORTABLE_CORE_TERMS` (`fitness_fold.py:76`; holders `evaluators.py:11`, `:94`);
`connector_name_refusals` (one caller, `application/maintenance/landing.py:131`, read and not edited);
`TokenAccount.from_step_tokens` (holders: the five readers of decision 6, read and not edited); the report filter
in `formula/compiler.py::cell_namespace`.
**Probes:** `git grep -c "naming a core term" -- promptpotter` 1 → nothing; `git grep -c "setdefault" --
promptpotter/domain/fitness_fold.py` 1 → nothing; `git grep -n "unreported_attempts" -- promptpotter` after:
the field, its ONE read (the first def), two writes (the landing step's mark; `run_inner_cycle`'s, decision 1), and `cell_billing`'s hand spelling (r16c's); `git grep -c "No .step_tokens." -- promptpotter/application/inner/spawn.py` 1 → nothing;
`git grep -c "sent_usd" -- promptpotter/domain/l4` `inner_facts.py:2`, `proxies.py:2` → nothing;
`git grep -c '"cost"\|"tokens"' -- promptpotter/domain/l4/proxies.py` 4 → nothing;
`git grep -c "REPORTABLE_CORE_TERMS" -- promptpotter` 2 files → nothing; `git grep -c "feeds=_CORE_TERM" --
promptpotter` 1 → nothing; `git grep -c "inner spend" -- promptpotter` 2 files → nothing; `python scripts/build_specs.py`: the key moves once more, the `reports` digest alone.
**Proof:**
1. **The frozen red turns green**: `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest
   tests/journeys -q` green whole. Beside it § Proof scripts 1 over the leg's home: the table of § trialled, your
   figures.
2. **No cell is billed twice, and no served total counts the inner run twice.** On `potter/l4-pin` both sides
   (the base side is a KEPT home built at LINK 2's commit, before this link's first edit, so links 1 and 2's own
   moves are on both sides: § Proof scripts 3 in a detached worktree of that commit with `PYTHONPATH` = that
   tree; the store keeps 3 entries an owner and evicts one by this link): the
   outer campaign's ledger holds no `token_usage` line for an outer cell it measured; its book's bills and holds
   are equal in count and sum; no moved derived entry is named `spend`. The moved derived entries are classed in
   the report against § trialled's list (a row's report keys gone and its `step_tokens` come; a fold's and a
   reading's `tokens` and `prefix`; a sample's `input_tokens` / `output_tokens`; a row's said detail and the
   readout's `io=` segments; the two prompt fields, by the `Nk tokens` figure). An entry of any other class is a
   stop.
3. **An older row lands as the row a fresh run files, ONE attempt.** Build `potter/l4-replayed` at link 2's commit
   in a kept home (§ Proof scripts 3); copy it twice. Over copy 1 land by the real door:
   `PROMPTPOTTER_HOME=<copy>/data python -m promptpotter land-data --dry-run`, then `land-data` (the fallback, said
   if taken: `walk_steps(root, steps_from(<link 2's key>, landing_key(), STEPS))`, then `plan_landing(root,
   reset=False)`, as `tests/edges/test_step_homes.py` walks a home). Print the landing line (the planner expects 5
   warm rows and their ledger lines rebuilt, none unknown) and that a second walk counts nothing. **Then the
   leftover probe:** `grep -rl '"inner_campaign"' <copy>` and print each file still holding `cell_report.cost` or
   `.tokens`, with its kind and Fate (`data_root.py`; § trialled read them in `rounds/round_*.json`). A stored
   kind this build then reads is a stop. Then, per `config_key`, each translated warm row's `step_tokens` beside
   the row this link's own `l4-replayed` build files fresh: **equal, key by key; a `cost_usd` within
   `spend.py::USD_RESOLUTION`** (a float `sum` against `fsum`); a field a fresh row holds that the ledger cannot
   give is named in the report (decision 5), and any other difference is a stop. Then run this link's `l4-replayed` leg over the landed copy: each new campaign replays 5
   cells and files 15 `replayed` parts metered `reported`, the judge's sum equal (§ Proof scripts 1). Over copy 2
   delete the `.inner` tree first, then walk: 5 rows unknown, their tokens counted on the landing line (the
   planner's five totals), and the leg over it files 5 `replayed` parts per new campaign, each `unread`. No door
   that runs a leg over a kept home: NOT RUN, say which, and keep the walks' counts and the row comparison.
4. **What an unknown row serves: no count and no price, never a zero and never the floor as a figure.** For one
   row of copy 2 print `cell_channels_of(row, None)`: **no `cost` key** and **no `tokens` key**; the outer's
   `per_cell` formula over that row prints what it does with the channel absent (a crash is a stop); the row's
   bytes still hold the old figure; `panels.py::_verifier_outcome`'s line holds **no token figure**;
   `cell_namespace` binds no `input_tokens`; the readout line prints its node tag and **no `io=0/0`**; the
   measurement log's three token fields and its `rate_priced_usd` are `None`. A `0` or the old figure in any is a
   stop. **Then the floor, read (link 2), falsifiable both ways:** over copy 2 after this link's leg replayed
   it, the replaying campaign's spend prints its incurred figure as `≥ $x` (its readout or `python -m promptpotter
   evidence`, and the served line; print the command and both lines), while the same campaign over copy 1
   (every row rebuilt) prints the figure with no `≥`. A `≥` on copy 1, or none on copy 2, is a stop. Print
   link 2's probes again, after this link: no reader of a rollup's floor reads a token count. Beside them the same prints for one rebuilt row of copy
   1: the measured counts and cost. And for decision 7: a hand-built outer row whose
   one step holds tokens and no `cost_usd` under an unrouted pair prints `cost` absent, never `0`.
5. `tests/edges/test_step_homes.py`, `tests/edges/test_landing_steps.py`, `tests/edges/test_landing.py`,
   `tests/rules/test_l4_proxies.py`, `tests/edges/test_send_bound.py` green; `--digests` equal;
   `python scripts/build_ts_types.py` rewrites nothing (print it); `python scripts/gate.py --changed` green.
**Stop-if:** decision 1's first step, any of its prints; a decision moves on any leg; a request moves by anything but
an outer cell's `Nk tokens` figure (print both lines); an outer campaign files a `token_usage` line for a cell it
measured; a digest moves, or `SERVED_CONTRACT` moves; the floor
does not reach a surface proof 4 names (link 2's defect: fix it there); a webapp or `views/`
file reads a removed field; the step cannot
tell an old row from a new one without a marker key (it can: `cost` or `tokens` under a report that holds
`inner`); a rebuilt row of copy 1 differs from the fresh row (the translator and the live fold disagree: name the
field, never file the difference); a leg that holds no translated row moves by decision 6 (no leg's fresh
step writes `unreported_attempts` unless link 2's first step counted a zero-token part there: name the step that does); the step must read a file outside the home.
**Keys:** L one move (the `reports` digest). T, estimator unmoved. P unmoved. Legs: § The
tip's proof.

**Rows to file, verbatim in your report (root R16):**
- **"An account's `≥` keys on tokens: a bill at no price that counts no token marks nothing"** (chain **r16g**,
  WAITS-ON r16e2, before r16f, which holds `records/money.py`; its own plan, on evidence). Defs:
  `money_fold.py::bill_paid` files a no-price bill as `UserSpend(0.0, tokens, tokens)`, so its mark is its token
  count; the readers are `money_text.py` (the spend line), `money_admit.py` (twice: `:211`, `:277`) and
  `account_activity.py` (which folds bills itself, `unpriced[i] += bill.tokens`, a second spelling of
  `bill_paid`'s test); the stored copy is `records/money.py::BankedSpend` on a `refund` line, read back by
  `BankedSpend.spend` into `money_fold.py::_refund` (`:401-405`), which does `UserSpend.plus`, and `less`
  (`spend.py:531-541`) negates field by field. **The question, plainly:** counting such a bill as a part makes an
  account's bill read `≥` (a wording), but `money_admit.py:277` lends a coupon at most `grace_usd` wherever the
  same mark is set (an admission); and a refund banked before cannot say its count, so a "not counted" value
  enters `plus` / `less` and, if it is sticky, caps that coupon at its grace for good. How much may a coupon lend
  when its spend holds a bill nothing priced that counted no token, or a refund whose count is unknown?
  **The same question has a second holder:** `head_to_head_price.py`'s `check_cap_funds_round` reads `held.usd`
  (an optimizer round's price, a floor once r16e2 lands wherever a round it was computed over is one) to refuse a
  mint. Both are one question: what does an admission do with a lower bound?
  **Recommended:** split the two readers. The wording reads the count (a part, or not counted, is `≥`). The
  admission keeps reading what bounds money: a no-price bill's hold stays held at its bound
  (`Money.unpriced`, `UserSpend.unreported_usd`, inside `at_most_usd`), so a zero-token bill and a not-counted
  refund move no lending; measure first on a real book how many accounts hold either. Re-test: an account whose
  only no-price bill counts no token reads `≥` on its spend line and is lent what it was lent before.
  `row_spend_is_its_own_filed_bill` (the judge) reads this side: its token clause stays until r16g.
- **the last-digit row** (chain r16f): § RUNS BESIDE.

## The tip's proof (once)

`python scripts/gate.py --py --web --against <BASE>`. **What it must read** (a change to what an L4 outer's
optimizer READS, named for the operator before it lands):
- `potter/l4-replayed`: derived MOVED; its rule green.
- `potter/l4-pin`, `potter/l4-authored`, `potter/l4-forked-resumed`: decisions UNMOVED; requests MOVED, each moved
  line an outer cell's `Nk tokens`; derived MOVED in the classes of link 3's proof 2.
- the nested entry's L4 leg (`served-values` reads it): the same classes; regenerate the served values.
- `potter/capped-unmeasured`, `capo/interrupted-twice` (the legs holding a part at no price): derived MOVED by
  link 2's classes (a bill and an incurred figure gain `≥`; `search_usd` → `null` where the part is a search
  kind's). **Their tree row's Spend and their account's lines do NOT gain `≥`** (the account's side, r16g): print
  both readings side by side for the lander; decisions and requests UNMOVED.
- **every other leg: decisions and requests UNMOVED; derived MOVED only by link 2's two counts and
  `export.json`'s version, where the leg serves or exports a rollup; else `UNMOVED`.** The behaviour keys file prints `unchanged`; if an L4 leg feeds
  it and it moves, name old → new and the leg.
Beside it: `--digests` on both sides (six lines equal); the four landing keys, base → link 1 → link 2 → link 3, with each
move's digest names; P old → new for link 2; `git diff --stat <BASE> HEAD -- promptpotter
tests webapp scripts` names the file set alone (regenerated files apart).
**Stop-if:** a leg moves outside those classes; a decision moves; a moved request line holds anything but the
token figure: a defect, stop on the green prefix (every prefix of the three links is landable).

## Lander's checks

1. **The freeze:** `scn/r16e2`, on release/next with r16e link A and r13f landed (and h16e, if it reported). **It
   must hold BOTH judges in its one commit:** this chain's bill rule (built: `test_a_rounds_bill_is_what_its_own_sends_filed_as_billed`
   red on three homes) AND r16e's `a_replayed_outer_cell_is_metered` with its leg `potter/l4-replayed`
   (`scn/r16e`'s commit), or link 3 has no judge and the runner stops NOT RUN on its WAITS-ON. **The
   freeze carries the planner's judge patch, folded into the ONE judge commit** (`git log <REL>..<BASE>` prints
   one line): `tests/journeys/test_spend.py`'s metered-account rule drops its read of `stop.metered.bill`
   (`round_bills_as_filed` reads that bill on the same leg), and `served_leg.py::round_bills_as_filed` drops its
   token clause. `row_spend_is_its_own_filed_bill` keeps its own: it reads the account's side, r16g's. The
   runner stops NOT RUN without it. The row rule is green on every leg through this chain and is r16g's to turn. **Push this brief to the brief
   branch before dispatch, and keep `briefs/r16e-outer-row-carries-inner-bill.md` there** (history only; this
   brief stands alone).
2. **Three steps**, one a link, at the tail of `STEPS`: `c9db3e7966ec41bb` → K1 (the three ledger kinds: a
   `run_phase` line drops `spend.spent`) → K2 (`charges`, `cycle export`, `draft export`: an export carries the
   counts, version 10) → K3 (`reports`: an outer row carries `step_tokens`). Where another landing moves L first
   (r10c, r10e), re-point link 1's from-key and RECOMPUTE all three to-keys on the merged tree (`python
   scripts/build_specs.py` at each link's tree; an intermediate key is a hash of the whole table, so none is
   kept); no translator changes.
3. **What moves for a user, each in the CHANGELOG and said to the operator:** a stopped run's ledger line no longer
   carries a copy of its spend by kind (every screen reads it from the run's own sends, as before); a bill or an
   incurred figure that leaves out a call nothing priced reads `≥` even where that call counted no token, on a
   run's screens and in `export.json` (now version 10: it carries a count of such calls, and an export landed
   without its run's ledger reads `≥`); an account's own lines do not yet (r16g); a cost per lift reads unknown
   where a search call went unpriced; and r16e's three lines (an L4
   outer's optimizer prompt shows each cell's token count; an L4 cell banked before this release carries its inner
   run's bill by node where that run's ledger is still in the home, and replays at it; where the ledger is gone the
   cell shows no cost and no token count, the old figure stays on the row as a floor, and it replays at an unknown
   price).
4. **No paid L4 run is voided:** no row's address and no treatment digest moves. `land-data --dry-run` on the desk
   prints the three landing lines first: `run_phase` lines carried; exports derived and exports NOT counted (say
   that count to the operator: each reads `≥` from then on); rows rebuilt, rows unknown and the tokens they drop.
   **Expect unknown rows on a real home** (`_inner_trees_wiped` stands earlier in `STEPS`, so a home landed through
   it holds no older inner tree): say the count to the operator before the landing.
5. The ledger (R16): strike the three rows of § ROOT marked IN; R16β then stands on D5 and D6 (r16c). File the
   two rows under the report's **Rows to file**: the account's `≥` (chain r16g, WAITS-ON this landing, its own
   plan) and the last-digit sum (chain r16f). Until r16g lands, a run's rollup and its account's line can
   disagree on `≥` for one bill: the row says so.
6. `git diff --stat <BASE> arc/r16e2` names the file set; `sample_measurement.py` holds one hunk; `spawn.py` holds
   one (`run_inner_cycle`); `records/money.py`, `money_fold.py`, `money_admit.py` and `account_activity.py` hold
   none, and `money_text.py` at most the one wording def. **r16c, r16g, r16f and r21b dispatch after this lands.**

## Report (`report.md` on `out/r16e2-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha, `<REL>`; the designed
red alone; the judge re-point frozen; h16e under you or not] [1 probes; the key base → 1 and its three digests] [1 proof 2: the
two-stop leg's and the cut leg's spend lines equal; the hop each stop reads] [1 proof 3: the landing line; 0 `spent` left]
[2 first step: parts at no price per leg, by kind and tokens, billed and replayed; `sent` lines with no bill; no
judged leg holds one] [2 proof 1: the key → 2 and its three
digests] [2 proof 2: the script's prints] [2 proof 3: the export step both copies; derived equal fresh; not
counted reads `≥`] [2: the money grep, every hit classed; exports by version; the checkpoint's key; P old → new; `p_served`,
`p_unread_fields`; moved legs by class] [3 first step: its prints] [3
probes; the key → 3, the `reports` digest alone] [3 proof 1: the table] [3 proof 2: no line, book equal, moved
classes] [3 proof 3: the landing line both copies; rebuilt rows equal fresh; the replays' reads] [the leftover
probe] [3 proof 4: the prints, the floor both ways] [the carve-out: deleted at every site, or kept and its holder]
[tip: legs by class, count; each L4 leg's verdict] [`--digests`, P]. Then per link: the commit, +added/−deleted
under `promptpotter/` and in test code; `test_lines`, `test_facts` before → after; each probe before → after;
decided in-run.
Appendices: **CHANGELOG lines** (a user's view, § Lander's checks 3, reworded to what you measured); **the reworded
line** for `docs/concepts/l4.md` if it names the report's `cost`; **For r16c** (the two defs' names on `StepUsage`
and their words; how an unknown older row is marked; what a fresh step files for a node with a call at no price;
what `emit_replayed_step_tokens` reads now; the names of link 2's two counts and readers); **For r16g** (the names of link 2's two counts, readers and the one wording def; `capped-unmeasured`'s rollup
bill beside its tree row's Spend and its account line; every `bill_is_floor` caller left); **For r16f** (what you
left in `spend_rollup.py`; whether the last-digit symptom showed, and in which def);
**Proof scripts** (verbatim, as run); **Rows closed** (bold titles); **Rows to file** (full ledger text, each with
its root and chain: the last-digit row of § RUNS BESIDE; no other is expected); **Symptoms** (`file:line`, symptom, suspected root: h and i of § Symptoms as you
found them, and any new).

## Proof scripts (the planner's, as run on the desk; adapt paths, print them in the report)

1. **The judge's arithmetic over one `l4-replayed` home** (`python -I script.py <the leg's workspace>`):
```python
import json, sys
from math import isclose
from pathlib import Path
root = Path(sys.argv[1]).resolve() / "data"
J = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
book = [x for b in root.glob("projects/*/money_book.jsonl") for x in J(b)]
meters = {x["replay_id"]: x for x in book if x["record_type"] == "replay_metered"}
holds = {x["hold_id"]: x.get("ledger") or "" for x in book if x["record_type"] == "hold"}
for ledger in sorted(root.glob("projects/*/campaigns/promptpotter-self*/cycles/*/.runtime/cycle_events.jsonl")):
    rows = J(ledger)
    cached = [x["result"] for x in rows if x["record_type"] == "sample_scored" and x["result"]["cached"]]
    replays = [x["money"]["replay_id"] for x in rows
               if x["record_type"] == "token_usage" and x["money"]["record_type"] == "replayed"]
    reads: dict[str, int] = {}
    for r in replays:
        reads[meters[r]["price"]["read"]] = reads.get(meters[r]["price"]["read"], 0) + 1
    priced = sum(meters[r]["price"]["usd"] for r in replays if meters[r]["price"]["usd"] is not None)
    inner = {c["pipeline_data"]["cell_report"]["inner_campaign"] for c in cached}
    billed = sum(x["price"]["usd"] for x in book if x["record_type"] == "bill"
                 and x["price"]["read"] in ("reported", "rate_priced")
                 and any(f"/campaigns/{c}/" in holds[x["hold_id"]] for c in inner))
    print(ledger.parents[3].name, "cached", len(cached), "replayed parts", len(replays), reads,
          "metered", priced, "inner bills", billed, isclose(priced, billed, abs_tol=1e-9))
```
2. **The rebuild the planner ran** (what link B's step reads for a row; the step itself is yours;
   `python -I script.py <the leg's workspace>` prints, per outer row, the row's old `cost` and `tokens` beside the
   rebuilt ones and the steps by node):
```python
import json, sys
from collections import defaultdict
from pathlib import Path
root = Path(sys.argv[1]).resolve() / "data"
J = lambda p: [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
bills = defaultdict(list)
for b in root.glob("projects/*/money_book.jsonl"):
    for x in J(b):
        if x["record_type"] == "bill":
            bills[x["hold_id"]].append(x)
for ledger in sorted(root.glob("projects/*/campaigns/promptpotter-self*/cycles/*/.runtime/cycle_events.jsonl")):
    for line in J(ledger):
        if line["record_type"] != "sample_scored":
            continue
        rep = line["result"]["pipeline_data"].get("cell_report", {})
        trees = sorted(root.glob(f".inner/*/*/campaigns/{rep.get('inner_campaign')}/cycles/*/.runtime/cycle_events.jsonl"))
        by = defaultdict(lambda: {"input": 0, "output": 0, "usd": 0.0, "reads": defaultdict(int)})
        for inner in trees:
            for t in J(inner):
                if t["record_type"] != "token_usage" or t["money"]["record_type"] != "sent":
                    continue
                n = by[t["node"]]
                n["input"] += t["input_tokens"]; n["output"] += t["output_tokens"]
                for b in bills[t["money"]["hold_id"]]:
                    n["reads"][b["price"]["read"]] += 1
                    n["usd"] += b["price"]["usd"] or 0.0
        print(rep.get("inner_campaign"), "trees", len(trees), "row cost", rep.get("cost"), "rebuilt",
              round(sum(v["usd"] for v in by.values()), 9), "| row tokens", rep.get("tokens"), "rebuilt",
              sum(v["input"] + v["output"] for v in by.values()),
              {k: (v["input"], v["output"], round(v["usd"], 9), dict(v["reads"])) for k, v in by.items()})
```
   On Windows a path under `.inner` passes 260 characters: give the root its long-path prefix. **The unknown
   mark the planner replayed by hand:** pop `cost` and `tokens`, and set `pipeline_data.step_tokens =
   {<terminal_node>: {"input": 0, "output": 0, "estimated": false, "unreported_attempts": 1, "rate_priced_usd":
   <the old cost>}}`.
3. **One L4 leg run by hand under a named tree, in a kept home** (bash; every provider key the offline world's
   placeholder, as `offline_run.py::child_env` sets them):
   `mkdir -p $WS && cd $WS && PYTHONPATH=$TREE PYTHONUTF8=1 RELEASE_CHECK=false PROMPTPOTTER_HOME=$WS/data
   BOX_KEY_FILE=$WS/data.box.key OPENAI_API_KEY=offline-run-not-a-key ANTHROPIC_API_KEY=offline-run-not-a-key
   GROQ_API_KEY=offline-run-not-a-key OPENROUTER_API_KEY=offline-run-not-a-key python -X utf8
   $TREE/scripts/offline_run.py --child potter --rounds=4 --rows 200 --bench-trigger at_end --l4=pin
   --replayed-outer` (about 95 s on the desk; without `--replayed-outer` it is `l4-pin`). Run it a second time over
   the same `$WS` to replay a kept home.
4. **Every leg against a base whose entries a run printed** (from the repo root; `base.out` is that run's stdout):
```python
import sys
from pathlib import Path
sys.path[:0] = ["scripts"]
from gatehouse import offline_legs as ol
from leg_store import EntriesAsked, where, workspace_of
bases = ol.stored(Path(sys.argv[1]).read_text(encoding="utf-8"))
legs = {name: workspace_of(name, entry) for name, entry in where(EntriesAsked()).items()}
for leg, moved, files, told in ol.moved_against(legs, bases):
    print(f"{leg}: {ol._verdict(moved)}; derived {ol._verdict(files)}", *told, sep="\n")
```
