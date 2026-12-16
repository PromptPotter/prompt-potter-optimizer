# r16e: the report a reader holds a stored row to is in the key that lands it; an L4 outer row carries its inner run's bill as `step_tokens`, and a row banked before gets its bill back from that run's own ledger

## House rules
**Model: Opus** (two landing-key moves, one translating step). **BASE: `<BASE>`** = the sha `git rev-parse
origin/scn/r16e` prints after a fresh fetch (`bed146c05` when this brief was last read against it): release/next
`824943d03` (r24f, r16b and r16b2 landed) with ONE judge commit on top, frozen by the lander (leg
`potter/l4-replayed` and rule `a_replayed_outer_cell_is_metered`, red by design). `<REL>` = `git merge-base <BASE>
origin/release/next`. Record both shas and use them everywhere. Each `file:line` below was re-read at `bed146c05`
or is cited by def: recount any that your base moved.
`briefs/common.md` binds you; where this brief differs, this brief wins. **It differs:**
1. **The base is not an ancestor of release/next** (one judge commit on top). Check instead that
   `git log --oneline <REL>..<BASE>` prints one line and that `git diff --stat <REL> <BASE> -- promptpotter webapp
   examples` is empty. Either false: stop, NOT RUN (never build the base yourself).
2. **No new test, no new leg, no judge hunk, no new step home.** Each proof is a probe, a throwaway script printed
   in the report (never committed), `gate.py --changed`, the frozen red, and the tip's `--against`. One fact is
   DELETED (link B). A judge file that calls a def you rename is a re-point hunk, named; none is expected.
3. **L moves twice (links A and B), each with one step at the tail of `STEPS`.** T and the estimator do not move.
   P moves at most once, in link B, by decision 8's one mark and wording alone, named old → new. Any other move
   is a failed proof.
4. `--against <REV>` takes a revision and builds the base's legs itself (r30i is under you: § The tip's proof
   checks it by content). No `/tmp/hb` home, whatever `common.md` § Proof says.
5. The co-author line names the model you run as.

**NOT LANDED:** `git grep -c "sent_usd" origin/release/next -- promptpotter/domain/l4/inner_facts.py` prints 2,
and `git grep -c "No .step_tokens." origin/release/next -- promptpotter/application/inner/spawn.py` prints 1.
Otherwise stop.
**A FRESH BUILD:** `git fetch origin && git checkout -B arc/r16e <BASE>`; if `origin/wip/r16e` exists, continue from
it (read `git log` and `git show` on it first). ENV as `common.md`. Push only `wip/r16e`, `arc/r16e`,
`out/r16e-report`. Commit as soon as a link's first edit compiles, push `wip/r16e` after every commit, and a `wip:`
commit at least every ~20 minutes. No xdist, no WSL gate, no paid call. **Every link ends the same way:** its probes
read, `python scripts/gate.py --changed` green but the designed red until link B turns it, one commit `type(scope):
title` whose body names `r16e link X`, `git push origin HEAD:refs/heads/wip/r16e`.

**WAITS-ON (content checks on `<BASE>`; a false one stops you, said in the report):**
- the judge is frozen under you: `git grep -c "def a_replayed_outer_cell_is_metered" <BASE> --
  tests/journeys/served_leg.py` prints 1 and `git grep -c "replayed-outer" <BASE> -- scripts/offline_run.py` prints
  a count;
- the designed red stands, alone: `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest
  tests/journeys -q` fails exactly `test_a_replayed_outer_cell_is_metered_at_its_inner_bill` (on
  `potter/l4-replayed`: 5 cells replayed, 0 replayed parts). Any other red stops you, named;
- r02b and r10b are under you: `git grep -c "_campaigns_lie_with_their_asker\|_kind_stated_once" <BASE> --
  promptpotter/application/maintenance/steps.py` prints 4 or more;
- **r24f is landed** (the lead, 2026-12-16: this chain takes every reader of a row's token count whole, and three
  of them are in r24f's files): `git grep -c "function moneyPlaces" <BASE> -- webapp/lib/format.ts` and `git grep
  -c "estimate-words" <BASE> -- scripts/build_ts_types.py` both print nothing, and `git grep -c "def input_text"
  <BASE> -- promptpotter/domain/spend.py` prints 1. Any other reading: stop, NOT RUN;
- r30i is under you: `git grep -c 'environ\["PYTHONPATH"\]' <BASE> -- scripts/offline_run.py` prints 1;
- the keys you leave, printed, never assumed: the tail of `STEPS` at `<BASE>` (its last `Step`'s to-key) equals
  `promptpotter/infrastructure/landing_key.json`'s `key` (`034ec823d1dd4519` at dispatch); `SERVED_CONTRACT`
  (`c9fc8a09971cea9f` at dispatch); `--digests`, six lines. A tail unequal to the key: stop, NOT RUN.
**It waits on NOTHING else.**

**RUNS BESIDE r10d** (potter `dispatch/layout.py`, `behavior_checks.py`, `injections/{registry, catalogues,
l1_failures, layer_state}.py`): **no shared file.** `injections/panels.py` and `domain/dashboard_fold.py` are
read, never edited; an edit either needs is a stop. A chain the lander starts later names its own shared file to
you; none is named now. In `application/scoring/sample_measurement.py` your one hunk is
`emit_replayed_step_tokens`: you never edit `_billed_steps`, `_step_parts`, `_reported_usage`, `_at_our_rate`,
`cell_billing` or `scoring/walk.py` (its one call keeps its signature). In `domain/spend.py`,
`views/render/sample.py` and `views/measurement_log.py` you edit the hunks link B names and no other line. The judge and gate files
are never yours: you edit nothing under `webapp/` but the one file decision 8 names, nothing under `tests/journeys/`, `scripts/gatehouse/`, and not
`scripts/gate.py`, `scripts/offline_run.py` or `scripts/offline_world.py`.
**LANDER FILES:** `CHANGELOG.md`, `docs/specs/roadmap.md`, `docs/specs/code-debt-cleanup.md`: never edit them; the
report carries each line, verbatim. `scripts/complexity_ledger.py::BASELINE` and every generated file
(`*.generated.*`, served values, `landing_key.json`) you regenerate on your branch for your gates; the lander
regenerates them and merges none of their hunks; a raise names its reason in the report.

## ROOT IT CLOSES

**R16β, decision D3 (the operator, 2026-12-16): an L4 outer row carries its inner run's bill as `step_tokens`;
older banked rows replay unread** (the lead, same day: an older row whose inner ledger is still in the home is
rebuilt from it, measured; only a row with no ledger replays unread) (`docs/specs/code-debt-cleanup.md` § R16; `docs/specs/roadmap.md` § Forks left to
the operator, the R16β entry: build it, never reopen it). One root, in two halves:
- **The row records what its inner run billed, by node, in the one place a row's spend lives.** Today the bill is a
  `cost` / `tokens` sum in the connector's report: a figure with no price read, which a replay cannot file, so a
  campaign that replays a banked outer cell meters nothing.
- **The root r16b's link 4 stopped on (its report, § Link 4 stop): the archive's one reader holds a recursion row to
  a report shape that no landing key hashes.** `infrastructure/data_root.py::_ARCHIVE_SHAPES` declares a cell line
  as `Parsed(answer_of, FILED_ROW)`, and `FILED_ROW` leaves `cell_report` an open mapping; `answer_of` then calls
  `domain/l4/proxies.py::read_inner_report`, which refuses any key outside a hand roster and validates
  `InnerCellFacts`. So a reshape of the report moves no key, no step can be chained, and every stored row refuses
  at its first read. The planner reproduced it: with link B's edits alone `python scripts/build_specs.py` prints
  `unchanged promptpotter\infrastructure\landing_key.json`.

Rows, each in or out:
- **"A replayed L4 outer cell files no replay part, so it meters no incurred ceiling"** (R16β): **IN, closed whole by
  link B.** Its re-test is the frozen red.
- **The stop's root** (never filed as a row; the held landing's ledger names it inside the row above): **IN, closed
  by link A; never file it.**
- **"A core channel a connector's report may answer"** (found by this brief's census, never filed): the recursion's
  `cost` and `tokens` are its ONE user (`git grep -n "reported_keys=" -- promptpotter` prints `inner/spawn.py`
  alone), so the carve-out goes with them: **IN, link B; never file it.**
- **"A step never reads the cold archive"** (R18): **OUT, and it does not bind here.** A compaction moves
  `reasoning_trace`, `total_time`, `turns` and `step_phases` alone (`domain/scoring.py::UNREAD_PIPELINE_KEYS`), so no
  cold line holds a report or a step. Link B's first step prints that set at your base: a `cell_report` or
  `step_tokens` in it is a stop.
- **A rate-priced inner node** (r16b's report, Symptoms: `SpendBucket` carries no model or provider): **decided in
  link B, never filed**: such a node's step is filed with no bill; it reads our rate where the outer's pair has
  one, else unknown.
- **"A step whose every attempt left unreported reads as a count of zero"** (found by the critic, never filed;
  seven readers, one root): **IN, closed whole by link B** (the lead, 2026-12-16: nothing of it is handed to r16c).
- **"A part of unknown price that counts no token leaves no mark on the sum it is missing from"** (found by the
  second critique, never filed): the one `≥` wording (`domain/money_text.py::bill_text(floor=…)`) keys on
  `spend.py::bill_is_floor(unpriced_tokens)`, a count of TOKENS, and `SpendBucket.bank` marks an unpriced part
  only where it counts a token; the unknown older row's replay counts none. **IN, closed by link B's decision
  8** (the lead, 2026-12-16: a landing that spawns a row is not done). Never file it.
- **TO FILE under R16β, by the lander, from your report (one row this chain measures and does not build):**
  **"An outer step's `cost_usd` leaves out an inner send that closed unread"** (decision 1's first print; r16c's
  D6 neighbour).
- **D5 and D6** (an unread replay meters at its node's bound; a banked answer records its unread sends): **OUT, chain
  r16c**, which WAITS-ON this chain and reads link B's one def for "this step's count is unknown".

**The file set (every file this chain may edit; any other is a cut):**
- link A: `scripts/build_specs.py` (`landing_key_table`, `data_root`), `promptpotter/connectors/protocol.py` (one
  declaration), `promptpotter/domain/connector.py` only where its protocol lists the declarations,
  `promptpotter/domain/l4/proxies.py`, `promptpotter/application/inner/spawn.py` (`CONNECTOR`, one line),
  `promptpotter/infrastructure/store/measurement_archive.py` and `promptpotter/infrastructure/data_root.py` only
  where the reader's call or the row's comment must say it, `promptpotter/infrastructure/landed.py` and
  `promptpotter/domain/kinds.py` (one comment clause each), `promptpotter/application/maintenance/steps.py` (one
  `Step`, `translate=None`);
- link B: `promptpotter/application/inner/spawn.py` (`run_inner_cycle`'s `data`), `promptpotter/domain/l4/proxies.py`,
  `promptpotter/domain/l4/inner_facts.py`, `promptpotter/application/scoring/sample_measurement.py`
  (`emit_replayed_step_tokens`), `promptpotter/domain/fitness_fold.py`, `promptpotter/application/scoring/evaluators.py`,
  `promptpotter/application/scoring/formula/compiler.py` (the report filter at `:244-245` alone),
  `promptpotter/domain/spend.py` (`StepUsage`: two defs; `TokenAccount.from_step_tokens`; `bill_is_floor`),
  `promptpotter/domain/spend_rollup.py` (`SpendBucket`: its one mark and `bank`; the readers of decision 8),
  `promptpotter/domain/money_text.py`, `promptpotter/domain/money_admit.py`,
  `promptpotter/application/account_activity.py` and `promptpotter/domain/records/money.py` only where a caller
  of `bill_is_floor` must re-point, `webapp/components/searchpoint/HeadToHeadVerdict.tsx` only where it reads
  the mark by its old name,
  `promptpotter/application/views/render/sample.py` (the `io=` segment, `:63`),
  `promptpotter/application/views/measurement_log.py` (the three token fields and `rate_priced_usd`, `:117-121`),
  `promptpotter/connectors/protocol.py` (the `reported_keys` docstring), `promptpotter/application/maintenance/steps.py`
  (one `Step` and its translator), `tests/rules/test_l4_proxies.py` (one clause deleted),
  `tests/edges/test_landing.py` only where a builder call must re-point, `docs/concepts/l4.md` and a layer
  `CLAUDE.md` only where a line names the `cost` report key.
Beside them `BASELINE` and regenerated files.

## Symptoms (cites at `bed146c05`)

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
11. `domain/spend_rollup.py::SpendBucket.bank` (`:92-112`): a part whose price is unknown marks the sum
    (`incurred_unpriced_tokens`, `unpriced_tokens`) only `if in_tok or out_tok`. A part of unknown price that
    counts no token adds nothing and marks nothing: the sum reads exact. `search_incurred_usd` (`:257-262`),
    `bill_is_floor` (`spend.py:494`; callers `account_activity.py:115`, `money_text.py:86`, `money_admit.py:211`,
    `:277`, `spend_rollup.py:365`, `:403`) and `HeadToHeadVerdict.tsx:118` all read the token count as the mark.

## What the planner trialled (desk, a scratch worktree of `e8083b394` with the judge commit cherry-picked, nothing committed; before r16b2 and r24f landed, so your WAITS-ON run is the first measurement on this base)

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

## Link A [L: one move, a `None` step]. The report a reader holds a stored row to is declared once, and the key hashes it

**The decision.** `scripts/build_specs.py::landing_key_table` already hashes two families of models that a row's
own schema leaves an open dict (`members`, `commands`). A connector's cell report is the third: a `reports` part,
one entry per shipped connector that declares a report its rows are held to, each the declared model's schema
(`_wordless`, as the others). The declaration stands on the `Connector` beside `cell_terms` and `reported_keys`,
in the form `experiment_model` and `declared_panel_model` already have (a model, never a callable); the
recursion's is ONE model in `domain/l4/proxies.py`, and `read_inner_report` proves a row by that model alone. The
hand roster (`_INNER_REPORT_KEYS`) and its check go: after this link the reader refuses nothing the key does not
hash. `data_root()` (the generated data-root document) lists the part as it lists `members`.
- Grep the declaration's name for a collision first; it says "the report its rows are held to", not "schema".
- The model is exactly as strict as the reader is at base: every outer row a leg files at base loads under it, and
  every key the roster refused is refused. It adds no field and renames none: link A reshapes nothing on disk.
- How the model is built from `InnerCellFacts`, `OuterSampleProxies`, the terms and `_FACT_OF_KEY` is yours; the
  import-time assert at `proxies.py:95-98` stays true or is replaced by the model saying the same.
- `infrastructure/landed.py:15-17` and `domain/kinds.py:39` name what the key hashes: one clause each.
- **The step:** `Step("<the key at BASE>", "<the key build_specs.py writes>", "r16e link A: the key hashes the
  report a connector's rows are held to; no file's shape", translate=None)` at the tail. `None` is right for this
  reason, which the report states: no stored byte reads differently.
**Owns:** `landing_key_table`, `data_root` (`build_specs.py`); `Connector` (one declaration; holders
`inner/spawn.py::CONNECTOR`, `application/maintenance/landing.py:131` reads its siblings); `read_inner_report`
(holder `measurement_archive.py::answer_of`, its one caller); `_INNER_REPORT_KEYS` (no other holder).
**Probes:** `git grep -c "_INNER_REPORT_KEYS" -- promptpotter` 2 → nothing; `python scripts/build_specs.py` prints
`landing_key.json` rewritten, from the tail of `STEPS` at your base (`034ec823d1dd4519` at dispatch; it must
equal the file's `key`: print both) → one new key, and
`docs/specs/data-root.generated.json` rewritten with the new part; the key table's `kinds` digests are each equal
to base (print `git diff <BASE> -- promptpotter/infrastructure/landing_key.json | grep '^[+-]'`: the `key` line and
the new part alone).
**Proof:**
1. **The stop is closed, measured.** In a throwaway (uncommitted, reverted): delete `InnerCellFacts.tokens`; before
   this link `build_specs.py` prints the key unchanged, after it the key moves. Print both lines.
2. Over the base's `potter/l4-pin` entry in the leg store (or one built by § Proof scripts 3's command): every
   warm cell line reads through `answer_of`; count the outer rows (the planner counted 5 on `l4-replayed`).
3. `tests/edges/test_step_homes.py` and `tests/edges/test_landing_steps.py` green, unedited.
4. `--digests` equal; `python scripts/build_ts_types.py` prints nothing rewritten.
**Stop-if:** a `kinds` digest moves (the hash-in reached a row's own schema); a stored outer row of any committed
step home or base leg refuses under the model (it is stricter than the reader was: say which key); the declaration
needs a callable or a flag to reach the reader; a second connector's rows are held to a report somewhere the census
did not print (`git grep -n "cell_report" -- promptpotter/infrastructure promptpotter/application/maintenance`).
**Keys:** L one move; T, P, estimator unmoved. Every leg UNMOVED, derived UNMOVED (the tip's proof reads it).

## Link B [L: one move, a translating step]. An outer row carries its inner run's bill as `step_tokens` (D3; turns the frozen red)

**The decision.**
1. **`run_inner_cycle` returns `step_tokens`: one step per inner node that sent** (`result.spend.by_node`, a
   `SpendBucket` each; `bucket.sent`). Per node, its token counts as the bucket holds them, and:
   - every call reported its bill (`rate_priced_usd == 0` and `unpriced_tokens == 0`): `cost_usd = used_usd`;
   - any call was priced at our rate or left unpriced: file the tokens and NO `cost_usd` (never the reported part
     alone, a smaller figure). Set no `unreported_attempts`: every attempt reported its usage. What the row then
     holds is `_reported_usage`'s (`sample_measurement.py:314-336`, never edited): `rate_priced_usd` where the
     outer's pair for that node has a rate, and nothing where none has, which replays `unread` by `call_price`'s
     own fall-through.
   The comment at `:374` goes; nothing else in `spawn.py` moves. **First step, before any other edit, three prints:**
   - whether an inner send that closed `unread` reaches `result.spend` at all (grep the rollup:
     `spend_rollup.py::SpendBucket` and its `bank`; print the field, or "none"). If none, the fresh step cannot
     say it: **stop on nothing, build nothing for it**, print how many such sends the leg's inner books hold
     (holds released with no bill beside a `sent` line), and put the row verbatim under **Rows to file**, root
     R16β: "An outer step's `cost_usd` leaves out an inner send that closed unread". It is r16c's D6 neighbour: never build it here;
   - on `potter/l4-replayed`'s first campaign, per outer row, the buckets' `sent_usd` summed beside
     `result.spend.sent_usd` and beside the book's bills for the inner campaign the row names. Unequal on any row
     (a resumed inner campaign whose earlier cycles the rollup leaves out, or a nested node under
     `spend.by_nested_node`): stop, named, with the figures;
   - on the same outer, `pairs` (`measure_sample`, `:419`), then `_reported_usage` of one cost-less step per inner
     node under them, beside the inner book's `rate_priced` bills for the same tokens. Stop, named with the
     figures, where the stamp and the book disagree past `spend.py::USD_RESOLUTION` on a node whose calls were
     all rate-priced: the root is a row stamp re-pricing a connector that holds its own sends. No leg holds a
     rate-priced inner node: where the offline world cannot make one, print the stamp for a hand-built cost-less
     step and say the book side was NOT RUN.
2. **`cost` and `tokens` leave the report**: `_FACT_OF_KEY`'s two rows, `INNER_REPORTED_KEYS`' two names,
   `InnerCellFacts.sent_usd` / `.tokens` and their two lines in `inner_cell_facts`. The `cost` and `tokens`
   channels answer off `step_tokens` (`fitness_fold.py::_step_cost`, `_step_tokens`), as for every connector.
   Link A's model loses the two keys with them: that is this link's key move.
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
   token and no cost. After decision 1 that serves two rows alone: an older row whose inner ledger is gone
   (decision 5) and a backend's own unreported step. `_billed_steps` is not edited: the live `_step_parts` reads
   it. The signature stays, so `walk.py` is untouched.
5. **The step rebuilds an older row's bill from its inner run's own ledger** (the lead, 2026-12-16; `steps.py::
   STEPS`, from link A's key to the key `build_specs.py` writes; one row function over both homes of Symptom 7).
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
     read `unread`, makes its node file no `cost_usd` and no `rate_priced_usd`. The fields a fresh row adds from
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
     2026-12-16; decision 6 makes it so, and decision 8 makes the sum it is missing from read `≥`). Its old `tokens` total has no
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
     step, as its neighbours are: it imports no live fold, and it reads the home alone, in the shape link A's key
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
8. **"Any part of unknown price makes its sum a floor" is ONE def, and the `≥` wording and the unknown row both
   read it** (Symptom 11; the lead, 2026-12-16: no second mechanism, no filed row).
   - **The def is `domain/spend.py::bill_is_floor`**, and it stops meaning "tokens above 0". `SpendBucket`
     (`domain/spend_rollup.py`) marks EVERY part it banks at no price, on each side it marks today (billed,
     incurred), whether or not the part counts a token; the def reads that mark. How the bucket holds it is
     yours, under one rule: one mark a side, never a second beside the token counts (a count of such parts
     beside their tokens, or the token fields' reader re-pointed; a flag passed in from a caller is a cut).
   - **Its readers, each through the def and no other way:** the six callers of Symptom 11 and
     `search_incurred_usd`. The campaign's incurred figure is worded by `bill_text(floor=…)` where the incurred
     side is marked (`spend_rollup.py`'s summary line and the served line beside `bill`), as the bill already is.
   - **What it makes true for D3:** a campaign that replays an older row with no ledger files that part
     `unread`, at no price and no token; its incurred spend then reads `≥ $x`, `$x` the parts it could price.
     The row's old cost is NOT added to `$x`: the replay's price is unknown (D3), and what an unread replay
     meters at is r16c's D5.
   - **P moves once here, named old → new in the report:** `SpendBucket` is served
     (`webapp/lib/api/types.generated.ts` holds `incurred_unpriced_tokens`), so its mark is a served field, and
     the incurred line's wording is a served text. If the mark fits with no served field moved, P does not move:
     say which. `HeadToHeadVerdict.tsx:118` reads the def's mark, never the token count as a stand-in.
   - No leg holds a part at no price and no token today, so no leg moves by this decision: one that does is a
     stop, named.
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
the field, its ONE read (the first def), the step's mark (a write), and `cell_billing`'s hand spelling (r16c's); `git grep -c "No .step_tokens." -- promptpotter/application/inner/spawn.py` 1 → nothing;
`git grep -c "sent_usd" -- promptpotter/domain/l4` `inner_facts.py:2`, `proxies.py:2` → nothing;
`git grep -c '"cost"\|"tokens"' -- promptpotter/domain/l4/proxies.py` 4 → nothing;
`git grep -c "REPORTABLE_CORE_TERMS" -- promptpotter` 2 files → nothing; `git grep -c "feeds=_CORE_TERM" --
promptpotter` 1 → nothing; `git grep -c "inner spend" -- promptpotter` 2 files → nothing; `python scripts/build_specs.py`: the key moves once more, the `reports` digest alone.
**Proof:**
1. **The frozen red turns green**: `python scripts/gate.py --only offline-run`, then `python -X utf8 -m pytest
   tests/journeys -q` green whole. Beside it § Proof scripts 1 over the leg's home: the table of § trialled, your
   figures.
2. **No cell is billed twice, and no served total counts the inner run twice.** On `potter/l4-pin` both sides
   (the base side is a KEPT home, built FIRST, before any edit: § Proof scripts 3 at `<BASE>` in a detached
   worktree with `PYTHONPATH` = that tree, or the store's base entry copied out of the store; the store keeps 3
   entries an owner and evicts it by this link): the
   outer campaign's ledger holds no `token_usage` line for an outer cell it measured; its book's bills and holds
   are equal in count and sum; no moved derived entry is named `spend`. The moved derived entries are classed in
   the report against § trialled's list (a row's report keys gone and its `step_tokens` come; a fold's and a
   reading's `tokens` and `prefix`; a sample's `input_tokens` / `output_tokens`; a row's said detail and the
   readout's `io=` segments; the two prompt fields, by the `Nk tokens` figure). An entry of any other class is a
   stop.
3. **An older row lands as the row a fresh run files, ONE attempt.** Build `potter/l4-replayed` at link A's commit
   in a kept home (§ Proof scripts 3); copy it twice. Over copy 1 land by the real door:
   `PROMPTPOTTER_HOME=<copy>/data python -m promptpotter land-data --dry-run`, then `land-data` (the fallback, said
   if taken: `walk_steps(root, steps_from(<link A's key>, landing_key(), STEPS))`, then `plan_landing(root,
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
   stop. **Then the floor, read (decision 8), falsifiable both ways:** over copy 2 after this link's leg replayed
   it, the replaying campaign's spend prints its incurred figure as `≥ $x` (its readout or `python -m promptpotter
   evidence`, and the served line; print the command and both lines), while the same campaign over copy 1
   (every row rebuilt) prints the figure with no `≥`. A `≥` on copy 1, or none on copy 2, is a stop. Print
   `git grep -n "bill_is_floor\|unpriced_tokens" -- promptpotter webapp/components webapp/app` after: every
   reader of the mark goes through the def. Beside them the same prints for one rebuilt row of copy
   1: the measured counts and cost. And for decision 7: a hand-built outer row whose
   one step holds tokens and no `cost_usd` under an unrouted pair prints `cost` absent, never `0`.
5. `tests/edges/test_step_homes.py`, `tests/edges/test_landing_steps.py`, `tests/edges/test_landing.py`,
   `tests/rules/test_l4_proxies.py`, `tests/edges/test_send_bound.py` green; `--digests` equal;
   `python scripts/build_ts_types.py` rewrites decision 8's mark alone (print the diff's `^[+-]` lines), or
   nothing; `python scripts/gate.py --changed` green.
**Stop-if:** decision 1's first step, its second or third print (the first stops on nothing); a decision moves on any leg; a request moves by anything but
an outer cell's `Nk tokens` figure (print both lines); an outer campaign files a `token_usage` line for a cell it
measured; a digest moves, or `SERVED_CONTRACT` moves by anything but decision 8's mark and wording; decision 8
needs a second mark, a flag from a caller, or a webapp file beyond `HeadToHeadVerdict.tsx`; a webapp or `views/`
file reads a removed field; the step cannot
tell an old row from a new one without a marker key (it can: `cost` or `tokens` under a report that holds
`inner`); a rebuilt row of copy 1 differs from the fresh row (the translator and the live fold disagree: name the
field, never file the difference); a leg that holds no translated row moves by decision 6 (none writes
`unreported_attempts`: name the step that does); the step must read a file outside the home.
**Keys:** L one move (the `reports` digest). T, estimator unmoved. P: at most one move, decision 8's. Legs: § The
tip's proof.

## The tip's proof (once)

**The route, by one content check:** `git grep -c 'environ\["PYTHONPATH"\]' <BASE> -- scripts/offline_run.py`.
- **It prints a count (r30i landed):** `python scripts/gate.py --py --web --against <BASE>`.
  This is your route: WAITS-ON checked it.
- **Only if the check prints nothing; skip this bullet otherwise** (a base build's child processes import the venv's tree, yours: r16b's report item 9, "filed
  no base", "landing key … which no step leaves"): file the base's entries under the base's own engine first, then
  run the same gate, which finds them in the store and builds none:
  `git worktree add --detach /tmp/base <BASE> && (cd /tmp/base && PYTHONPATH=/tmp/base python scripts/offline_run.py | tee /tmp/base.out)`,
  then `python scripts/gate.py --py --web --against <BASE>`. Where `equals-main` still prints "filed no base", the
  comparison is § Proof scripts 4 over `/tmp/base.out` (the gate's own `moved_against`, one line per leg), and the
  report says the check itself stayed red and why. Never edit a gate file for it.
**What it must read** (a change to what an L4 outer's optimizer READS, named for the operator before it lands):
- `potter/l4-replayed`: derived MOVED; its rule green.
- `potter/l4-pin`, `potter/l4-authored`, `potter/l4-forked-resumed`: decisions UNMOVED; requests MOVED, each moved
  line an outer cell's `Nk tokens`; derived MOVED in the classes of link B's proof 2.
- the nested entry's L4 leg (`served-values` reads it): the same classes; regenerate the served values.
- **every other leg: `UNMOVED; derived UNMOVED`.** The behaviour keys file prints `unchanged`; if an L4 leg feeds
  it and it moves, name old → new and the leg.
Beside it: `--digests` on both sides (six lines equal); the two landing keys, base → link A → link B;
`git diff --stat <BASE> HEAD -- promptpotter tests webapp scripts` names the file set alone (regenerated files
apart).
**Stop-if:** a leg that runs no L4 outer reads moved; a decision moves; a moved request line holds anything but the
token figure: a defect, stop on the green prefix (link A alone is landable).

## Lander's checks

1. **The freeze is done:** `scn/r16e` = `bed146c05` on `824943d03`. r16c's `scn/r16d` then carries the same rule
   green, not red. **Push this brief to the brief branch before dispatch** (the stub reads it there).
2. **Two steps.** They leave the tail of `STEPS` at `<BASE>` (`034ec823d1dd4519` at dispatch) and link A's key.
   Where another landing moves L first, re-point link A's from-key and regenerate both to-keys (`python
   scripts/build_specs.py`); link B's translator is untouched by the re-chain.
3. **What moves for a user, each in the CHANGELOG and said to the operator:** an L4 outer's optimizer prompt now
   shows each cell's token count; an L4 cell banked before this release carries its inner run's bill by node where
   that run's ledger is still in the home, and replays at it; where the ledger is gone the cell shows no cost and
   no token count, the old figure stays on the row as a floor, and it replays at an unknown price; an inner run on
   a provider that reports no bill files its outer cell at our rate where the outer's node has one, else with no
   cost (reworded to what link B's first step printed).
4. **No paid L4 run is voided by r16e alone:** it moves no row's address and no treatment digest, so banked outer
   cells stay reachable and replay. (r10d, beside it, moves `treatment:potter`: a banked L4 outer cell of a
   potter seat is asked again, paid. That is r10d's line, not this chain's.) `land-data --dry-run` on the desk
   prints the landing line first: rows rebuilt, rows unknown and the tokens they drop. **Expect unknown rows on
   a real home:** `_inner_trees_wiped` stands earlier in `STEPS` than the committed home `88d7a519e9b05eae`, so
   that home keeps its trees, while a home landed through that step holds no older tree and every outer row
   older than it lands unknown. Say the count to the operator before the landing.
5. The ledger (R16): strike "A replayed L4 outer cell files no replay part…"; R16β then stands on D5 and D6
   (r16c). `roadmap.md`'s R16β entry: D3 built by r16e. No row is filed for the stop's root or the carve-out.
   **File the one row of § ROOT** (an inner send that closed unread) from the report's **Rows to file**. The
   floor files none: decision 8 closes it. P's move, if any, is named in the report: regenerate the types.
6. `git diff --stat <BASE> arc/r16e` names the file set; `sample_measurement.py` holds one hunk, in
   `emit_replayed_step_tokens`. r16c dispatches after this lands (its brief WAITS-ON it).
7. **Lander only:** the planner's trial left no entry in the desk's leg store (its legs ran as hand-started child
   processes in scratch homes).

## Report (`report.md` on `out/r16e-report`, at most 400 words, then appendices)

First line, a checklist, each `TAKEN` with its number or `STOPPED: <the stop-if>`: [base sha, `<REL>`; the designed
red alone] [A probes; the key base → A] [A proof 1: the two `build_specs` lines] [A proof 2: outer rows read] [B
first step: the three sums per row; the stamp beside the book, or NOT RUN] [B probes; the key A → B] [B proof 1:
the table] [B proof 2: the kept base home; no line, book equal, moved classes] [B proof 3: the landing line both
copies; rebuilt rows equal fresh, count; the replays' reads; or NOT RUN and which] [B first step: unread inner sends, the field or none, the count] [the leftover probe: files, kinds] [B proof 4:
the prints and the floor's census,
both rows] [the carve-out: deleted at every site, or kept and its holder] [tip: legs UNMOVED, count; each L4 leg's verdict]
[`--digests`, P]. Then per link: the commit, +added/−deleted under `promptpotter/` and in test code; `test_lines`,
`test_facts` before → after; each probe before → after; decided in-run.
Appendices: **CHANGELOG lines** (a user's view, the three of § Lander's checks 3); **the reworded line** for
`docs/concepts/l4.md` if it names the report's `cost`; **For r16c** (the def's name on `StepUsage` and its
words; how an unknown older row is marked; what `emit_replayed_step_tokens` reads now); **Proof scripts** (verbatim, as
run); **Rows closed** (bold titles); **Rows to file** (full ledger text, each with its root: the one of § ROOT as your census left it; no other is expected); **Symptoms**
(`file:line`, symptom, suspected root).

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
